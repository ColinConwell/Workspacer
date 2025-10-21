"""IPython and environment settings utilities.

Provides utilities for configuring IPython autoreload and managing environment variables.
"""

import os
import json
import warnings
from typing import Dict, List, Optional, Union


def set_autoreload(level: Union[str, int] = 'complete') -> None:
    """Set IPython autoreload extension level.
    
    Automatically reloads modules before executing code, useful for development.
    
    Args:
        level: Autoreload level
            - 'off' or 0: Disable autoreload
            - 'light' or 1: Reload modules imported with %aimport
            - 'complete' or 2: Reload all modules (except those excluded)
            
    Raises:
        EnvironmentError: If not running in IPython environment
        
    Example:
        >>> set_autoreload('complete')  # Enable full autoreload
        >>> set_autoreload(0)  # Disable
    """
    try:
        from IPython import get_ipython
    except ImportError:
        raise EnvironmentError("IPython is required. Install with: pip install ipython")
    
    # Map string levels to numeric equivalents
    levels = {'off': 0, 'light': 1, 'complete': 2}
    
    if isinstance(level, str):
        level = levels.get(level.lower(), 2)
    
    ip = get_ipython()
    if ip is None:
        raise EnvironmentError("This function can only be run inside an IPython environment.")
    
    # Load the autoreload extension if not already loaded
    if 'autoreload' not in ip.extension_manager.loaded:
        ip.run_line_magic('load_ext', 'autoreload')
    else:
        # Reload the extension to ensure clean state
        ip.run_line_magic('reload_ext', 'autoreload')
    
    # Set the autoreload level
    ip.run_line_magic('autoreload', str(level))


def get_main_env_settings(specs_only: bool = True,
                          sort: bool = True,
                          include_prefix: Optional[Union[str, List[str]]] = 'default',
                          exclude_prefix: Optional[Union[str, List[str]]] = 'default') -> Dict[str, str]:
    """Get main environment settings with filtering.
    
    Args:
        specs_only: If True, return only specified variables
        sort: If True, sort results alphabetically
        include_prefix: Variable prefixes to include (or 'default' for common ones)
        exclude_prefix: Variable prefixes to exclude (or 'default' for noise)
        
    Returns:
        Dictionary of environment variables
        
    Example:
        >>> env = get_main_env_settings()
        >>> print(env['HOME'])
        /Users/username
        
        >>> env = get_main_env_settings(include_prefix=['CUDA', 'PATH'])
        >>> print(env)  # Only CUDA_* and PATH_* variables
    """
    if exclude_prefix == 'default':
        exclude_prefix = [
            'LANG', 'LS', 'NIX', 'XDG', 'KRB', 'P9K', 'F90',
            'DBUS', 'MOTD', 'CONDA_BACKUP', '_CE', '_P9'
        ]
    
    if exclude_prefix is None:
        exclude_prefix = []
    
    if not isinstance(exclude_prefix, list):
        exclude_prefix = [exclude_prefix]
    
    exclusions = []
    if len(exclude_prefix) >= 1:
        for prefix in exclude_prefix:
            exclusions += [key for key in os.environ.keys()
                          if key.startswith(prefix)]
    
    # Common important environment variables
    directory = ['HOME', 'HOST', 'USER', 'PWD', 'PATH']
    shell = ['LOGNAME', 'SHELL', 'SHLVL', 'TMUX', 'TMUX_PANE']
    mambaconda = ['CONDA_EXE', 'MAMBA_EXE', 'CONDA_PREFIX',
                  'CONDA_PYTHON_EXE', 'CONDA_PROMPT_MODIFIER']
    
    if include_prefix == 'default':
        include_prefix = ['JPY', 'CUDA', 'MPL', 'WORKSPACE']
    
    if include_prefix is None:
        include_prefix = []
    
    if not isinstance(include_prefix, list):
        include_prefix = [include_prefix]
    
    inclusions = []
    if len(include_prefix) >= 1:
        for prefix in include_prefix:
            inclusions += [key for key in os.environ.keys()
                          if key.startswith(prefix)]
    
    specs = [*directory, *shell, *mambaconda, *inclusions]
    
    env_items = os.environ.items()
    
    if sort:
        env_items = sorted(env_items)
    
    if specs_only:
        return {key: val for key, val in env_items if key in specs}
    
    return {key: value for key, value in env_items if key not in exclusions}


def save_main_env_settings_to_json(filepath: str,
                                   **kwargs) -> None:
    """Save main environment settings to a JSON file.
    
    Args:
        filepath: Path to save JSON file
        **kwargs: Additional arguments passed to get_main_env_settings()
        
    Example:
        >>> save_main_env_settings_to_json('env_backup.json')
        >>> save_main_env_settings_to_json('env', include_prefix=['CUDA'])
    """
    main_settings = get_main_env_settings(**kwargs)
    
    if '.' not in filepath:
        filepath += '.json'
    
    with open(filepath, 'w') as file:
        json.dump(main_settings, file, indent=2, sort_keys=True)


def hide_warnings() -> None:
    """Hide all Python warnings.
    
    Useful for cleaner output in notebooks and scripts during development.
    
    Example:
        >>> hide_warnings()  # Suppresses all warnings
    """
    warnings.filterwarnings('ignore')


def show_warnings() -> None:
    """Re-enable Python warnings.
    
    Example:
        >>> show_warnings()  # Re-enables warnings
    """
    warnings.filterwarnings('default')


def set_env_var(key: str, value: str) -> None:
    """Set an environment variable.
    
    Args:
        key: Environment variable name
        value: Environment variable value
        
    Example:
        >>> set_env_var('WORKSPACE_ROOT', '/path/to/workspace')
        >>> set_env_var('CUDA_VISIBLE_DEVICES', '0,1')
    """
    os.environ[key] = str(value)


def get_env_var(key: str, default: Optional[str] = None) -> Optional[str]:
    """Get an environment variable with optional default.
    
    Args:
        key: Environment variable name
        default: Default value if not found
        
    Returns:
        Environment variable value or default
        
    Example:
        >>> root = get_env_var('WORKSPACE_ROOT', '/default/path')
        >>> cuda_devices = get_env_var('CUDA_VISIBLE_DEVICES')
    """
    return os.environ.get(key, default)

