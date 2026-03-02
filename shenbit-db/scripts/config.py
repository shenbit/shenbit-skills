#!/usr/bin/env python3
"""
Configuration management for shenbit-db
"""

import os
import yaml
import logging
from pathlib import Path
from typing import Optional, Dict, List, Any
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class DataSource:
    """Database datasource configuration"""
    name: str
    description: str
    host: str
    database: str
    username: str
    password: str
    port: int = 3306
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DataSource':
        """Create from dictionary"""
        return cls(
            name=data['name'],
            description=data.get('description', ''),
            host=data['host'],
            port=data.get('port', 3306),
            database=data['database'],
            username=data['username'],
            password=data['password']
        )
    
    def get_connection_params(self) -> Dict[str, Any]:
        """Get connection parameters"""
        return {
            'host': self._resolve_env(self.host),
            'port': self.port,
            'database': self._resolve_env(self.database),
            'user': self._resolve_env(self.username),
            'password': self._resolve_env(self.password)
        }
    
    @staticmethod
    def _resolve_env(value: str) -> str:
        """Resolve environment variables in format ${VAR_NAME}"""
        if value.startswith('${') and value.endswith('}'):
            var_name = value[2:-1]
            return os.environ.get(var_name, value)
        return value


@dataclass
class Project:
    """Project configuration"""
    name: str
    description: str
    datasources: List[DataSource] = field(default_factory=list)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Project':
        """Create from dictionary"""
        datasources = [
            DataSource.from_dict(ds) 
            for ds in data.get('datasources', [])
        ]
        return cls(
            name=data['project']['name'],
            description=data['project'].get('description', ''),
            datasources=datasources
        )
    
    def get_datasource(self, name: str) -> Optional[DataSource]:
        """Get datasource by name"""
        for ds in self.datasources:
            if ds.name == name:
                return ds
        return None


class Config:
    """Main configuration manager"""
    
    def __init__(self, config_dir: Optional[Path] = None):
        self.config_dir = config_dir or self._get_default_config_dir()
        self.settings = {}
        self.projects: Dict[str, Project] = {}
        
        self.current_project: Optional[str] = None
        self.current_env: str = 'dev'
        self.current_datasource: str = 'main'
        
        self._load_settings()
        self._load_projects()
        self._init_default()
    
    @staticmethod
    def _get_default_config_dir() -> Path:
        """Get default config directory"""
        # Check current directory first
        current = Path(__file__).parent.parent / 'config'
        if current.exists():
            return current
        
        # Check home directory
        home = Path.home() / '.config' / 'shenbit-db' / 'config'
        if home.exists():
            return home
        
        return current
    
    def _load_settings(self):
        """Load main settings"""
        settings_file = self.config_dir / 'settings.yaml'
        if settings_file.exists():
            with open(settings_file, 'r', encoding='utf-8') as f:
                self.settings = yaml.safe_load(f) or {}
    
    def _load_projects(self):
        """Load all project configurations"""
        projects_dir = self.config_dir / 'projects'
        if not projects_dir.exists():
            return
        
        for file in projects_dir.glob('*.yaml'):
            if file.name == '.gitkeep':
                continue
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                    if data:
                        project = Project.from_dict(data)
                        self.projects[project.name] = project
                        logger.info(f"Loaded project: {project.name}")
            except Exception as e:
                logger.error(f"Failed to load {file}: {e}")
    
    def _init_default(self):
        """Initialize default project/env/datasource"""
        default = self.settings.get('default', {})
        self.current_project = default.get('project')
        self.current_env = default.get('env', 'dev')
        self.current_datasource = default.get('datasource', 'main')
    
    def get_current_project(self) -> Optional[Project]:
        """Get current project"""
        if self.current_project:
            return self.projects.get(self.current_project)
        return None
    
    def get_current_datasource(self) -> Optional[DataSource]:
        """Get current datasource"""
        project = self.get_current_project()
        if project:
            return project.get_datasource(self.current_datasource)
        return None
    
    def switch_project(self, name: str) -> bool:
        """Switch project"""
        if name in self.projects:
            self.current_project = name
            return True
        return False
    
    def switch_env(self, env: str) -> bool:
        """Switch environment"""
        valid_envs = [e['name'] for e in self.settings.get('environments', [])]
        if env in valid_envs:
            self.current_env = env
            return True
        return False
    
    def switch_datasource(self, name: str) -> bool:
        """Switch datasource"""
        project = self.get_current_project()
        if project and project.get_datasource(name):
            self.current_datasource = name
            return True
        return False
    
    def get_status(self) -> str:
        """Get current configuration status"""
        project = self.get_current_project()
        datasource = self.get_current_datasource()
        
        lines = [
            "Current Configuration:",
            f"  Project: {self.current_project or 'None'}",
            f"  Environment: {self.current_env}",
            f"  Datasource: {self.current_datasource or 'None'}",
        ]
        
        if datasource:
            lines.append(f"  Host: {datasource.host}")
            lines.append(f"  Database: {datasource.database}")
        
        return '\n'.join(lines)
    
    def list_projects(self) -> List[str]:
        """List all projects"""
        return list(self.projects.keys())
    
    def list_environments(self) -> List[str]:
        """List all environments"""
        return [e['name'] for e in self.settings.get('environments', [])]
    
    def list_datasources(self) -> List[str]:
        """List all datasources for current project"""
        project = self.get_current_project()
        if project:
            return [ds.name for ds in project.datasources]
        return []


# For testing
if __name__ == '__main__':
    config = Config()
    print(config.get_status())
    print("\nProjects:", config.list_projects())
    print("Environments:", config.list_environments())
    print("Datasources:", config.list_datasources())
