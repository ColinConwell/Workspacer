"""Basic tests to verify workspacer installation and functionality."""

def test_imports():
    """Test that all core modules can be imported."""
    print("Testing imports...")
    
    import workspacer
    print(f"✓ workspacer version: {workspacer.__version__}")
    
    from workspacer import setup_workspace, PathManager
    print("✓ Main functions imported")
    
    from workspacer.core import config, paths, validation
    print("✓ Core modules imported")
    
    from workspacer.utils import settings, structure
    print("✓ Basic utils imported")
    
    # Optional imports
    try:
        from workspacer.utils import devices, archive
        print("✓ Optional utils imported (full installation)")
    except ImportError:
        print("⚠ Optional utils not available (install with: pip install workspacer[full])")
    
    print("\nAll imports successful!")


def test_path_manager():
    """Test PathManager functionality."""
    print("\nTesting PathManager...")
    
    from workspacer.core.paths import PathManager
    from workspacer.core.config import merge_configs
    
    # Create test config
    config = {
        'workspace_root': '/tmp/test_workspace',
        'paths': {
            'data': './data',
            'models': './models'
        }
    }
    
    pm = PathManager(config)
    print(f"✓ PathManager created: {pm}")
    print(f"✓ Root: {pm.root}")
    print(f"✓ Available paths: {pm.list()}")
    
    print("\nPathManager tests passed!")


def test_config():
    """Test configuration loading."""
    print("\nTesting configuration...")
    
    from workspacer.core.config import load_config, save_config, merge_configs
    import tempfile
    import os
    
    # Create temporary config
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = os.path.join(tmpdir, '.workspace')
        
        test_config = {
            'workspace_root': tmpdir,
            'paths': {'test': './test'}
        }
        
        save_config(test_config, config_path)
        print(f"✓ Config saved to {config_path}")
        
        loaded = load_config(config_path, search=False)
        print(f"✓ Config loaded: {list(loaded.keys())}")
        
        # Test merge
        override = {'paths': {'test2': './test2'}}
        merged = merge_configs(test_config, override)
        print(f"✓ Configs merged: {len(merged['paths'])} paths")
    
    print("\nConfiguration tests passed!")


if __name__ == '__main__':
    print("="  * 60)
    print("Workspacer Basic Tests")
    print("=" * 60)
    
    try:
        test_imports()
        test_path_manager()
        test_config()
        
        print("\n" + "=" * 60)
        print("All tests passed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()

