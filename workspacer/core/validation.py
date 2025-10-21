"""Path validation and requirement checking.

Validates that required paths exist and provides helpful error messages.
"""

import os
from pathlib import Path
from typing import List, Dict, Any, Optional, Union

from .config import get_config
from .paths import resolve_path, get_workspace_root


class ValidationError(Exception):
    """Raised when workspace validation fails."""
    pass


def validate_path_exists(path: Union[str, Path],
                        path_name: Optional[str] = None,
                        create: bool = False) -> bool:
    """Validate that a path exists.
    
    Args:
        path: Path to validate
        path_name: Human-readable name for error messages
        create: If True, create directory if it doesn't exist
        
    Returns:
        True if path exists (or was created)
        
    Raises:
        ValidationError: If path doesn't exist and create=False
        
    Example:
        >>> validate_path_exists('/path/to/data', 'data directory')
        True
        >>> validate_path_exists('/missing/path', 'config', create=True)
        True  # Created the directory
    """
    path = Path(path)
    
    if path.exists():
        return True
    
    if create:
        path.mkdir(parents=True, exist_ok=True)
        return True
    
    name = path_name or str(path)
    raise ValidationError(
        f"Required path does not exist: {name}\n"
        f"  Path: {path}\n"
        f"  Tip: Set create=True to auto-create, or create it manually."
    )


def validate_required_paths(config: Optional[Dict[str, Any]] = None,
                           create_missing: bool = False) -> List[str]:
    """Validate that all required paths from config exist.
    
    Checks paths marked as required in the configuration and ensures they exist.
    
    Args:
        config: Configuration dict. If None, uses get_config()
        create_missing: If True, create missing directories
        
    Returns:
        List of validated path names
        
    Raises:
        ValidationError: If any required path is missing and create_missing=False
        
    Example:
        In .workspace:
            workspace_root: /path/to/workspace
            paths:
              data: ./data
              models: ./models
            required_paths:
              - data
              - models
        
        >>> validate_required_paths()
        ['data', 'models']
        
        >>> validate_required_paths(create_missing=True)
        ['data', 'models']  # Creates missing directories
    """
    if config is None:
        config = get_config()
    
    root = get_workspace_root(config)
    paths = config.get('paths', {})
    required = config.get('required_paths', [])
    
    if not required:
        # No validation needed
        return []
    
    validated = []
    errors = []
    
    for path_name in required:
        if path_name not in paths:
            errors.append(
                f"Required path '{path_name}' not defined in configuration.\n"
                f"  Add it to the 'paths' section of your config file."
            )
            continue
        
        path_value = paths[path_name]
        resolved_path = resolve_path(path_value, root)
        
        try:
            validate_path_exists(resolved_path, path_name, create=create_missing)
            validated.append(path_name)
        except ValidationError as e:
            errors.append(str(e))
    
    if errors:
        error_msg = "Path validation failed:\n\n" + "\n\n".join(errors)
        raise ValidationError(error_msg)
    
    return validated


def validate_workspace_structure(required_files: Optional[List[str]] = None,
                                required_dirs: Optional[List[str]] = None,
                                config: Optional[Dict[str, Any]] = None) -> bool:
    """Validate overall workspace structure.
    
    Checks that required files and directories exist in the workspace.
    
    Args:
        required_files: List of required file paths (relative to root)
        required_dirs: List of required directory paths (relative to root)
        config: Configuration dict. If None, uses get_config()
        
    Returns:
        True if validation passes
        
    Raises:
        ValidationError: If validation fails
        
    Example:
        >>> validate_workspace_structure(
        ...     required_files=['README.md', 'setup.py'],
        ...     required_dirs=['src', 'tests']
        ... )
        True
    """
    if config is None:
        config = get_config()
    
    root = get_workspace_root(config)
    errors = []
    
    if required_files:
        for file_path in required_files:
            full_path = Path(root) / file_path
            if not full_path.is_file():
                errors.append(f"Required file missing: {file_path}")
    
    if required_dirs:
        for dir_path in required_dirs:
            full_path = Path(root) / dir_path
            if not full_path.is_dir():
                errors.append(f"Required directory missing: {dir_path}")
    
    if errors:
        error_msg = "Workspace structure validation failed:\n  " + "\n  ".join(errors)
        raise ValidationError(error_msg)
    
    return True


def check_path_accessible(path: Union[str, Path],
                         check_read: bool = True,
                         check_write: bool = False) -> bool:
    """Check if a path is accessible with required permissions.
    
    Args:
        path: Path to check
        check_read: Verify read access
        check_write: Verify write access
        
    Returns:
        True if accessible with required permissions
        
    Raises:
        ValidationError: If path is not accessible
        
    Example:
        >>> check_path_accessible('/path/to/data', check_read=True)
        True
        >>> check_path_accessible('/path/to/output', check_write=True)
        True
    """
    path = Path(path)
    
    if not path.exists():
        raise ValidationError(f"Path does not exist: {path}")
    
    if check_read and not os.access(path, os.R_OK):
        raise ValidationError(f"Path is not readable: {path}")
    
    if check_write and not os.access(path, os.W_OK):
        raise ValidationError(f"Path is not writable: {path}")
    
    return True

