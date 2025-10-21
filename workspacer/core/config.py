"""Configuration file loading and management.

Supports multiple config formats: YAML (.workspace, .yml), JSON (.json), and ENV (.env).
Implements a precedence system: local config > project config > environment variables.
"""

import os
import json
import yaml
from pathlib import Path
from typing import Dict, Any, Optional, Union
from dotenv import dotenv_values


# Global config storage
_config_cache: Optional[Dict[str, Any]] = None


def detect_config_format(config_path: Union[str, Path]) -> str:
    """Detect configuration file format from extension.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Format string: 'yaml', 'json', or 'env'
        
    Raises:
        ValueError: If format cannot be determined
    """
    path = Path(config_path)
    ext = path.suffix.lower()
    
    if ext in ['.yml', '.yaml', ''] and 'workspace' in path.name:
        return 'yaml'
    elif ext == '.json':
        return 'json'
    elif ext == '.env' or 'env' in path.name:
        return 'env'
    else:
        # Try to detect by content
        if path.exists():
            with open(path, 'r') as f:
                first_line = f.readline().strip()
                if first_line.startswith('{'):
                    return 'json'
                elif '=' in first_line and not ':' in first_line:
                    return 'env'
        return 'yaml'  # default


def load_config_file(config_path: Union[str, Path], 
                     format: Optional[str] = None) -> Dict[str, Any]:
    """Load configuration from a file.
    
    Args:
        config_path: Path to configuration file
        format: Format override ('yaml', 'json', 'env'). Auto-detected if None.
        
    Returns:
        Dictionary containing configuration
        
    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If file format is unsupported
    """
    path = Path(config_path)
    
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    
    if format is None:
        format = detect_config_format(path)
    
    if format == 'yaml':
        with open(path, 'r') as f:
            return yaml.safe_load(f) or {}
    elif format == 'json':
        with open(path, 'r') as f:
            return json.load(f)
    elif format == 'env':
        # Convert dotenv format to nested dict
        env_values = dotenv_values(path)
        config = {}
        for key, value in env_values.items():
            if key == 'WORKSPACE_ROOT':
                config['workspace_root'] = value
            elif key.startswith('PATH_'):
                # Convert PATH_DATA=./data to paths.data
                if 'paths' not in config:
                    config['paths'] = {}
                path_key = key[5:].lower()  # Remove PATH_ prefix
                config['paths'][path_key] = value
            else:
                config[key.lower()] = value
        return config
    else:
        raise ValueError(f"Unsupported config format: {format}")


def find_config_file(filename: str = '.workspace',
                     search_dirs: Optional[list] = None) -> Optional[Path]:
    """Find configuration file in search directories.
    
    Args:
        filename: Name of config file to find
        search_dirs: List of directories to search. If None, searches cwd and parents.
        
    Returns:
        Path to config file, or None if not found
    """
    if search_dirs is None:
        # Search current directory and parents
        current = Path.cwd()
        search_dirs = [current] + list(current.parents)
    
    for directory in search_dirs:
        config_path = Path(directory) / filename
        if config_path.exists():
            return config_path
    
    return None


def load_config(config_path: Optional[Union[str, Path]] = None,
                format: Optional[str] = None,
                search: bool = True) -> Dict[str, Any]:
    """Load project-wide configuration.
    
    Args:
        config_path: Path to config file. If None, searches for '.workspace'
        format: Format override ('yaml', 'json', 'env')
        search: If True and config_path is None, search parent directories
        
    Returns:
        Configuration dictionary
        
    Example:
        >>> config = load_config()  # Finds .workspace in current or parent dirs
        >>> config = load_config('.workspace.yml')  # Load specific file
        >>> config = load_config('config.json', format='json')
    """
    if config_path is None:
        if search:
            config_path = find_config_file('.workspace')
            if config_path is None:
                # Return minimal default config
                return {
                    'workspace_root': os.getcwd(),
                    'paths': {}
                }
        else:
            config_path = '.workspace'
    
    try:
        config = load_config_file(config_path, format)
        
        # Normalize keys
        if 'WORKSPACE_ROOT' in config and 'workspace_root' not in config:
            config['workspace_root'] = config.pop('WORKSPACE_ROOT')
        
        # Ensure workspace_root is set
        if 'workspace_root' not in config:
            # Use directory containing config file as root
            config['workspace_root'] = str(Path(config_path).parent.absolute())
        
        # Expand paths relative to workspace_root
        if 'workspace_root' in config:
            root = Path(config['workspace_root']).expanduser()
            if not root.is_absolute():
                root = (Path(config_path).parent / root).absolute()
            config['workspace_root'] = str(root)
        
        return config
        
    except FileNotFoundError:
        # Return default config if file not found
        return {
            'workspace_root': os.getcwd(),
            'paths': {}
        }


