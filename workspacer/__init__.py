"""Workspacer: Quick setup of workspaces for custom data science projects.

Workspacer provides an easy way to manage project paths, configurations, and 
development environments for data science workflows.
"""

__version__ = "0.1.0"

from .core.config import load_config, load_local_config, get_config, save_config
from .core.paths import (
    PathManager,
    add_path,
    remove_path,
    get_workspace_root,
    add_submodule,
    get_added_paths,
    clear_added_paths,
    reset_python_path,
)
from .core.validation import (
    validate_required_paths,
    validate_path_exists,
    ValidationError,
)

# Create global paths instance
paths = PathManager()

__all__ = [
    '__version__',
    'setup_workspace',
    'paths',
    'add_path',
    'remove_path',
    'get_workspace_root',
    'add_submodule',
    'load_config',
    'load_local_config',
    'get_config',
    'save_config',
    'validate_required_paths',
    'PathManager',
    'ValidationError',
]


def setup_workspace(config_path: str = '.workspace',
                   local_config: str = '.workspace.local',
                   validate: bool = False,
                   auto_add_paths: bool = True,
                   create_missing: bool = False,
                   verbose: bool = False) -> PathManager:
    """Setup workspace environment from configuration files.
    
    This is the main entry point for initializing a workspace. It loads
    configuration, validates paths (optional), and automatically adds
    configured paths to sys.path (optional).
    
    Args:
        config_path: Path to project config file (default: '.workspace')
        local_config: Path to local config file (default: '.workspace.local')
        validate: If True, validate required paths exist
        auto_add_paths: If True, automatically add configured paths to sys.path
        create_missing: If True, create missing required directories
        verbose: If True, print setup information
        
    Returns:
        PathManager instance with loaded configuration
        
    Raises:
        ValidationError: If validate=True and required paths don't exist
        
    Example:
        Basic usage:
            >>> import workspacer
            >>> ws = workspacer.setup_workspace()
            >>> print(ws.paths.data)  # Access configured paths
            
        With validation:
            >>> ws = workspacer.setup_workspace(validate=True)
            
        Auto-add paths to sys.path:
            >>> ws = workspacer.setup_workspace(auto_add_paths=True)
            >>> import my_custom_module  # Now available!
            
        From script:
            # my_script.py
            import workspacer
            ws = workspacer.setup_workspace()
            
            # Now can import from configured paths
            from my_utils import helper_functions
    """
    # Load configuration
    project_cfg = load_config(config_path, search=True)
    local_cfg = load_local_config(local_config)
    
    # Merge configs (local overrides project)
    from .core.config import merge_configs
    merged_config = merge_configs(project_cfg, local_cfg)
    
    # Create PathManager with merged config
    path_manager = PathManager(merged_config)
    
    # Update global paths instance
    global paths
    paths._config = merged_config
    
    if verbose:
        print(f"Workspace root: {path_manager.root}")
        configured_paths = path_manager.list()
        if configured_paths:
            print(f"Configured paths: {', '.join(configured_paths)}")
    
    # Validate required paths if requested
    if validate:
        try:
            validated = validate_required_paths(merged_config, create_missing)
            if verbose and validated:
                print(f"Validated paths: {', '.join(validated)}")
        except ValidationError as e:
            if not create_missing:
                raise
            if verbose:
                print(f"Warning: {e}")
    
    # Auto-add configured paths to sys.path
    if auto_add_paths:
        configured_paths = merged_config.get('paths', {})
        for path_name in configured_paths:
            try:
                path_manager.add(path_name)
                if verbose:
                    print(f"Added to sys.path: {path_name}")
            except Exception as e:
                if verbose:
                    print(f"Warning: Could not add {path_name}: {e}")
    
    return path_manager


def init_workspace(directory: str = '.',
                  workspace_root: str = None,
                  paths: dict = None,
                  config_format: str = 'yaml') -> str:
    """Initialize a new workspace with a config file.
    
    Creates a .workspace configuration file in the specified directory
    with sensible defaults.
    
    Args:
        directory: Directory to create config in (default: current directory)
        workspace_root: Workspace root path (default: directory)
        paths: Dictionary of path mappings (default: common data science paths)
        config_format: Config file format ('yaml', 'json', or 'env')
        
    Returns:
        Path to created config file
        
    Example:
        >>> workspacer.init_workspace()
        Created .workspace config file
        
        >>> workspacer.init_workspace(paths={'data': './data', 'models': './models'})
    """
    import os
    from pathlib import Path
    
    directory = Path(directory)
    
    if workspace_root is None:
        workspace_root = str(directory.absolute())
    
    if paths is None:
        paths = {
            'data': './data',
            'models': './models',
            'notebooks': './notebooks',
            'src': './src',
        }
    
    config = {
        'workspace_root': workspace_root,
        'paths': paths,
    }
    
    # Determine config filename
    if config_format == 'yaml':
        config_file = directory / '.workspace'
    elif config_format == 'json':
        config_file = directory / '.workspace.json'
    elif config_format == 'env':
        config_file = directory / '.workspace.env'
    else:
        raise ValueError(f"Unsupported format: {config_format}")
    
    # Save config
    save_config(config, config_file, format=config_format)
    
    print(f"Created {config_file} config file")
    return str(config_file)


# Convenience re-exports from utils (optional imports)
try:
    from .utils.settings import set_autoreload, hide_warnings
    __all__.extend(['set_autoreload', 'hide_warnings'])
except ImportError:
    pass

