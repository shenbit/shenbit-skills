#!/usr/bin/env python3
"""
SQL Executor with risk detection for shenbit-db
"""

import logging
import sys
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


class RiskLevel:
    """SQL risk level constants"""
    LOW = 'low'
    MEDIUM = 'medium'
    HIGH = 'high'
    CRITICAL = 'critical'


class RiskDetector:
    """SQL risk detector"""
    
    CRITICAL_KEYWORDS = ['DROP', 'TRUNCATE', 'KILL']
    HIGH_KEYWORDS = ['DELETE', 'ALTER', 'GRANT', 'REVOKE']
    MEDIUM_KEYWORDS = ['UPDATE', 'INSERT', 'REPLACE', 'CREATE']
    LOW_KEYWORDS = ['SELECT', 'SHOW', 'DESCRIBE', 'EXPLAIN', 'USE', 'SET']
    
    @staticmethod
    def detect(sql: str) -> str:
        """Detect risk level of SQL"""
        sql_upper = sql.upper().strip()
        
        # Check for CRITICAL
        for keyword in RiskDetector.CRITICAL_KEYWORDS:
            if sql_upper.startswith(keyword):
                return RiskLevel.CRITICAL
        
        # Check for HIGH
        for keyword in RiskDetector.HIGH_KEYWORDS:
            if keyword in sql_upper:
                return RiskLevel.HIGH
        
        # Check for MEDIUM
        for keyword in RiskDetector.MEDIUM_KEYWORDS:
            if keyword in sql_upper:
                return RiskLevel.MEDIUM
        
        # Default to LOW
        return RiskLevel.LOW
    
    @staticmethod
    def is_dangerous(sql: str) -> bool:
        """Check if SQL is dangerous (HIGH or CRITICAL)"""
        level = RiskDetector.detect(sql)
        return level in [RiskLevel.HIGH, RiskLevel.CRITICAL]
    
    @staticmethod
    def has_where(sql: str) -> bool:
        """Check if DELETE/UPDATE has WHERE clause"""
        sql_upper = sql.upper()
        return 'WHERE' in sql_upper
    
    @staticmethod
    def is_full_table_delete(sql: str) -> bool:
        """Check if it's a full table delete"""
        sql_upper = sql.upper().strip()
        
        if 'DELETE' in sql_upper:
            # DELETE without WHERE or with no limit
            return 'WHERE' not in sql_upper
        
        if 'TRUNCATE' in sql_upper:
            return True
        
        return False


class Executor:
    """SQL executor with confirmation"""
    
    def __init__(self, connector):
        self.connector = connector
    
    def query(self, sql: str) -> List[Dict[str, Any]]:
        """Execute SELECT query"""
        logger.info(f"Executing query: {sql[:100]}...")
        try:
            results = self.connector.execute(sql)
            logger.info(f"Query returned {len(results)} rows")
            return results
        except Exception as e:
            logger.error(f"Query failed: {e}")
            raise
    
    def explain(self, sql: str) -> str:
        """Execute EXPLAIN on query"""
        logger.info(f"Explaining query: {sql[:100]}...")
        explain_sql = f"EXPLAIN {sql}"
        try:
            results = self.connector.execute(explain_sql)
            if results:
                # Format EXPLAIN output
                output = ["EXPLAIN Results:"]
                for row in results:
                    for key, value in row.items():
                        output.append(f"  {key}: {value}")
                return '\n'.join(output)
            return "EXPLAIN returned no results"
        except Exception as e:
            logger.error(f"EXPLAIN failed: {e}")
            raise
    
    def confirm_risk(self, sql: str) -> bool:
        """Ask user to confirm risky operation"""
        risk_level = RiskDetector.detect(sql)
        
        if risk_level == RiskLevel.LOW:
            return True
        
        # Show warning
        print(f"\n⚠️  High Risk Operation Detected")
        print(f"  Risk Level: {risk_level.upper()}")
        print(f"  SQL: {sql}")
        
        if risk_level == RiskLevel.CRITICAL:
            print(f"\n⚠️  WARNING: This is a CRITICAL operation!")
            print("  This may cause permanent data loss!")
            
            if 'DROP TABLE' in sql.upper():
                print("  This will DROP the entire table!")
                confirm = input("\nPlease type 'DROP TABLE' to confirm: ")
                return confirm.strip().upper() == 'DROP TABLE'
            
            if 'TRUNCATE' in sql.upper():
                print("  This will TRUNCATE the entire table!")
                confirm = input("\nPlease type 'TRUNCATE' to confirm: ")
                return confirm.strip().upper() == 'TRUNCATE'
            
            if RiskDetector.is_full_table_delete(sql):
                affected = self.connector.get_affected_rows(sql)
                print(f"  This will affect approximately {affected} rows!")
                confirm = input("\nPlease type 'DELETE ALL' to confirm: ")
                return confirm.strip().upper() == 'DELETE ALL'
        
        elif risk_level == RiskLevel.HIGH:
            if RiskDetector.has_where(sql):
                affected = self.connector.get_affected_rows(sql)
                print(f"  This will affect approximately {affected} rows!")
            confirm = input("\nPlease type 'yes' to confirm: ")
            return confirm.strip().lower() == 'yes'
        
        return False
    
    def execute(self, sql: str) -> str:
        """Execute high-risk SQL"""
        logger.info(f"Executing: {sql[:100]}...")
        try:
            results = self.connector.execute(sql)
            if results:
                return f"Affected rows: {len(results)}"
            return "Statement executed successfully"
        except Exception as e:
            logger.error(f"Execution failed: {e}")
            raise


# For testing
if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    # Test risk detection
    tests = [
        "SELECT * FROM users",
        "UPDATE users SET status=0 WHERE id=1",
        "DELETE FROM users WHERE id=1",
        "DELETE FROM users",
        "TRUNCATE TABLE users",
        "DROP TABLE users",
    ]
    
    print("Risk Detection Tests:")
    print("-" * 50)
    for sql in tests:
        level = RiskDetector.detect(sql)
        has_where = RiskDetector.has_where(sql)
        is_full_delete = RiskDetector.is_full_table_delete(sql)
        print(f"SQL: {sql}")
        print(f"  Level: {level}")
        print(f"  Has WHERE: {has_where}")
        print(f"  Full Delete: {is_full_delete}")
        print()