def load_local_config(local_path: Optional[Union[str, Path]] = None,
                      format: Optional[str] = None) -> Dict[str, Any]:
    """Load local configuration that overrides project config.
    
    Args:
        local_path: Path to local config. Defaults to '.workspace.local'
        format: Format override ('yaml', 'json', 'env')
        
    Returns:
        Local configuration dictionary, or empty dict if file doesn't exist
        
    Example:
        >>> local = load_local_config()  # Loads .workspace.local
        >>> local = load_local_config('.env.local')
    """
    if local_path is None:
        local_path = '.workspace.local'
    
    path = Path(local_path)
    if not path.exists():
        return {}
    
    return load_config_file(path, format)


def merge_configs(*configs: Dict[str, Any]) -> Dict[str, Any]:
    """Merge multiple configuration dictionaries.
    
    Later configs override earlier ones. Nested dicts are merged recursively.
    
    Args:
        *configs: Configuration dictionaries to merge
        
    Returns:
        Merged configuration
    """
    result = {}
    
    for config in configs:
        for key, value in config.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                # Recursively merge nested dicts
                result[key] = merge_configs(result[key], value)
            else:
                result[key] = value
    
    return result


def get_config(reload: bool = False) -> Dict[str, Any]:
    """Get the current workspace configuration.
    
    Loads and caches project + local configs with proper precedence.
    
    Args:
        reload: If True, reload configuration from disk
        
    Returns:
        Merged configuration dictionary
        
    Example:
        >>> config = get_config()
        >>> workspace_root = config['workspace_root']
    """
    global _config_cache
    
    if _config_cache is None or reload:
        project_config = load_config()
        local_config = load_local_config()
        
        # Merge configs: local overrides project
        _config_cache = merge_configs(project_config, local_config)
        
        # Add environment variable overrides
        if os.getenv('WORKSPACE_ROOT'):
            _config_cache['workspace_root'] = os.getenv('WORKSPACE_ROOT')
    
    return _config_cache


def save_config(config: Dict[str, Any],
                config_path: Union[str, Path] = '.workspace',
                format: Optional[str] = None) -> None:
    """Save configuration to a file.
    
    Args:
        config: Configuration dictionary to save
        config_path: Path where to save config
        format: Format to use ('yaml', 'json', 'env'). Auto-detected if None.
        
    Example:
        >>> config = {'workspace_root': '/path/to/workspace', 'paths': {'data': './data'}}
        >>> save_config(config, '.workspace')
    """
    path = Path(config_path)
    
    if format is None:
        format = detect_config_format(path)
    
    if format == 'yaml':
        with open(path, 'w') as f:
            yaml.dump(config, f, default_flow_style=False, sort_keys=False)
    elif format == 'json':
        with open(path, 'w') as f:
            json.dump(config, f, indent=2)
    elif format == 'env':
        with open(path, 'w') as f:
            if 'workspace_root' in config:
                f.write(f"WORKSPACE_ROOT={config['workspace_root']}\n")
            if 'paths' in config:
                for key, value in config['paths'].items():
                    f.write(f"PATH_{key.upper()}={value}\n")
    else:
        raise ValueError(f"Unsupported format for saving: {format}")

