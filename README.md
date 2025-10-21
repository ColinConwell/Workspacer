# Workspacer

Quick setup of workspaces for custom data science projects.

## Installation

```bash
pip install workspacer
```

## Quick Start

1. Create a `.workspace` configuration file:

```yaml
workspace_root: /path/to/your/workspace
paths:
  data: ./data
  models: ./models
  src: ./src
```

2. Use in your Python code:

```python
import workspacer

# Setup workspace
ws = workspacer.setup_workspace()

# Access configured paths
print(ws.paths.data)    # /path/to/your/workspace/data
print(ws.paths.models)  # /path/to/your/workspace/models

# Import from src (automatically added to sys.path)
from my_module import my_function
```

3. Or use the CLI:

```bash
# Initialize a workspace
workspacer init

# View configuration
workspacer config

# Validate paths
workspacer validate
```

## Key Features

**Simple Configuration**
- Define paths once in `.workspace` files
- Support for YAML, JSON, and ENV formats
- Local overrides with `.workspace.local`

**Dynamic Path Access**
- Access paths as attributes: `workspace.paths.data`
- Automatic resolution relative to workspace root
- Path validation with helpful error messages

**Automatic Import Management**
- Configured paths automatically added to `sys.path`
- Import custom modules from anywhere in your project
- Clean up and reset paths when needed

**Optional Utilities**
- GPU/MPS device management (requires torch)
- IPython autoreload and environment helpers
- Code archiving and directory structure tools

## Documentation

Full documentation: https://colinconwell.github.io/Workspacer

- [Installation](https://colinconwell.github.io/Workspacer/installation/)
- [Configuration](https://colinconwell.github.io/Workspacer/configuration/)
- [Examples](https://colinconwell.github.io/Workspacer/examples/)
- [API Reference](https://colinconwell.github.io/Workspacer/api/core/config/)

## Example Workflows

### Data Science Project

```yaml
# .workspace
workspace_root: /path/to/project
paths:
  data: ./data
  raw: ./data/raw
  processed: ./data/processed
  models: ./models
  notebooks: ./notebooks
  src: ./src
required_paths:
  - data
  - models
```

```python
import workspacer

ws = workspacer.setup_workspace(validate=True)

# Use configured paths
from src.data_loader import load_data
data = load_data(ws.paths.raw)
```

### Machine Learning Research

```yaml
# .workspace
workspace_root: .
paths:
  datasets: ./datasets
  experiments: ./experiments
  checkpoints: ./checkpoints
  custom_models: ./src/models
```

```python
import workspacer
from workspacer.utils import devices

ws = workspacer.setup_workspace()

# Setup devices
if devices.count_cuda_devices() > 0:
    devices.set_cuda_visibles(0, 1)

# Import custom modules
from models import Transformer
```

## Optional Dependencies

Install with full features:

```bash
pip install workspacer[full]
```

This includes:
- `torch` - GPU/MPS device utilities
- `pandas` - DataFrame support
- `tqdm` - Progress bars

## License

MIT License
