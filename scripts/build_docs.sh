#!/bin/bash
# Build documentation for workspacer

set -e

echo "Building workspacer documentation..."

# Check if mkdocs is installed
if ! command -v mkdocs &> /dev/null; then
    echo "Error: mkdocs not found. Install with: pip install '.[dev]'"
    exit 1
fi

# Build the docs
mkdocs build --clean

echo "✓ Documentation built successfully!"
echo "  Output directory: site/"
echo "  Open: site/index.html"

