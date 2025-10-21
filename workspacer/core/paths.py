"""Path management and sys.path manipulation.

Provides utilities for adding paths to Python's import path, managing workspace roots,
and dynamically accessing configured paths.
"""

import os
import sys
import inspect
import importlib
import types
from pathlib import Path
from typing import Optional, Union, List

from .config import get_config


# Track initial sys.path for cleanup operations
_PATHS_AT_INIT = sys.path.copy()


def get_workspace_root(config: Optional[dict] = None) -> str:
    """Get the workspace root directory.
    
    Args:
        config: Optional config dict. If None, loads from get_config()
        
    Returns:
        Absolute path to workspace root
        
    Example:
        >>> root = get_workspace_root()
        >>> print(root)
        /Users/username/my_workspace
    """
    if config is None:
        config = get_config()
    
    root = config.get('workspace_root', os.getcwd())
    return str(Path(root).expanduser().absolute())


def resolve_path(path: Union[str, Path],
                root: Optional[str] = None) -> str:
    """Resolve a path relative to workspace root.
    
    Args:
        path: Path to resolve (can be relative or absolute)
        root: Workspace root. If None, uses get_workspace_root()
        
    Returns:
        Absolute path as string
        
    Example:
        >>> resolve_path('data')
        '/Users/username/my_workspace/data'
        >>> resolve_path('/absolute/path')
        '/absolute/path'
    """
    path = Path(path).expanduser()
    
    if path.is_absolute():
        return str(path)
    
    if root is None:
        root = get_workspace_root()
    
    return str(Path(root) / path)


def add_path(path: Union[str, Path],
            root: Optional[str] = None,
            position: str = 'append') -> None:
    """Add a path to Python's sys.path for imports.
    
    Args:
        path: Path to add (relative to root, or absolute)
        root: Workspace root. If None, uses get_workspace_root()
        position: Where to add path: 'append' (end) or 'prepend' (start)
        
    Example:
        >>> add_path('custom_code')  # Adds workspace_root/custom_code
        >>> add_path('/absolute/path/to/code')
        >>> add_path('priority_code', position='prepend')  # Add to front
    """
    resolved_path = resolve_path(path, root)
    
    if resolved_path not in sys.path:
        if position == 'prepend':
            sys.path.insert(0, resolved_path)
        else:
            sys.path.append(resolved_path)


def remove_path(path: Union[str, Path],
               root: Optional[str] = None) -> bool:
    """Remove a path from sys.path.
    
    Args:
        path: Path to remove
        root: Workspace root for resolving relative paths
        
    Returns:
        True if path was removed, False if not found
        
    Example:
        >>> remove_path('custom_code')
        True
    """
    resolved_path = resolve_path(path, root)
    
    if resolved_path in sys.path:
        sys.path.remove(resolved_path)
        return True
    return False


def get_added_paths() -> List[str]:
    """Get list of paths added since module initialization.
    
    Returns:
        List of paths that were added to sys.path
        
    Example:
        >>> paths = get_added_paths()
        >>> print(paths)
        ['/Users/username/my_workspace/custom_code']
    """
    global _PATHS_AT_INIT
    return [path for path in sys.path if path not in _PATHS_AT_INIT]


def clear_added_paths() -> int:
    """Remove all paths that were added since initialization.
    
    Returns:
        Number of paths removed
        
    Example:
        >>> count = clear_added_paths()
        >>> print(f"Removed {count} paths")
    """
    added = get_added_paths()
    for path in added:
        if path in sys.path:
            sys.path.remove(path)
    return len(added)


def reset_python_path() -> None:
    """Reset sys.path to initial state.
    
    Example:
        >>> reset_python_path()  # Restore original sys.path
    """
    global _PATHS_AT_INIT
    sys.path = _PATHS_AT_INIT.copy()


