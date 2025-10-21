# Installation

## Basic Installation

Install workspacer via pip:

```bash
pip install workspacer
```

This installs the core package with configuration and path management functionality.

## Optional Dependencies

### Full Installation

To install with all optional dependencies (PyTorch, pandas, tqdm):

```bash
pip install workspacer[full]
```

This includes:
- `torch` - For GPU/MPS device utilities
- `pandas` - For DataFrame support in device reports
- `tqdm` - For progress bars in archive creation

### Development Installation

For development and documentation:

```bash
pip install workspacer[dev]
```

This includes:
- `mkdocs` - Documentation builder
- `mkdocs-material` - Material theme for docs
- `mkdocstrings` - API documentation generation
- `build` - Package building tools

## Install from Source

Clone the repository and install in editable mode:

```bash
git clone https://github.com/colinconwell/Workspacer.git
cd Workspacer
pip install -e .
```

For development:

```bash
pip install -e ".[dev,full]"
```

## Verify Installation

Check that workspacer is installed correctly:

```bash
workspacer --version
```

Or in Python:

```python
import workspacer
print(workspacer.__version__)
```

## Requirements

- Python 3.8 or higher
- `pyyaml` >= 5.4
- `python-dotenv` >= 0.19

Optional:
- `torch` >= 1.9 (for device utilities)
- `pandas` >= 1.3 (for DataFrame support)
- `tqdm` >= 4.62 (for progress bars)

