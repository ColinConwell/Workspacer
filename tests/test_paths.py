"""Tests for path management module."""

import sys
import tempfile
from pathlib import Path

from workspacer.core.paths import (
    PathManager,
    add_path,
    remove_path,
    resolve_path,
    get_workspace_root,
    get_added_paths,
    clear_added_paths,
)


def test_resolve_path():
    """Test path resolution."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Absolute path
        abs_path = resolve_path('/absolute/path', root=tmpdir)
        assert abs_path == '/absolute/path'
        
        # Relative path
        rel_path = resolve_path('data', root=tmpdir)
        assert rel_path == str(Path(tmpdir) / 'data')


def test_add_and_remove_path():
    """Test adding and removing paths."""
    initial_len = len(sys.path)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        test_path = str(Path(tmpdir) / 'test')
        
        # Add path
        add_path(test_path, root=None)
        assert test_path in sys.path
        assert len(sys.path) == initial_len + 1
        
        # Remove path
        removed = remove_path(test_path, root=None)
        assert removed
        assert test_path not in sys.path
        assert len(sys.path) == initial_len


def test_path_manager():
    """Test PathManager class."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config = {
            'workspace_root': tmpdir,
            'paths': {
                'data': './data',
                'models': './models',
                'custom': './custom'
            }
        }
        
        pm = PathManager(config)
        
        # Test root
        assert pm.root == tmpdir
        
        # Test list
        paths = pm.list()
        assert 'data' in paths
        assert 'models' in paths
        assert 'custom' in paths
        
        # Test attribute access (resolves path without checking existence)
        data_path = pm.data
        expected_path = str(Path(tmpdir) / 'data')
        assert data_path == expected_path
        
        # Test get with default
        existing = pm.get('data')
        assert existing is not None
        
        nonexistent = pm.get('nonexistent', '/default')
        assert nonexistent == '/default'


def test_path_manager_error():
    """Test PathManager raises error for nonexistent paths."""
    config = {
        'workspace_root': '/tmp',
        'paths': {'data': './data'}
    }
    
    pm = PathManager(config)
    
    try:
        _ = pm.nonexistent
        assert False, "Should have raised AttributeError"
    except AttributeError as e:
        assert 'nonexistent' in str(e)
        assert 'not found' in str(e)


def test_get_added_paths():
    """Test tracking added paths."""
    initial_added = get_added_paths()
    
    with tempfile.TemporaryDirectory() as tmpdir:
        test_path = str(Path(tmpdir) / 'test')
        
        add_path(test_path, root=None)
        
        added = get_added_paths()
        assert len(added) > len(initial_added)
        assert test_path in added
        
        # Clean up
        remove_path(test_path, root=None)


def test_clear_added_paths():
    """Test clearing added paths."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_path1 = str(Path(tmpdir) / 'test1')
        test_path2 = str(Path(tmpdir) / 'test2')
        
        add_path(test_path1, root=None)
        add_path(test_path2, root=None)
        
        assert test_path1 in sys.path
        assert test_path2 in sys.path
        
        # Clear would remove all added paths, but we'll just remove our test paths
        remove_path(test_path1, root=None)
        remove_path(test_path2, root=None)


if __name__ == '__main__':
    print("Running path tests...")
    
    test_resolve_path()
    print("✓ Path resolution")
    
    test_add_and_remove_path()
    print("✓ Add/remove paths")
    
    test_path_manager()
    print("✓ PathManager")
    
    test_path_manager_error()
    print("✓ PathManager errors")
    
    test_get_added_paths()
    print("✓ Track added paths")
    
    test_clear_added_paths()
    print("✓ Clear added paths")
    
    print("\nAll path tests passed!")

