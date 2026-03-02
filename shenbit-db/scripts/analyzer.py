#!/usr/bin/env python3
"""
Database analyzer for shenbit-db
"""

import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class Analyzer:
    """Database analyzer"""
    
    def __init__(self, connector):
        self.connector = connector
    
    def list_tables(self) -> List[str]:
        """List all tables in current database"""
        sql = """
            SELECT TABLE_NAME 
            FROM information_schema.TABLES 
            WHERE TABLE_SCHEMA = DATABASE() 
            AND TABLE_TYPE = 'BASE TABLE'
            ORDER BY TABLE_NAME
        """
        results = self.connector.execute(sql)
        return [row['TABLE_NAME'] for row in results]
    
    def describe_table(self, table: str) -> List[Dict[str, Any]]:
        """Get table structure with Chinese comments"""
        sql = f"""
            SELECT 
                COLUMN_NAME as 'Field',
                COLUMN_TYPE as 'Type',
                COLUMN_COMMENT as 'Comment',
                IS_NULLABLE as 'Null',
                COLUMN_KEY as 'Key',
                COLUMN_DEFAULT as 'Default',
                EXTRA as 'Extra'
            FROM information_schema.COLUMNS 
            WHERE TABLE_SCHEMA = DATABASE() 
            AND TABLE_NAME = '{table}'
            ORDER BY ORDINAL_POSITION
        """
        return self.connector.execute(sql)
    
    def show_indexes(self, table: str) -> List[Dict[str, Any]]:
        """Show table indexes"""
        sql = f"""
            SELECT 
                INDEX_NAME as 'Key_name',
                COLUMN_NAME as 'Column_name',
                NON_UNIQUE as 'Non_unique',
                SEQ_IN_INDEX as 'Seq_in_index'
            FROM information_schema.STATISTICS 
            WHERE TABLE_SCHEMA = DATABASE() 
            AND TABLE_NAME = '{table}'
            ORDER BY INDEX_NAME, SEQ_IN_INDEX
        """
        return self.connector.execute(sql)
    
    def show_create_table(self, table: str) -> str:
        """Show CREATE TABLE statement"""
        sql = f"SHOW CREATE TABLE {table}"
        results = self.connector.execute(sql)
        if results:
            return results[0]['Create Table']
        return ""
    
    def table_size(self, table: str) -> str:
        """Get table size information"""
        sql = f"""
            SELECT 
                ROUND(DATA_LENGTH / 1024 / 1024, 2) as 'Data Size (MB)',
                ROUND(INDEX_LENGTH / 1024 / 1024, 2) as 'Index Size (MB)',
                ROUND((DATA_LENGTH + INDEX_LENGTH) / 1024 / 1024, 2) as 'Total Size (MB)',
                TABLE_ROWS as 'Approx Rows'
            FROM information_schema.TABLES 
            WHERE TABLE_SCHEMA = DATABASE() 
            AND TABLE_NAME = '{table}'
        """
        results = self.connector.execute(sql)
        if results:
            row = results[0]
            return f"""
Table Size for '{table}':
  Data Size: {row['Data Size (MB)']} MB
  Index Size: {row['Index Size (MB)']} MB
  Total Size: {row['Total Size (MB)']} MB
  Approx Rows: {row['Approx Rows']:,}
"""
        return "Table not found"
    
    def show_foreign_keys(self, table: str) -> List[Dict[str, Any]]:
        """Show foreign key relationships"""
        sql = f"""
            SELECT 
                CONSTRAINT_NAME as 'Constraint',
                TABLE_NAME as 'Table',
                COLUMN_NAME as 'Column',
                REFERENCED_TABLE_NAME as 'Referenced Table',
                REFERENCED_COLUMN_NAME as 'Referenced Column'
            FROM information_schema.KEY_COLUMN_USAGE 
            WHERE TABLE_SCHEMA = DATABASE() 
            AND TABLE_NAME = '{table}'
            AND REFERENCED_TABLE_NAME IS NOT NULL
        """
        return self.connector.execute(sql)
    
    def slow_queries(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Show slow queries (requires slow_query_log enabled)"""
        # Try to get from performance_schema first
        sql = """
            SELECT 
                DIGEST_TEXT as 'Query',
                COUNT_STAR as 'Executions',
                AVG_TIMER_WAIT / 1000000000 as 'Avg Time (ms)',
                SUM_TIMER_WAIT / 1000000000 as 'Total Time (ms)'
            FROM performance_schema.events_statements_summary_by_digest
            WHERE AVG_TIMER_WAIT > 1000000000
            ORDER BY AVG_TIMER_WAIT DESC
            LIMIT 10
        """
        try:
            return self.connector.execute(sql)
        except:
            # Fallback - try slow_log
            sql = """
                SELECT 
                    SQL_TEXT as 'Query',
                    START_TIME as 'Time',
                    query_time as 'Query Time'
                FROM mysql.slow_log 
                ORDER BY START_TIME DESC 
                LIMIT 10
            """
            try:
                return self.connector.execute(sql)
            except:
                return [{"Error": "Slow query log not available"}]
    
    def analyze_table(self, table: str) -> str:
        """Analyze table and show index usage"""
        # Get table stats
        sql = f"""
            SELECT 
                ROUND(DATA_LENGTH / 1024 / 1024, 2) as size_mb,
                TABLE_ROWS as rows
            FROM information_schema.TABLES 
            WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = '{table}'
        """
        results = self.connector.execute(sql)
        
        # Get index info
        indexes = self.show_indexes(table)
        
        if results:
            row = results[0]
            output = f"""
Table Analysis for '{table}':
  Size: {row['size_mb']} MB
  Rows: {row['rows']:,}
  Indexes: {len(indexes)}
"""
            if indexes:
                output += "\nIndexes:"
                for idx in indexes:
                    output += f"\n  - {idx['Key_name']} ({idx['Column_name']})"
            
            return output
        
        return "Table not found"
    
    def index_usage(self, table: str) -> List[Dict[str, Any]]:
        """Show index usage statistics"""
        sql = f"""
            SELECT 
                INDEX_NAME,
                COLUMN_NAME,
                CARDINALITY
            FROM information_schema.STATISTICS
            WHERE TABLE_SCHEMA = DATABASE() 
            AND TABLE_NAME = '{table}'
            ORDER BY INDEX_NAME, SEQ_IN_INDEX
        """
        return self.connector.execute(sql)


# For testing
if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    # This would require actual database connection
    print("Analyzer module loaded")
    print("Use with actual database connection for full functionality")
