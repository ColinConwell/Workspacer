"""Tests for validation module."""

import tempfile
from pathlib import Path

from workspacer.core.validation import (
    validate_path_exists,
    validate_required_paths,
    validate_workspace_structure,
    check_path_accessible,
    ValidationError,
)


def test_validate_path_exists():
    """Test path existence validation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        existing = Path(tmpdir) / 'existing'
        existing.mkdir()
        
        # Should pass for existing path
        result = validate_path_exists(existing)
        assert result is True
        
        # Should fail for non-existing path
        nonexistent = Path(tmpdir) / 'nonexistent'
        try:
            validate_path_exists(nonexistent)
            assert False, "Should have raised ValidationError"
        except ValidationError as e:
            assert 'does not exist' in str(e)


def test_validate_path_exists_create():
    """Test path creation during validation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        new_path = Path(tmpdir) / 'new_dir'
        
        assert not new_path.exists()
        
        # Should create the path
        result = validate_path_exists(new_path, create=True)
        assert result is True
        assert new_path.exists()


def test_validate_required_paths():
    """Test required paths validation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        data_dir = Path(tmpdir) / 'data'
        models_dir = Path(tmpdir) / 'models'
        
        data_dir.mkdir()
        models_dir.mkdir()
        
        config = {
            'workspace_root': tmpdir,
            'paths': {
                'data': './data',
                'models': './models'
            },
            'required_paths': ['data', 'models']
        }
        
        validated = validate_required_paths(config)
        assert len(validated) == 2
        assert 'data' in validated
        assert 'models' in validated


def test_validate_required_paths_missing():
    """Test validation fails for missing required paths."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config = {
            'workspace_root': tmpdir,
            'paths': {
                'data': './data',
                'models': './models'
            },
            'required_paths': ['data', 'models']
        }
        
        try:
            validate_required_paths(config)
            assert False, "Should have raised ValidationError"
        except ValidationError as e:
            assert 'validation failed' in str(e).lower()


def test_validate_required_paths_create():
    """Test creating missing required paths."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config = {
            'workspace_root': tmpdir,
            'paths': {
                'data': './data',
                'models': './models'
            },
            'required_paths': ['data', 'models']
        }
        
        validated = validate_required_paths(config, create_missing=True)
        assert len(validated) == 2
        
        # Verify directories were created
        assert (Path(tmpdir) / 'data').exists()
        assert (Path(tmpdir) / 'models').exists()


def test_validate_workspace_structure():
    """Test workspace structure validation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create test structure
        (Path(tmpdir) / 'README.md').touch()
        (Path(tmpdir) / 'src').mkdir()
        
        config = {
            'workspace_root': tmpdir
        }
        
        result = validate_workspace_structure(
            required_files=['README.md'],
            required_dirs=['src'],
            config=config
        )
        assert result is True


def test_validate_workspace_structure_missing():
    """Test workspace structure validation with missing items."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config = {
            'workspace_root': tmpdir
        }
        
        try:
            validate_workspace_structure(
                required_files=['README.md'],
                required_dirs=['src'],
                config=config
            )
            assert False, "Should have raised ValidationError"
        except ValidationError as e:
            assert 'missing' in str(e).lower()


def test_check_path_accessible():
    """Test path accessibility checking."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = Path(tmpdir) / 'test.txt'
        test_file.write_text('test')
        
        # Should pass for readable file
        result = check_path_accessible(test_file, check_read=True)
        assert result is True
        
        # Should pass for writable directory
        result = check_path_accessible(tmpdir, check_write=True)
        assert result is True


if __name__ == '__main__':
    print("Running validation tests...")
    
    test_validate_path_exists()
    print("✓ Path existence validation")
    
    test_validate_path_exists_create()
    print("✓ Path creation")
    
    test_validate_required_paths()
    print("✓ Required paths validation")
    
    test_validate_required_paths_missing()
    print("✓ Missing required paths detection")
    
    test_validate_required_paths_create()
    print("✓ Create missing required paths")
    
    test_validate_workspace_structure()
    print("✓ Workspace structure validation")
    
    test_validate_workspace_structure_missing()
    print("✓ Missing structure detection")
    
    test_check_path_accessible()
    print("✓ Path accessibility check")
    
    print("\nAll validation tests passed!")

