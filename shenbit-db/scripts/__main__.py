#!/usr/bin/env python3
"""
shenbit-db - MySQL Database Query & Analysis Tool
Entry point for CLI
"""

import sys
import argparse
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.config import Config
from scripts.connector import Connector
from scripts.executor import Executor
from scripts.analyzer import Analyzer
from scripts.history import History
from scripts.exporter import Exporter


def main():
    parser = argparse.ArgumentParser(description='shenbit-db - MySQL Query Tool')
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Config commands
    config_parser = subparsers.add_parser('config', help='Show current configuration')
    
    # Data commands
    tables_parser = subparsers.add_parser('tables', help='List all tables')
    
    desc_parser = subparsers.add_parser('desc', help='Describe table structure')
    desc_parser.add_argument('table', help='Table name')
    
    indexes_parser = subparsers.add_parser('indexes', help='Show table indexes')
    indexes_parser.add_argument('table', help='Table name')
    
    create_parser = subparsers.add_parser('create', help='Show CREATE TABLE statement')
    create_parser.add_argument('table', help='Table name')
    
    size_parser = subparsers.add_parser('size', help='Show table size')
    size_parser.add_argument('table', help='Table name')
    
    foreign_parser = subparsers.add_parser('foreign', help='Show foreign keys')
    foreign_parser.add_argument('table', help='Table name')
    
    # Query commands
    query_parser = subparsers.add_parser('query', help='Execute SELECT query')
    query_parser.add_argument('sql', nargs='+', help='SQL query')
    
    explain_parser = subparsers.add_parser('explain', help='Execute EXPLAIN')
    explain_parser.add_argument('sql', nargs='+', help='SQL query')
    
    # Analysis commands
    subparsers.add_parser('slow', help='Show slow queries')
    
    analyze_parser = subparsers.add_parser('analyze', help='Analyze table')
    analyze_parser.add_argument('table', help='Table name')
    
    # History commands
    history_parser = subparsers.add_parser('history', help='Show query history')
    history_parser.add_argument('keyword', nargs='?', help='Search keyword')
    history_parser.add_argument('--export', choices=['csv', 'json'], help='Export format')
    
    # Execute commands (high risk)
    exec_parser = subparsers.add_parser('exec', help='Execute high-risk SQL')
    exec_parser.add_argument('sql', nargs='+', help='SQL statement')
    
    drop_parser = subparsers.add_parser('drop', help='Drop table')
    drop_parser.add_argument('table', help='Table name')
    
    truncate_parser = subparsers.add_parser('truncate', help='Truncate table')
    truncate_parser.add_argument('table', help='Table name')
    
    args = parser.parse_args()
    
    # Initialize components
    config = Config()
    connector = Connector(config)
    executor = Executor(connector)
    analyzer = Analyzer(connector)
    history = History()
    exporter = Exporter()
    
    # Handle commands
    if args.command == 'config':
        print(config.get_status())
    
    elif args.command == 'tables':
        tables = analyzer.list_tables()
        for table in tables:
            print(table)
    
    elif args.command == 'desc':
        result = analyzer.describe_table(args.table)
        print(exporter.to_markdown(result))
    
    elif args.command == 'indexes':
        result = analyzer.show_indexes(args.table)
        print(exporter.to_markdown(result))
    
    elif args.command == 'create':
        result = analyzer.show_create_table(args.table)
        print(result)
    
    elif args.command == 'size':
        result = analyzer.table_size(args.table)
        print(result)
    
    elif args.command == 'foreign':
        result = analyzer.show_foreign_keys(args.table)
        print(exporter.to_markdown(result))
    
    elif args.command == 'query':
        sql = ' '.join(args.sql)
        result = executor.query(sql)
        history.save(sql, config)
        print(exporter.to_markdown(result))
    
    elif args.command == 'explain':
        sql = ' '.join(args.sql)
        result = executor.explain(sql)
        print(result)
    
    elif args.command == 'slow':
        result = analyzer.slow_queries()
        print(exporter.to_markdown(result))
    
    elif args.command == 'analyze':
        result = analyzer.analyze_table(args.table)
        print(result)
    
    elif args.command == 'history':
        keyword = args.keyword if args.keyword else None
        result = history.search(keyword)
        print(exporter.to_markdown(result))
    
    elif args.command == 'exec':
        sql = ' '.join(args.sql)
        if executor.confirm_risk(sql):
            result = executor.execute(sql)
            history.save(sql, config, success=True)
            print(result)
        else:
            print("Operation cancelled")
    
    elif args.command == 'drop':
        sql = f"DROP TABLE {args.table}"
        if executor.confirm_risk(sql):
            result = executor.execute(sql)
            print(result)
        else:
            print("Operation cancelled")
    
    elif args.command == 'truncate':
        sql = f"TRUNCATE TABLE {args.table}"
        if executor.confirm_risk(sql):
            result = executor.execute(sql)
            print(result)
        else:
            print("Operation cancelled")
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
