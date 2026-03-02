#!/usr/bin/env python3
"""
Database connector for shenbit-db
"""

import logging
from typing import Optional, List, Dict, Any
import mysql.connector
from mysql.connector import Error as MySQLError
from mysql.connector.pooling import MySQLConnectionPool

logger = logging.getLogger(__name__)


class Connector:
    """Database connector with connection pooling"""
    
    def __init__(self, config):
        self.config = config
        self._pool: Optional[MySQLConnectionPool] = None
    
    def _get_connection_params(self) -> Dict[str, Any]:
        """Get connection parameters from config"""
        datasource = self.config.get_current_datasource()
        if not datasource:
            raise ValueError("No datasource configured")
        return datasource.get_connection_params()
    
    def _ensure_pool(self):
        """Ensure connection pool exists"""
        if self._pool is None:
            params = self._get_connection_params()
            try:
                self._pool = MySQLConnectionPool(
                    pool_name="shenbit_pool",
                    pool_size=5,
                    **params
                )
                logger.info("Connection pool created")
            except MySQLError as e:
                logger.error(f"Failed to create connection pool: {e}")
                raise
    
    def get_connection(self):
        """Get a connection from pool"""
        self._ensure_pool()
        try:
            conn = self._pool.get_connection()
            logger.debug("Got connection from pool")
            return conn
        except MySQLError as e:
            logger.error(f"Failed to get connection: {e}")
            raise
    
    def execute(self, sql: str, params: tuple = None) -> List[Dict[str, Any]]:
        """Execute SQL and return results as list of dicts"""
        conn = None
        cursor = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(sql, params)
            
            if cursor.description:
                results = cursor.fetchall()
                logger.debug(f"Query returned {len(results)} rows")
                return results
            else:
                conn.commit()
                logger.debug(f"Statement affected {cursor.rowcount} rows")
                return []
                
        except MySQLError as e:
            logger.error(f"SQL execution error: {e}")
            raise
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
    
    def execute_many(self, sql: str, params_list: List[tuple]) -> int:
        """Execute many statements"""
        conn = None
        cursor = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.executemany(sql, params_list)
            conn.commit()
            logger.debug(f"Executed many, affected {cursor.rowcount} rows")
            return cursor.rowcount
        except MySQLError as e:
            logger.error(f"SQL execution error: {e}")
            raise
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
    
    def get_affected_rows(self, sql: str) -> int:
        """Get number of rows affected by SQL"""
        sql_upper = sql.upper()
        
        if 'DELETE' in sql_upper:
            # Extract table name and build count query
            table = self._extract_table_from_delete(sql)
            if table:
                return self._count_table(table)
        
        elif 'UPDATE' in sql_upper:
            # For UPDATE, we need to estimate
            table = self._extract_table_from_update(sql)
            if table:
                return self._count_table(table)
        
        return 0
    
    def _extract_table_from_delete(self, sql: str) -> Optional[str]:
        """Extract table name from DELETE statement"""
        sql_upper = sql.upper()
        if 'FROM' in sql_upper:
            idx = sql_upper.index('FROM')
            part = sql[idx + 5:].strip()
        elif 'TABLE' in sql_upper:
            idx = sql_upper.index('TABLE')
            part = sql[idx + 5:].strip()
        else:
            return None
        
        # Remove WHERE and other clauses
        for keyword in ['WHERE', 'ORDER', 'LIMIT']:
            if keyword in part:
                part = part[:part.index(keyword)].strip()
        
        # Remove backticks and quotes
        return part.strip('`"')
    
    def _extract_table_from_update(self, sql: str) -> Optional[str]:
        """Extract table name from UPDATE statement"""
        sql_upper = sql.upper()
        if 'UPDATE' in sql_upper:
            idx = sql_upper.index('UPDATE')
            part = sql[idx + 6:].strip()
        else:
            return None
        
        # Remove WHERE
        for keyword in ['WHERE', 'ORDER', 'LIMIT']:
            if keyword in part:
                part = part[:part.index(keyword)].strip()
        
        return part.strip('`"')
    
    def _count_table(self, table: str) -> int:
        """Count rows in table"""
        try:
            result = self.execute(f"SELECT COUNT(*) as cnt FROM {table}")
            return result[0]['cnt'] if result else 0
        except:
            return 0
    
    def test_connection(self) -> bool:
        """Test database connection"""
        try:
            params = self._get_connection_params()
            conn = mysql.connector.connect(**params)
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
    
    def close_pool(self):
        """Close connection pool"""
        # Connection pool doesn't have explicit close in mysql-connector
        self._pool = None
        logger.info("Connection pool closed")


# For testing
if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    from scripts.config import Config
    config = Config()
    connector = Connector(config)
    
    if connector.test_connection():
        print("Connection OK!")
        # Test query
        results = connector.execute("SELECT 1 as test")
        print(results)
    else:
        print("Connection failed!")
