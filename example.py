"""Example usage of workspacer package.

This script demonstrates various ways to use workspacer for managing
workspace paths and configurations.
"""

import workspacer

# Example 1: Basic setup
print("=" * 60)
print("Example 1: Basic Workspace Setup")
print("=" * 60)

# Setup workspace from .workspace configuration file
# This loads config, validates paths (if requested), and adds paths to sys.path
ws = workspacer.setup_workspace(verbose=True)

print(f"\nWorkspace root: {workspacer.get_workspace_root()}")
print(f"Available paths: {ws.paths.list()}")

# Example 2: Accessing configured paths
print("\n" + "=" * 60)
print("Example 2: Accessing Paths")
print("=" * 60)

# Access paths as attributes
if 'data' in ws.paths.list():
    print(f"Data path: {ws.paths.data}")

# Access with fallback
custom_path = ws.paths.get('custom', '/default/path')
print(f"Custom path (with fallback): {custom_path}")

# Example 3: Manual path management
print("\n" + "=" * 60)
print("Example 3: Manual Path Management")
print("=" * 60)

# Add a path manually
workspacer.add_path('./my_code')
print("Added './my_code' to sys.path")

# Check added paths
added_paths = workspacer.get_added_paths()
print(f"Paths added since init: {len(added_paths)}")

# Example 4: Configuration management
print("\n" + "=" * 60)
print("Example 4: Configuration")
print("=" * 60)

# Load configuration
config = workspacer.get_config()
print(f"Workspace root from config: {config.get('workspace_root')}")
print(f"Configured paths: {list(config.get('paths', {}).keys())}")

# Example 5: CLI Usage (commented out, run from terminal)
print("\n" + "=" * 60)
print("Example 5: CLI Commands")
print("=" * 60)
print("""
CLI commands (run these in your terminal):

# Initialize a new workspace
$ workspacer init

# View configuration
$ workspacer config

# Validate paths
$ workspacer validate

# List configured paths
$ workspacer paths

# Get workspace info
$ workspacer info

# Add path from config to sys.path
$ workspacer add data --from-config
""")

# Example 6: Path validation
print("=" * 60)
print("Example 6: Path Validation")
print("=" * 60)

try:
    # Validate required paths (if specified in config)
    validated = workspacer.validate_required_paths()
    if validated:
        print(f"✓ Validated {len(validated)} required path(s)")
    else:
        print("No required paths specified in configuration")
except workspacer.ValidationError as e:
    print(f"Validation failed: {e}")

# Example 7: Using optional utilities (if installed)
print("\n" + "=" * 60)
print("Example 7: Optional Utilities")
print("=" * 60)

try:
    from workspacer.utils import devices
    
    # Check available devices
    device_info = devices.get_device_info()
    print(f"CUDA available: {device_info['cuda']['available']}")
    print(f"MPS available: {device_info['mps']['available']}")
    print(f"Default device: {device_info['default']}")
    
    if device_info['cuda']['available']:
        print(f"CUDA device count: {device_info['cuda']['count']}")
        
except ImportError:
    print("Optional device utilities not installed.")
    print("Install with: pip install workspacer[full]")

try:
    from workspacer.utils import settings
    
    print("\nIPython utilities available:")
    print("- settings.set_autoreload('complete')")
    print("- settings.hide_warnings()")
    print("- settings.get_main_env_settings()")
    
except ImportError:
    pass

try:
    from workspacer.utils import archive, structure
    
    print("\nUtility functions available:")
    print("- archive.backup_code('backup_name')")
    print("- structure.print_directory_structure('.')")
    
except ImportError:
    pass

# Example 8: Creating a workspace configuration
print("\n" + "=" * 60)
print("Example 8: Creating Configuration")
print("=" * 60)
print("""
Create a .workspace configuration file:

# Via Python
workspacer.init_workspace(
    directory='.',
    paths={
        'data': './data',
        'models': './models',
        'notebooks': './notebooks',
        'src': './src'
    }
)

# Via CLI
$ workspacer init --paths data=./data models=./models src=./src

# Example .workspace file content:
workspace_root: /path/to/your/project
paths:
  data: ./data
  models: ./models
  notebooks: ./notebooks
  src: ./src
required_paths:
  - data
  - models
""")

print("\n" + "=" * 60)
print("Example completed!")
print("=" * 60)
print("\nFor more examples, see: https://colinconwell.github.io/Workspacer/examples/")
