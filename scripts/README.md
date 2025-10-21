# Workspacer Scripts

Utility scripts for development, testing, and documentation.

## Testing

**Run all tests:**
```bash
python scripts/run_tests.py
```

Or run individual test modules:
```bash
python -m tests.test_config
python -m tests.test_paths
python -m tests.test_validation
python -m tests.test_integration
```

## Documentation

**Build documentation:**
```bash
./scripts/build_docs.sh
```

**Preview documentation locally:**
```bash
./scripts/serve_docs.sh
```

Then open http://127.0.0.1:8000 in your browser.

## Package Building

**Build distribution package:**
```bash
./scripts/build_package.sh
```

This creates wheel and source distributions in `dist/`.

## Cleanup

**Remove build artifacts and cache:**
```bash
./scripts/clean.sh
```

This removes:
- Python cache files (`__pycache__`, `*.pyc`)
- Build artifacts (`build/`, `dist/`, `*.egg-info`)
- Documentation build (`site/`)
- Test cache

## Windows Users

For `.sh` scripts on Windows, use Git Bash or WSL. Alternatively, run the commands manually:

**Build docs:**
```bash
mkdocs build --clean
```

**Serve docs:**
```bash
mkdocs serve
```

**Build package:**
```bash
pip install build
python -m build
```

**Run tests:**
```bash
python scripts/run_tests.py
```

