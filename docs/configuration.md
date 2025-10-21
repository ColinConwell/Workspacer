# Configuration

Workspacer supports multiple configuration formats and a flexible precedence system.

## Configuration Files

### Default: YAML Format

Create a `.workspace` file in your project root:

```yaml
workspace_root: /path/to/workspace

paths:
  data: ./data
  models: ./models
  notebooks: ./notebooks
  custom_code: ./src

required_paths:
  - data
  - models
```

### JSON Format

Create a `.workspace.json` file:

```json
{
  "workspace_root": "/path/to/workspace",
  "paths": {
    "data": "./data",
    "models": "./models"
  }
}
```

### ENV Format

Create a `.workspace.env` file:

```bash
WORKSPACE_ROOT=/path/to/workspace
PATH_DATA=./data
PATH_MODELS=./models
PATH_CUSTOM_CODE=./src
```

## Local Configuration

Use `.workspace.local` for machine-specific settings that override project configuration:

```yaml
# .workspace.local (not committed to git)
workspace_root: /Users/myname/projects/myproject

paths:
  data: /Volumes/ExternalDrive/data  # Override data path
```

Local configs are typically not committed to version control. Add to `.gitignore`:

```
.workspace.local
*.local
```

## Configuration Precedence

Settings are loaded in this order (later overrides earlier):

1. Project config (`.workspace`)
2. Local config (`.workspace.local`)
3. Environment variables (`WORKSPACE_ROOT`)

## Configuration Options

### workspace_root

The root directory for the workspace. All relative paths are resolved relative to this directory.

```yaml
workspace_root: /path/to/workspace
```

### paths

Dictionary of named paths for your project:

```yaml
paths:
  data: ./data
  raw_data: ./data/raw
  processed_data: ./data/processed
  models: ./models
  logs: ./logs
  src: ./src
  utils: ./src/utils
```

Access in code:

```python
import workspacer
ws = workspacer.setup_workspace()

print(ws.paths.data)          # /path/to/workspace/data
print(ws.paths.processed_data) # /path/to/workspace/data/processed
```

### required_paths

List of paths that must exist. Validation fails if these don't exist:

```yaml
required_paths:
  - data
  - models
```

Validate:

```python
import workspacer

ws = workspacer.setup_workspace(validate=True)  # Raises error if missing
ws = workspacer.setup_workspace(validate=True, create_missing=True)  # Creates dirs
```

Or via CLI:

```bash
workspacer validate
workspacer validate --create  # Create missing directories
```

## Creating Configuration

### Via CLI

Initialize a new workspace:

```bash
cd my_project
workspacer init
```

With custom paths:

```bash
workspacer init --paths data=./data models=./models src=./src
```

With JSON format:

```bash
workspacer init --format json
```

### Via Python

```python
import workspacer

workspacer.init_workspace(
    directory='.',
    paths={
        'data': './data',
        'models': './models',
        'notebooks': './notebooks'
    }
)
```

## Viewing Configuration

```bash
workspacer config
```

Or in Python:

```python
import workspacer

config = workspacer.get_config()
print(config)
```

## Best Practices

1. **Commit project config**: Add `.workspace` to version control
2. **Ignore local config**: Add `.workspace.local` to `.gitignore`
3. **Use relative paths**: Paths relative to `workspace_root` are portable
4. **Define required paths**: Specify critical paths in `required_paths`
5. **Document custom paths**: Add comments explaining non-obvious paths

## Example Configurations

### Data Science Project

```yaml
workspace_root: /path/to/project

paths:
  data: ./data
  raw: ./data/raw
  processed: ./data/processed
  models: ./models
  notebooks: ./notebooks
  src: ./src
  figures: ./figures
  reports: ./reports

required_paths:
  - data
  - models
```

### Machine Learning Research

```yaml
workspace_root: /path/to/research

paths:
  datasets: ./datasets
  experiments: ./experiments
  checkpoints: ./checkpoints
  logs: ./logs
  analysis: ./analysis
  custom_models: ./src/models
  custom_data: ./src/data

required_paths:
  - datasets
  - experiments
```

### Multi-Environment Setup

Project config (`.workspace`):

```yaml
workspace_root: .  # Relative to config file

paths:
  data: ./data
  models: ./models
  src: ./src
```

Local dev config (`.workspace.local`):

```yaml
# Local machine with SSD
paths:
  data: /Volumes/FastSSD/project_data
```

Server config (`.workspace.local` on server):

```yaml
# Remote server with mounted storage
workspace_root: /home/user/projects/myproject
paths:
  data: /mnt/shared_storage/data
```

