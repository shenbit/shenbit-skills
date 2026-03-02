#!/usr/bin/env python3
"""
SQL History management for shenbit-db
"""

import os
import sqlite3
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


class History:
    """SQL query history manager"""
    
    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            # Default to user's home directory
            home = Path.home()
            db_dir = home / '.shenbit-db'
            db_dir.mkdir(exist_ok=True)
            db_path = str(db_dir / 'history.db')
        
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Initialize database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sql TEXT NOT NULL,
                project TEXT,
                env TEXT,
                datasource TEXT,
                duration REAL,
                row_count INTEGER,
                success INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()
        logger.info(f"History database initialized: {self.db_path}")
    
    def save(self, sql: str, config, success: bool = True, 
             duration: float = 0, row_count: int = 0):
        """Save SQL execution to history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO history (sql, project, env, datasource, duration, row_count, success)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            sql,
            config.current_project,
            config.current_env,
            config.current_datasource,
            duration,
            row_count,
            1 if success else 0
        ))
        
        conn.commit()
        conn.close()
        logger.debug(f"Saved to history: {sql[:50]}...")
    
    def search(self, keyword: Optional[str] = None, limit: int = 20) -> List[Dict[str, Any]]:
        """Search history"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if keyword:
            cursor.execute('''
                SELECT * FROM history 
                WHERE sql LIKE ?
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (f'%{keyword}%', limit))
        else:
            cursor.execute('''
                SELECT * FROM history 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (limit,))
        
        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return results
    
    def recent(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent history"""
        return self.search(limit=limit)
    
    def export(self, format: str = 'json', filepath: Optional[str] = None) -> str:
        """Export history to file"""
        results = self.search(limit=1000)
        
        if format == 'json':
            content = json.dumps(results, indent=2, default=str)
            if filepath:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)
                return f"Exported to {filepath}"
            return content
        
        elif format == 'csv':
            if not results:
                return "No history to export"
            
            import csv
            if filepath:
                with open(filepath, 'w', encoding='utf-8', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=results[0].keys())
                    writer.writeheader()
                    writer.writerows(results)
                return f"Exported to {filepath}"
            else:
                # Return as string
                import io
                output = io.StringIO()
                writer = csv.DictWriter(output, fieldnames=results[0].keys())
                writer.writeheader()
                writer.writerows(results)
                return output.getvalue()
        
        return "Unsupported format"
    
    def clear(self):
        """Clear all history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM history')
        conn.commit()
        conn.close()
        logger.info("History cleared")


# For testing
if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    history = History()
    
    # Test save
    from scripts.config import Config
    config = Config()
    history.save("SELECT * FROM users", config, True, 0.5, 10)
    
    # Test search
    results = history.recent(5)
    print(f"Recent history: {len(results)} records")
    for r in results:
        print(f"  {r['sql'][:50]}...")
    
    # Test export
    json_export = history.export('json')
    print(f"\nJSON export (first 200 chars):")
    print(json_export[:200])
