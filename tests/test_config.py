"""Tests for configuration module."""

import os
import tempfile
import json
from pathlib import Path

from workspacer.core.config import (
    load_config,
    load_local_config,
    save_config,
    merge_configs,
    detect_config_format,
    get_config,
)


def test_detect_config_format():
    """Test config format detection."""
    assert detect_config_format('.workspace') == 'yaml'
    assert detect_config_format('.workspace.yml') == 'yaml'
    assert detect_config_format('config.json') == 'json'
    assert detect_config_format('.env') == 'env'
    assert detect_config_format('.workspace.env') == 'env'


def test_save_and_load_yaml():
    """Test saving and loading YAML config."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / '.workspace'
        
        test_config = {
            'workspace_root': tmpdir,
            'paths': {
                'data': './data',
                'models': './models'
            }
        }
        
        save_config(test_config, config_path, format='yaml')
        assert config_path.exists()
        
        loaded = load_config(config_path, search=False)
        assert loaded['workspace_root'] == tmpdir
        assert 'data' in loaded['paths']
        assert loaded['paths']['data'] == './data'


def test_save_and_load_json():
    """Test saving and loading JSON config."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / 'config.json'
        
        test_config = {
            'workspace_root': tmpdir,
            'paths': {
                'data': './data'
            }
        }
        
        save_config(test_config, config_path, format='json')
        assert config_path.exists()
        
        loaded = load_config(config_path, search=False)
        assert loaded['workspace_root'] == tmpdir
        assert 'data' in loaded['paths']


def test_save_and_load_env():
    """Test saving and loading ENV config."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / '.workspace.env'
        
        test_config = {
            'workspace_root': tmpdir,
            'paths': {
                'data': './data',
                'models': './models'
            }
        }
        
        save_config(test_config, config_path, format='env')
        assert config_path.exists()
        
        loaded = load_config(config_path, search=False)
        assert 'workspace_root' in loaded
        assert 'paths' in loaded
        assert 'data' in loaded['paths']


def test_merge_configs():
    """Test config merging."""
    base = {
        'workspace_root': '/base',
        'paths': {
            'data': './data',
            'models': './models'
        }
    }
    
    override = {
        'workspace_root': '/override',
        'paths': {
            'data': './new_data',
            'custom': './custom'
        }
    }
    
    merged = merge_configs(base, override)
    
    assert merged['workspace_root'] == '/override'
    assert merged['paths']['data'] == './new_data'
    assert merged['paths']['models'] == './models'
    assert merged['paths']['custom'] == './custom'


def test_load_config_default():
    """Test loading config with defaults when file doesn't exist."""
    with tempfile.TemporaryDirectory() as tmpdir:
        os.chdir(tmpdir)
        config = load_config('nonexistent.workspace', search=False)
        assert 'workspace_root' in config
        assert 'paths' in config


def test_local_config_override():
    """Test local config overrides project config."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project_config = Path(tmpdir) / '.workspace'
        local_config = Path(tmpdir) / '.workspace.local'
        
        project = {
            'workspace_root': '/project',
            'paths': {'data': './data'}
        }
        
        local = {
            'workspace_root': '/local',
            'paths': {'data': './local_data'}
        }
        
        save_config(project, project_config)
        save_config(local, local_config)
        
        loaded_project = load_config(project_config, search=False)
        loaded_local = load_local_config(local_config)
        
        merged = merge_configs(loaded_project, loaded_local)
        
        assert merged['workspace_root'] == '/local'
        assert merged['paths']['data'] == './local_data'


if __name__ == '__main__':
    print("Running config tests...")
    
    test_detect_config_format()
    print("✓ Config format detection")
    
    test_save_and_load_yaml()
    print("✓ YAML save/load")
    
    test_save_and_load_json()
    print("✓ JSON save/load")
    
    test_save_and_load_env()
    print("✓ ENV save/load")
    
    test_merge_configs()
    print("✓ Config merging")
    
    test_load_config_default()
    print("✓ Default config loading")
    
    test_local_config_override()
    print("✓ Local config override")
    
    print("\nAll config tests passed!")