def add_submodule(relative_path: str,
                 name: Optional[str] = None,
                 root: Optional[str] = None,
                 parent_module: Optional[str] = None) -> types.ModuleType:
    """Import a Python file as a submodule.
    
    Useful for importing individual Python files as modules without
    requiring full package structure.
    
    Args:
        relative_path: Path to .py file (relative to root)
        name: Module name for import. If None, uses filename
        root: Workspace root. If None, uses get_workspace_root()
        parent_module: Parent module name (e.g., 'workspace')
        
    Returns:
        The imported module object
        
    Example:
        >>> # Import workspace/helpers.py as 'helpers'
        >>> helpers = add_submodule('workspace/helpers.py')
        >>> # Import as submodule: import workspace.helpers
        >>> helpers = add_submodule('workspace/helpers.py', parent_module='workspace')
    """
    module_path = resolve_path(relative_path, root)
    path_parts = module_path.split(os.sep)
    
    # Extract module name from filename
    module_name = Path(path_parts[-1]).stem
    module_dir = os.sep.join(path_parts[:-1])
    
    # Add directory to path if needed
    if module_dir not in sys.path:
        sys.path.append(module_dir)
    
    # Import the module
    module = importlib.import_module(module_name)
    
    # Create submodule wrapper
    submodule = types.ModuleType(module_name)
    
    # Copy all public attributes
    for attr_name in dir(module):
        if not attr_name.startswith('_'):
            setattr(submodule, attr_name, getattr(module, attr_name))
    
    # Determine final module name
    if name is not None:
        module_name = name
    
    if parent_module is not None:
        module_name = f'{parent_module}.{module_name}'
    
    # Register in sys.modules
    sys.modules[module_name] = submodule
    
    return submodule


class PathManager:
    """Dynamic path manager with attribute-based access.
    
    Allows accessing configured paths as attributes, automatically
    resolving them relative to workspace root.
    
    Example:
        >>> paths = PathManager()
        >>> paths.data  # Returns resolved path to 'data' from config
        '/Users/username/my_workspace/data'
        >>> paths.models
        '/Users/username/my_workspace/models'
    """
    
    def __init__(self, config: Optional[dict] = None):
        """Initialize PathManager.
        
        Args:
            config: Optional config dict. If None, loads from get_config()
        """
        self._config = config
    
    @property
    def config(self) -> dict:
        """Get current configuration."""
        if self._config is None:
            self._config = get_config()
        return self._config
    
    @property
    def root(self) -> str:
        """Get workspace root path."""
        return get_workspace_root(self.config)
    
    def __getattr__(self, name: str) -> str:
        """Get path by name from configuration.
        
        Args:
            name: Path key from config['paths']
            
        Returns:
            Resolved absolute path
            
        Raises:
            AttributeError: If path key not found in config
        """
        if name.startswith('_'):
            raise AttributeError(f"'{type(self).__name__}' object has no attribute '{name}'")
        
        paths = self.config.get('paths', {})
        
        if name not in paths:
            raise AttributeError(
                f"Path '{name}' not found in configuration. "
                f"Available paths: {', '.join(paths.keys())}"
            )
        
        path = paths[name]
        return resolve_path(path, self.root)
    
    def __dir__(self):
        """List available path attributes."""
        paths = self.config.get('paths', {})
        return ['root', 'config'] + list(paths.keys())
    
    def __repr__(self):
        """String representation."""
        paths = self.config.get('paths', {})
        return f"PathManager(root='{self.root}', paths={list(paths.keys())})"
    
    def add(self, name: str, position: str = 'append') -> None:
        """Add a configured path to sys.path.
        
        Args:
            name: Path key from configuration
            position: 'append' or 'prepend'
            
        Example:
            >>> paths = PathManager()
            >>> paths.add('custom_code')  # Adds paths.custom_code to sys.path
        """
        path = getattr(self, name)  # Use __getattr__ to resolve
        add_path(path, root=None, position=position)
    
    def get(self, name: str, default: Optional[str] = None) -> Optional[str]:
        """Get path by name with optional default.
        
        Args:
            name: Path key from configuration
            default: Default value if path not found
            
        Returns:
            Resolved path or default
            
        Example:
            >>> paths = PathManager()
            >>> data_path = paths.get('data', '/default/data')
        """
        try:
            return getattr(self, name)
        except AttributeError:
            return default
    
    def list(self) -> List[str]:
        """List all available path names.
        
        Returns:
            List of path names from configuration
        """
        return list(self.config.get('paths', {}).keys())


# Global instance (initialized in __init__.py)
_global_paths: Optional[PathManager] = None


def get_paths() -> PathManager:
    """Get global PathManager instance.
    
    Returns:
        Global PathManager instance
    """
    global _global_paths
    if _global_paths is None:
        _global_paths = PathManager()
    return _global_paths

