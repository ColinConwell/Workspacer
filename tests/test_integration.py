"""Integration tests for workspacer."""

import tempfile
from pathlib import Path

import workspacer
from workspacer import setup_workspace, PathManager
from workspacer.core.config import save_config


def test_basic_workflow():
    """Test basic workspace setup workflow."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create config
        config_path = Path(tmpdir) / '.workspace'
        config = {
            'workspace_root': tmpdir,
            'paths': {
                'data': './data',
                'models': './models',
                'src': './src'
            }
        }
        save_config(config, config_path)
        
        # Create directories
        (Path(tmpdir) / 'data').mkdir()
        (Path(tmpdir) / 'models').mkdir()
        (Path(tmpdir) / 'src').mkdir()
        
        # Setup workspace
        ws = setup_workspace(
            config_path=str(config_path),
            validate=False,
            auto_add_paths=False
        )
        
        assert ws.root == tmpdir
        assert 'data' in ws.list()
        assert 'models' in ws.list()
        assert 'src' in ws.list()


def test_init_workspace():
    """Test workspace initialization."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_file = workspacer.init_workspace(
            directory=tmpdir,
            paths={'data': './data', 'models': './models'}
        )
        
        assert Path(config_file).exists()
        
        # Load and verify
        config = workspacer.load_config(config_file, search=False)
        assert 'workspace_root' in config
        assert 'paths' in config
        assert 'data' in config['paths']


def test_path_manager_integration():
    """Test PathManager with real config."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config = {
            'workspace_root': tmpdir,
            'paths': {
                'data': './data',
                'models': './models'
            }
        }
        
        pm = PathManager(config)
        
        # Test attribute access (resolves path without checking existence)
        data_path = pm.data
        expected = str(Path(tmpdir) / 'data')
        assert data_path == expected
        
        # Test get method
        models_path = pm.get('models')
        assert models_path is not None
        
        # Test default
        custom = pm.get('custom', '/default')
        assert custom == '/default'


def test_validation_workflow():
    """Test validation workflow."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / '.workspace'
        config = {
            'workspace_root': tmpdir,
            'paths': {
                'data': './data',
                'models': './models'
            },
            'required_paths': ['data', 'models']
        }
        save_config(config, config_path)
        
        # Should create missing directories
        ws = setup_workspace(
            config_path=str(config_path),
            validate=True,
            create_missing=True,
            auto_add_paths=False
        )
        
        # Verify directories were created
        assert (Path(tmpdir) / 'data').exists()
        assert (Path(tmpdir) / 'models').exists()


def test_local_override():
    """Test local config override."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project_config = Path(tmpdir) / '.workspace'
        local_config = Path(tmpdir) / '.workspace.local'
        
        project = {
            'workspace_root': tmpdir,
            'paths': {'data': './data'}
        }
        
        local = {
            'paths': {'data': './local_data'}
        }
        
        save_config(project, project_config)
        save_config(local, local_config)
        
        ws = setup_workspace(
            config_path=str(project_config),
            local_config=str(local_config),
            auto_add_paths=False
        )
        
        # Should use local override (ws is a PathManager instance)
        data_path = ws.data
        assert 'local_data' in data_path


if __name__ == '__main__':
    print("Running integration tests...")
    
    test_basic_workflow()
    print("✓ Basic workflow")
    
    test_init_workspace()
    print("✓ Workspace initialization")
    
    test_path_manager_integration()
    print("✓ PathManager integration")
    
    test_validation_workflow()
    print("✓ Validation workflow")
    
    test_local_override()
    print("✓ Local config override")
    
    print("\nAll integration tests passed!")

