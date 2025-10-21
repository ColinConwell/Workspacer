# Workspacer

Quick setup of workspaces for custom data science projects.

## Overview

Workspacer simplifies managing project paths and configurations for data science workflows. Define your workspace paths once in a configuration file, then easily import custom code from anywhere in your project.

## Quick Start

### Installation

```bash
pip install workspacer
```

### Basic Usage

1. Create a `.workspace` configuration file in your project root:

```yaml
workspace_root: /path/to/your/workspace
paths:
  data: ./data
  models: ./models
  custom_code: ./src
```

2. Use in your Python scripts or notebooks:

```python
import workspacer

# Setup workspace
ws = workspacer.setup_workspace()

# Access configured paths
print(ws.paths.data)  # /path/to/your/workspace/data

# Paths are automatically added to sys.path
from custom_code import my_module  # Works!
```

### CLI Usage

Initialize a new workspace:

```bash
cd my_project
workspacer init
```

View configuration:

```bash
workspacer config
```

Validate paths:

```bash
workspacer validate
```

## Key Features

- **Simple Configuration**: Define paths once in `.workspace` files (YAML, JSON, or ENV format)
- **Dynamic Path Access**: Access configured paths as attributes (`workspace.paths.data`)
- **Automatic sys.path Management**: Configured paths automatically added to Python's import path
- **Path Validation**: Ensure required paths exist before running code
- **Local Overrides**: Use `.workspace.local` for machine-specific configurations
- **Optional Utilities**: GPU/MPS device management, IPython helpers, archive creation

## Next Steps

- [Installation Guide](installation.md) - Detailed installation options
- [Configuration](configuration.md) - Config file formats and options
- [Examples](examples.md) - Common usage patterns
- [API Reference](api/core/config.md) - Complete API documentation

