#!/usr/bin/env python3
"""
Result exporter for shenbit-db
"""

import json
import csv
import logging
from typing import List, Dict, Any
from io import StringIO

logger = logging.getLogger(__name__)


class Exporter:
    """Query result exporter"""
    
    @staticmethod
    def to_markdown(data: List[Dict[str, Any]]) -> str:
        """Export to Markdown table format"""
        if not data:
            return "No results"
        
        # Get all keys from first row
        keys = list(data[0].keys())
        
        # Build header
        lines = []
        lines.append("| " + " | ".join(keys) + " |")
        lines.append("| " + " | ".join(['---'] * len(keys)) + " |")
        
        # Build rows
        for row in data:
            values = [str(row.get(k, '')) for k in keys]
            # Escape pipes in values
            values = [v.replace('|', '\\|') for v in values]
            lines.append("| " + " | ".join(values) + " |")
        
        return '\n'.join(lines)
    
    @staticmethod
    def to_csv(data: List[Dict[str, Any]], file_path: str = None) -> str:
        """Export to CSV format"""
        if not data:
            return "No results"
        
        keys = list(data[0].keys())
        
        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=keys)
        writer.writeheader()
        writer.writerows(data)
        
        content = output.getvalue()
        
        if file_path:
            with open(file_path, 'w', encoding='utf-8', newline='') as f:
                f.write(content)
            logger.info(f"Exported to {file_path}")
        
        return content
    
    @staticmethod
    def to_json(data: List[Dict[str, Any]], file_path: str = None, indent: int = 2) -> str:
        """Export to JSON format"""
        content = json.dumps(data, indent=indent, ensure_ascii=False, default=str)
        
        if file_path:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            logger.info(f"Exported to {file_path}")
        
        return content
    
    @staticmethod
    def to_html(data: List[Dict[str, Any]]) -> str:
        """Export to HTML table format"""
        if not data:
            return "<p>No results</p>"
        
        keys = list(data[0].keys())
        
        lines = ['<table>']
        
        # Header
        lines.append('  <thead>')
        lines.append('    <tr>')
        for k in keys:
            lines.append(f'      <th>{k}</th>')
        lines.append('    </tr>')
        lines.append('  </thead>')
        
        # Body
        lines.append('  <tbody>')
        for row in data:
            lines.append('    <tr>')
            for k in keys:
                lines.append(f'      <td>{row.get(k, "")}</td>')
            lines.append('    </tr>')
        lines.append('  </tbody>')
        
        lines.append('</table>')
        
        return '\n'.join(lines)


# For testing
if __name__ == '__main__':
    # Test data
    test_data = [
        {'id': 1, 'name': '张三', 'age': 25},
        {'id': 2, 'name': '李四', 'age': 30},
        {'id': 3, 'name': '王五', 'age': 35},
    ]
    
    exporter = Exporter()
    
    print("Markdown:")
    print(exporter.to_markdown(test_data))
    print("\nCSV:")
    print(exporter.to_csv(test_data))
    print("\nJSON:")
    print(exporter.to_json(test_data))
