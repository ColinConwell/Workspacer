"""Archive creation utilities for backing up code and data.

Provides functions for creating compressed archives (zip, tar.gz, tar.bz2, gzip).
"""

import os
import shutil
import gzip
import tarfile
import zipfile
from pathlib import Path
from typing import List, Optional

try:
    from tqdm.auto import tqdm
    HAS_TQDM = True
except ImportError:
    HAS_TQDM = False


def count_files(path: Optional[str] = None,
               inclusions: Optional[List[str]] = None,
               exclusions: Optional[List[str]] = None) -> int:
    """Count files matching inclusion/exclusion patterns.
    
    Args:
        path: Directory to count files in. Defaults to current directory.
        inclusions: File patterns to include (e.g., ['.py', '.ipynb'])
        exclusions: File patterns to exclude (e.g., ['.pyc', '__pycache__'])
        
    Returns:
        Total number of matching files
        
    Example:
        >>> count = count_files(inclusions=['.py', '.ipynb'])
        >>> print(f"Found {count} Python files")
    """
    if path is None or path == 'auto':
        path = os.getcwd()
    
    if inclusions is None or inclusions == 'auto':
        inclusions = ['.ipynb', '.py', '.R', '.Rmd']
    
    if exclusions is None or exclusions == 'auto':
        exclusions = ['.pyc', '.ipynb_checkpoint', '__pycache__']
    
    file_count = 0
    for root, dirs, files in os.walk(path):
        for file in files:
            if any(ext in file for ext in inclusions):
                if not any(ext in file or ext in root for ext in exclusions):
                    file_count += 1
    
    return file_count


def create_archive(archive_name: str,
                  paths: List[str],
                  archive_type: str = 'tar.bz2',
                  add_ext: bool = True,
                  show_progress: bool = True) -> None:
    """Create a compressed archive from files/directories.
    
    Args:
        archive_name: Name of the archive to create
        paths: List of file/directory paths to include
        archive_type: Archive format ('zip', 'tar.gz', 'tar.bz2', 'gzip')
        add_ext: If True, automatically add file extension
        show_progress: If True, show progress bar (requires tqdm)
        
    Example:
        >>> create_archive('backup', ['src/', 'data/'], archive_type='tar.bz2')
        >>> create_archive('code.zip', ['*.py'], archive_type='zip')
    """
    if add_ext and archive_name.split('.')[-1] != archive_type.split('.')[-1]:
        if len(archive_name.split('.')) == 1:
            archive_name += '.' + archive_type
    
    if archive_type in ['tar.bz2', 'tar.gz']:
        _create_tar_archive(archive_name, paths, archive_type, show_progress)
    elif archive_type == 'zip':
        _create_zip_archive(archive_name, paths, show_progress)
    elif archive_type == 'gzip':
        _create_gzip_archive(archive_name, paths)
    else:
        raise ValueError(
            f"Unsupported archive type: {archive_type}. "
            "Choose from: 'tar.bz2', 'tar.gz', 'zip', 'gzip'"
        )


def _create_tar_archive(archive_name: str,
                       paths: List[str],
                       archive_type: str,
                       show_progress: bool) -> None:
    """Create tar archive (internal helper)."""
    mode = "w:gz" if archive_type == 'tar.gz' else "w:bz2"
    
    with tarfile.open(archive_name, mode) as tar:
        for path in paths:
            if os.path.exists(path):
                tar.add(path, arcname=os.path.basename(path))
            else:
                print(f"Path not found: {path}")


def _create_zip_archive(archive_name: str,
                       paths: List[str],
                       show_progress: bool) -> None:
    """Create zip archive (internal helper)."""
    with zipfile.ZipFile(archive_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for path in paths:
            if os.path.exists(path):
                if os.path.isdir(path):
                    # Walk directory and add all files
                    for root, dirs, files in os.walk(path):
                        for file in files:
                            file_path = os.path.join(root, file)
                            arcname = os.path.relpath(file_path, os.path.join(path, '..'))
                            zipf.write(file_path, arcname)
                else:
                    # Add single file
                    zipf.write(path, os.path.basename(path))
            else:
                print(f"Path not found: {path}")


def _create_gzip_archive(archive_name: str,
                        paths: List[str]) -> None:
    """Create gzip archive (internal helper)."""
    if len(paths) > 1:
        print("Warning: Gzip does not support multiple files. Only the first file will be compressed.")
    
    if os.path.exists(paths[0]):
        with open(paths[0], 'rb') as f_in:
            with gzip.open(archive_name, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)
    else:
        print(f"Path not found: {paths[0]}")


def backup_code(archive_name: str,
               path: Optional[str] = None,
               inclusions: Optional[List[str]] = None,
               exclusions: Optional[List[str]] = None,
               verbose: bool = True) -> None:
    """Create a backup archive of code files.
    
    Convenience function for backing up code with sensible defaults.
    
    Args:
        archive_name: Name for the backup archive
        path: Directory to backup. Defaults to current directory.
        inclusions: File patterns to include
        exclusions: File patterns to exclude
        verbose: If True, print file count
        
    Example:
        >>> backup_code('my_project_backup')
        Total Script Count: 45
        Created archive: my_project_backup.zip
    """
    if path is None or path == 'auto':
        path = os.getcwd()
    
    if inclusions is None or inclusions == 'auto':
        inclusions = ['.ipynb', '.py', '.R', '.Rmd', '.md']
    
    if exclusions is None or exclusions == 'auto':
        exclusions = ['.pyc', '.ipynb_checkpoint', '__pycache__', '.git']
    
    if verbose:
        file_count = count_files(path, inclusions, exclusions)
        print(f'Total Script Count: {file_count}')
    
    # Create archive with only matching files
    if not archive_name.endswith('.zip'):
        archive_name += '.zip'
    
    with zipfile.ZipFile(archive_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(path):
            # Skip excluded directories
            dirs[:] = [d for d in dirs if not any(exc in d for exc in exclusions)]
            
            for file in files:
                if any(inc in file for inc in inclusions):
                    if not any(exc in file or exc in root for exc in exclusions):
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, path)
                        zipf.write(file_path, arcname)
    
    if verbose:
        print(f'Created archive: {archive_name}')

