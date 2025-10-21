# Development Guide

## Project Structure

```
Workspacer/
├── workspacer/              # Main package
│   ├── __init__.py         # Public API
│   ├── cli.py              # Command-line interface
│   ├── core/               # Core functionality
│   │   ├── config.py       # Configuration management
│   │   ├── paths.py        # Path management
│   │   └── validation.py   # Path validation
│   └── utils/              # Optional utilities
│       ├── devices.py      # GPU/MPS device utilities
│       ├── settings.py     # IPython/environment helpers
│       ├── archive.py      # Archive creation
│       └── structure.py    # Directory visualization
├── tests/                   # Test suite
│   ├── test_config.py
│   ├── test_paths.py
│   ├── test_validation.py
│   └── test_integration.py
├── scripts/                 # Development scripts
│   ├── run_tests.py        # Test runner
│   ├── build_docs.sh       # Build documentation
│   ├── serve_docs.sh       # Preview docs locally
│   ├── build_package.sh    # Build distribution
│   └── clean.sh            # Remove build artifacts
├── docs/                    # Documentation
│   ├── index.md
│   ├── installation.md
│   ├── configuration.md
│   ├── examples.md
│   └── api/                # API reference
└── pyproject.toml          # Package configuration
```

## Development Workflow

### Setup Development Environment

```bash
# Clone repository
git clone https://github.com/colinconwell/Workspacer.git
cd Workspacer

# Install in editable mode with all dependencies
pip install -e ".[dev,full]"
```

### Running Tests

```bash
# Run all tests
python scripts/run_tests.py

# Run specific test module
python -m tests.test_config
python -m tests.test_paths
python -m tests.test_validation
python -m tests.test_integration

# Run with verbose output
python scripts/run_tests.py --verbose
```

### Building Documentation

```bash
# Preview documentation locally
./scripts/serve_docs.sh
# Opens at http://127.0.0.1:8000

# Build documentation
./scripts/build_docs.sh
# Output: site/
```

### Building Package

```bash
# Build distribution
./scripts/build_package.sh
# Creates: dist/workspacer-*.whl and dist/workspacer-*.tar.gz

# Test installation locally
pip install dist/workspacer-*.whl

# Check package
twine check dist/*
```

### Cleanup

```bash
# Remove all build artifacts
./scripts/clean.sh
```

## Testing Guidelines

### Writing Tests

1. **Test Organization**: Place tests in `tests/` directory
2. **Naming Convention**: Test files start with `test_`, test functions start with `test_`
3. **Temporary Files**: Use `tempfile.TemporaryDirectory()` for temporary files
4. **Independence**: Tests should be independent and not rely on external state

### Test Structure

```python
def test_feature_name():
    """Test description."""
    # Setup
    with tempfile.TemporaryDirectory() as tmpdir:
        # Test code
        result = function_to_test()
        
        # Assertions
        assert result == expected_value
```

## Documentation Guidelines

### Docstring Format

Use Google-style docstrings:

```python
def function_name(arg1: str, arg2: int) -> bool:
    """Brief description.
    
    Longer description if needed.
    
    Args:
        arg1: Description of arg1
        arg2: Description of arg2
        
    Returns:
        Description of return value
        
    Raises:
        ErrorType: When this error occurs
        
    Example:
        >>> result = function_name('test', 42)
        >>> print(result)
        True
    """
```

### Documentation Updates

1. Update docstrings in source code
2. Run `./scripts/build_docs.sh` to build
3. Check output in `site/` directory
4. API docs auto-generated from docstrings

## Code Style

- Follow PEP 8
- Use type hints where appropriate
- Maximum line length: 100 characters
- Use meaningful variable names

## Release Process

1. **Update Version**: Edit version in `pyproject.toml`

2. **Run Tests**: Ensure all tests pass
   ```bash
   python scripts/run_tests.py
   ```

3. **Build Package**: Create distribution
   ```bash
   ./scripts/build_package.sh
   ```

4. **Check Package**: Verify package
   ```bash
   twine check dist/*
   ```

5. **Create Git Tag**:
   ```bash
   git tag -a v0.1.0 -m "Release version 0.1.0"
   git push origin v0.1.0
   ```

6. **Publish to PyPI**:
   ```bash
   twine upload dist/*
   ```
   
   Or create a GitHub release to trigger automatic publication.

## Continuous Integration

GitHub Actions workflows (`.github/workflows/`):

- **tests.yml**: Run tests on push/PR
- **docs.yml**: Build and deploy documentation
- **publish.yml**: Publish to PyPI on release

## Common Tasks

### Add New Feature

1. Create feature branch
2. Write code with docstrings
3. Add tests in `tests/`
4. Update documentation in `docs/`
5. Run tests and build docs
6. Submit pull request

### Fix Bug

1. Add test that reproduces bug
2. Fix the bug
3. Verify test passes
4. Submit pull request

### Update Dependencies

1. Update `pyproject.toml`
2. Test with updated dependencies
3. Update documentation if needed

