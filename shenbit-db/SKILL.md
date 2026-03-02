---
name: shenbit-db
description: MySQL Database Query and Analysis Tool. A command-line tool for querying databases, analyzing table structures, indexes, and slow queries. Supports multiple projects, environments, and data sources with risk detection for dangerous operations.
license: MIT
---

# shenbit-db Usage Guide

## Overview

shenbit-db is a MySQL database query and analysis tool that provides:
- Multi-project, multi-environment, multi-datasource configuration
- Table structure queries (with Chinese comments)
- Index analysis
- Slow query viewing
- SQL history tracking
- Result export (CSV/JSON/Markdown)
- Risk detection for dangerous operations

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DB_MYPROJECT_MAIN_HOST=your_host
export DB_MYPROJECT_MAIN_USER=your_user
export DB_MYPROJECT_MAIN_PASSWORD=your_password

# Copy project config template
cp config/projects/myproject.yaml.example config/projects/myproject.yaml

# List all tables
python -m scripts tables

# Describe table structure
python -m scripts desc my_table

# Execute query
python -m scripts query "SELECT * FROM my_table LIMIT 10"
```

## Configuration

### Environment Variables

Create a `.env` file or set environment variables:

```bash
# Format: DB_{PROJECT}_{DATASOURCE}_{FIELD}
DB_MYPROJECT_MAIN_HOST=your_host
DB_MYPROJECT_MAIN_USER=your_user
DB_MYPROJECT_MAIN_PASSWORD=your_password
DB_MYPROJECT_MAIN_PORT=3306

# For another project
DB_ANOTHERPROJECT_MAIN_HOST=localhost
DB_ANOTHERPROJECT_MAIN_USER=root
DB_ANOTHERPROJECT_MAIN_PASSWORD=password
```

### Project Configuration

Create config file in `config/projects/`:

```yaml
# config/projects/myproject.yaml
project:
  name: myproject
  description: My Project

datasources:
  - name: main
    description: Main database
    host: ${DB_MYPROJECT_MAIN_HOST}
    port: 3306
    database: mydb
    username: ${DB_MYPROJECT_MAIN_USER}
    password: ${DB_MYPROJECT_MAIN_PASSWORD}
    
  - name: slave
    description: Read replica
    host: ${DB_MYPROJECT_SLAVE_HOST}
    port: 3306
    database: mydb
    username: ${DB_MYPROJECT_SLAVE_USER}
    password: ${DB_MYPROJECT_SLAVE_PASSWORD}
```

## Commands

### Data Query Commands

#### List all tables
```bash
python -m scripts tables
```

#### Describe table structure
```bash
python -m scripts desc my_table
python -m scripts desc users
```

#### Show indexes
```bash
python -m scripts indexes my_table
```

#### Show CREATE TABLE
```bash
python -m scripts create my_table
```

#### Show table size
```bash
python -m scripts size my_table
```

#### Show foreign keys
```bash
python -m scripts foreign my_table
```

### Query Commands

#### Execute SELECT query
```bash
python -m scripts query "SELECT * FROM my_table LIMIT 10"
python -m scripts query "SELECT COUNT(*) FROM users WHERE status = 1"
```

#### Execute EXPLAIN
```bash
python -m scripts explain "SELECT * FROM my_table WHERE id = 1"
```

### Analysis Commands

#### Show slow queries
```bash
python -m scripts slow
```

#### Analyze table
```bash
python -m scripts analyze my_table
```

### History Commands

#### View recent history
```bash
python -m scripts history
```

#### Search history
```bash
python -m scripts history "SELECT * FROM"
```

#### Export history
```bash
python -m scripts history --export csv
python -m scripts history --export json
```

### Export Commands

Query results can be exported in different formats:

```bash
# Default: Markdown table
python -m scripts query "SELECT * FROM my_table LIMIT 10"

# CSV format (requires --output)
python -m scripts query "SELECT * FROM my_table LIMIT 10" --format csv --output result.csv

# JSON format
python -m scripts query "SELECT * FROM my_table LIMIT 10" --format json --output result.json
```

### High-Risk Operations

These commands require user confirmation:

#### Execute UPDATE/DELETE
```bash
python -m scripts exec "UPDATE my_table SET status = 0 WHERE id = 1"
# Output: ⚠️ High Risk Operation
# Input: Please type 'yes' to confirm:
```

#### Drop table
```bash
python -m scripts drop my_old_table
# Output: ⚠️ WARNING: This will DROP the entire table!
# Input: Please type 'DROP TABLE' to confirm:
```

#### Truncate table
```bash
python -m scripts truncate my_old_data
# Output: ⚠️ WARNING: This will TRUNCATE the entire table!
# Input: Please type 'TRUNCATE' to confirm:
```

## Risk Detection Levels

| Level | SQL Types | Confirmation |
|-------|-----------|---------------|
| LOW | SELECT, SHOW, DESCRIBE, EXPLAIN | None |
| MEDIUM | INSERT, UPDATE, CREATE | None |
| HIGH | DELETE (with WHERE) | Type 'yes' |
| CRITICAL | DELETE (no WHERE), TRUNCATE, DROP | Type 'DELETE ALL' or 'DROP TABLE' |

## Project Structure

```
shenbit-db/
├── scripts/
│   ├── __main__.py      # CLI entry point
│   ├── config.py        # Configuration management
│   ├── connector.py     # Database connection
│   ├── executor.py      # SQL execution with risk detection
│   ├── analyzer.py      # Table/index analysis
│   ├── history.py      # SQL history
│   └── exporter.py     # Result export
├── config/
│   ├── settings.yaml   # Main settings
│   └── projects/       # Project configs
└── logs/               # Log files
```

## Python API

```python
from scripts.config import Config
from scripts.connector import Connector
from scripts.executor import Executor
from scripts.analyzer import Analyzer

# Initialize
config = Config()
connector = Connector(config)
analyzer = Analyzer(connector)

# Query tables
tables = analyzer.list_tables()

# Describe table
structure = analyzer.describe_table('my_table')

# Execute query
results = connector.execute("SELECT * FROM my_table LIMIT 10")
```

## Common Tasks

### View table structure with Chinese comments
```bash
python -m scripts desc my_table
```

### Check table indexes
```bash
python -m scripts indexes my_table
```

### Find slow queries
```bash
python -m scripts slow
```

### Analyze table performance
```bash
python -m scripts analyze my_table
```

### Export query results to CSV
```bash
python -m scripts query "SELECT * FROM my_table" --format csv --output data.csv
```

## Troubleshooting

### Connection errors
- Check environment variables are set correctly
- Verify database host is accessible
- Ensure user has proper permissions

### No tables found
- Verify you're connected to the correct database
- Check if database has any tables

### Permission denied
- Verify database user has SELECT permission
- For high-risk operations, ensure you understand the impact
