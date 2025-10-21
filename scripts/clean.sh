#!/bin/bash
# Clean build artifacts and cache files

echo "Cleaning workspacer project..."

# Python cache
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete
find . -type f -name "*.pyo" -delete

# Build artifacts
rm -rf build/
rm -rf dist/
rm -rf *.egg-info
rm -rf .eggs/

# Documentation build
rm -rf site/

# Test cache
rm -rf .pytest_cache/
rm -rf .coverage
rm -rf htmlcov/

# IDE files
rm -rf .idea/
rm -rf .vscode/

echo "✓ Cleanup complete!"

