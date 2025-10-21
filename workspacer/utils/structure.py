"""Directory structure utilities for visualizing project layouts."""

import os
from typing import Optional, Union, List


def print_directory_structure(root_dir: str,
                              max_depth: int = 2,
                              include: Optional[Union[str, List[str]]] = None,
                              exclude: Optional[Union[str, List[str]]] = None) -> None:
    """Print a visual tree structure of a directory.
    
    Args:
        root_dir: Root directory to visualize
        max_depth: Maximum depth to traverse
        include: Pattern(s) to include (only show matching entries)
        exclude: Pattern(s) to exclude (hide matching entries)
        
    Example:
        >>> print_directory_structure('.')
        — workspace/
        —— __init__.py
        —— config.py
        — tests/
        —— test_config.py
        
        >>> print_directory_structure('.', include='.py')
        —— __init__.py
        —— config.py
        —— test_config.py
        
        >>> print_directory_structure('.', exclude='__pycache__')
    """
    root_dir_depth = root_dir.rstrip(os.sep).count(os.sep)
    
    def check_pattern(entry: str,
                     patterns: Union[str, List[str]],
                     exclude: bool = False) -> bool:
        """Check if entry matches any pattern."""
        if not isinstance(patterns, list):
            patterns = [patterns]
        match = any(pattern in entry for pattern in patterns)
        return match if not exclude else not match
    
    for root, dirs, files in os.walk(root_dir):
        current_depth = root.count(os.sep)
        if current_depth - root_dir_depth >= max_depth:
            dirs[:] = []  # Stop traversing further
            continue
        
        # Skip directories without files and beyond max_depth
        if not files and not dirs and current_depth - root_dir_depth >= max_depth - 1:
            continue
        
        # Determine the indentation level
        level = current_depth - root_dir_depth
        indent = '—' * (level + 1)
        
        entries = []
        
        # Add current directory
        subdir = os.path.basename(root)
        if subdir:
            entries.append(f"{indent} {subdir}/")
        
        # Add files
        subindent = '—' * (level + 2)
        for file in files:
            entries.append(f"{subindent} {file}")
        
        # Filter entries
        if include is not None:
            entries = [entry for entry in entries if check_pattern(entry, include, False)]
        
        if exclude is not None:
            entries = [entry for entry in entries if check_pattern(entry, exclude, True)]
        
        if len(entries) >= 1:
            print('\n'.join(entries))


def list_files(root_dir: str,
              pattern: Optional[str] = None,
              recursive: bool = True) -> List[str]:
    """List files in a directory, optionally filtered by pattern.
    
    Args:
        root_dir: Directory to list files from
        pattern: Optional pattern to filter files (e.g., '.py')
        recursive: If True, search recursively
        
    Returns:
        List of file paths (relative to root_dir)
        
    Example:
        >>> files = list_files('.', pattern='.py')
        >>> print(files)
        ['config.py', 'utils/settings.py', 'core/paths.py']
    """
    files = []
    
    if recursive:
        for root, dirs, filenames in os.walk(root_dir):
            for filename in filenames:
                if pattern is None or pattern in filename:
                    rel_path = os.path.relpath(os.path.join(root, filename), root_dir)
                    files.append(rel_path)
    else:
        for entry in os.listdir(root_dir):
            full_path = os.path.join(root_dir, entry)
            if os.path.isfile(full_path):
                if pattern is None or pattern in entry:
                    files.append(entry)
    
    return files


def get_directory_size(root_dir: str,
                      include_hidden: bool = False) -> int:
    """Get total size of a directory in bytes.
    
    Args:
        root_dir: Directory to measure
        include_hidden: If True, include hidden files/directories
        
    Returns:
        Total size in bytes
        
    Example:
        >>> size = get_directory_size('.')
        >>> print(f"Directory size: {size / 1024 / 1024:.2f} MB")
    """
    total_size = 0
    
    for root, dirs, files in os.walk(root_dir):
        # Filter hidden directories if needed
        if not include_hidden:
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            files = [f for f in files if not f.startswith('.')]
        
        for file in files:
            file_path = os.path.join(root, file)
            if os.path.exists(file_path):
                total_size += os.path.getsize(file_path)
    
    return total_size


def format_size(size_bytes: int) -> str:
    """Format bytes as human-readable string.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted string (e.g., '1.5 MB')
        
    Example:
        >>> print(format_size(1536000))
        1.46 MB
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"

