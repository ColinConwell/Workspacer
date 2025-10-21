# Examples

Common usage patterns and examples for workspacer.

## Basic Setup

### Simple Script

```python
import workspacer

# Setup workspace from .workspace file
ws = workspacer.setup_workspace()

# Access configured paths
data_path = ws.paths.data
models_path = ws.paths.models

# Import from custom code paths
from my_utils import helper_functions
```

### Jupyter Notebook

```python
import workspacer

# Setup with verbose output
ws = workspacer.setup_workspace(verbose=True)
# Output:
# Workspace root: /path/to/project
# Configured paths: data, models, src
# Added to sys.path: src

# Now can import custom modules
from src.data_loader import load_dataset
from src.models import MyModel

# Access paths
data = load_dataset(ws.paths.raw_data)
```

## Path Management

### Adding Paths Manually

```python
import workspacer

# Add specific path
workspacer.add_path('/path/to/custom/code')

# Add from configuration
ws = workspacer.setup_workspace(auto_add_paths=False)
ws.paths.add('custom_code')

# Add to front of sys.path (higher priority)
workspacer.add_path('/priority/path', position='prepend')
```

### Accessing Paths

```python
import workspacer

ws = workspacer.setup_workspace()

# As attributes
print(ws.paths.data)
print(ws.paths.models)

# With fallback
custom_path = ws.paths.get('custom', '/default/path')

# List all configured paths
all_paths = ws.paths.list()
print(all_paths)  # ['data', 'models', 'src']

# Get workspace root
root = workspacer.get_workspace_root()
```

## Validation

### Basic Validation

```python
import workspacer

# Validate required paths exist
ws = workspacer.setup_workspace(validate=True)
```

Configuration:

```yaml
workspace_root: /path/to/project
paths:
  data: ./data
  models: ./models
required_paths:
  - data
  - models
```

### Create Missing Directories

```python
import workspacer

# Create required directories if missing
ws = workspacer.setup_workspace(
    validate=True,
    create_missing=True
)
```

### Manual Validation

```python
import workspacer
from workspacer import ValidationError

try:
    workspacer.validate_required_paths()
    print("All required paths exist!")
except ValidationError as e:
    print(f"Validation failed: {e}")
```

## Configuration Management

### Loading Configuration

```python
import workspacer

# Load project config
config = workspacer.load_config('.workspace')

# Load local override
local = workspacer.load_local_config('.workspace.local')

# Get merged config
merged = workspacer.get_config()

print(merged['workspace_root'])
print(merged['paths'])
```

### Creating Configuration

```python
import workspacer

# Initialize new workspace
workspacer.init_workspace(
    directory='.',
    paths={
        'data': './data',
        'models': './models',
        'src': './src'
    }
)

# Save custom config
config = {
    'workspace_root': '/path/to/project',
    'paths': {
        'data': './data',
        'models': './models'
    }
}
workspacer.save_config(config, '.workspace')
```

## Device Management (Optional)

Requires `pip install workspacer[full]`.

### GPU Information

```python
from workspacer.utils import devices

# Count CUDA devices
n_gpus = devices.count_cuda_devices()
print(f"Found {n_gpus} GPUs")

# Get device info
info = devices.get_device_info()
print(info)
# {'cuda': {'available': True, 'count': 2},
#  'mps': {'available': False, 'count': 0},
#  'default': 'cuda'}

# CUDA device report
devices.cuda_device_report()
# (0) NVIDIA RTX 3090: 24.0 GB (95.2% Free)
# (1) NVIDIA RTX 3090: 24.0 GB (94.8% Free)
```

### Setting Visible Devices

```python
from workspacer.utils import devices

# Set visible CUDA devices
devices.set_cuda_visibles(0, 1)  # Use GPUs 0 and 1

# CPU only
devices.set_cuda_visibles()
```

### MPS Support (Apple Silicon)

```python
from workspacer.utils import devices

# Check MPS availability
mps_count = devices.count_mps_devices()
if mps_count > 0:
    print("MPS available!")
```

## IPython Utilities

### Autoreload

```python
from workspacer.utils import settings

# Enable autoreload in Jupyter/IPython
settings.set_autoreload('complete')

# Now modules auto-reload on changes
```

### Environment Variables

```python
from workspacer.utils import settings

# Get filtered environment variables
env = settings.get_main_env_settings()
print(env)

# Save to JSON
settings.save_main_env_settings_to_json('env_backup.json')

# Hide warnings
settings.hide_warnings()
```

## Archive Creation

### Backup Code

```python
from workspacer.utils import archive

# Quick code backup
archive.backup_code('my_project_backup')
# Creates my_project_backup.zip with .py, .ipynb, .md files

# Custom patterns
archive.backup_code(
    'custom_backup',
    inclusions=['.py', '.yaml', '.txt'],
    exclusions=['.pyc', '__pycache__', '.git']
)
```

### Create Archives

```python
from workspacer.utils import archive

# Create tar.bz2 archive
archive.create_archive(
    'data_backup',
    paths=['./data', './models'],
    archive_type='tar.bz2'
)

# Create zip archive
archive.create_archive(
    'code_backup.zip',
    paths=['./src', './notebooks'],
    archive_type='zip'
)
```

## Directory Structure

### Print Structure

```python
from workspacer.utils import structure

# Print directory tree
structure.print_directory_structure('.')
# — project/
# —— __init__.py
# —— config.py
# — tests/
# —— test_config.py

# Filter by pattern
structure.print_directory_structure('.', include='.py')

# Exclude patterns
structure.print_directory_structure('.', exclude='__pycache__')
```

### List Files

```python
from workspacer.utils import structure

# List Python files
py_files = structure.list_files('.', pattern='.py')
print(py_files)

# Get directory size
size = structure.get_directory_size('.')
formatted = structure.format_size(size)
print(f"Directory size: {formatted}")
```

## Complete Example

Here's a complete example for a machine learning project:

```python
# train_model.py
import workspacer
from workspacer.utils import devices, settings

# Setup workspace
ws = workspacer.setup_workspace(
    validate=True,
    create_missing=True,
    verbose=True
)

# Setup environment
if devices.count_cuda_devices() > 0:
    devices.set_cuda_visibles(0)  # Use first GPU

settings.hide_warnings()

# Import custom modules (now in sys.path)
from src.data import DataLoader
from src.models import Transformer
from src.training import Trainer

# Use configured paths
data_path = ws.paths.raw_data
model_dir = ws.paths.models
log_dir = ws.paths.logs

# Train model
loader = DataLoader(data_path)
model = Transformer()
trainer = Trainer(model, loader, model_dir, log_dir)
trainer.train()
```

Configuration (`.workspace`):

```yaml
workspace_root: /path/to/ml_project

paths:
  raw_data: ./data/raw
  processed_data: ./data/processed
  models: ./models
  logs: ./logs
  checkpoints: ./checkpoints
  src: ./src

required_paths:
  - raw_data
  - models
  - logs
```

