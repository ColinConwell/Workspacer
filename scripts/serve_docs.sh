#!/bin/bash
# Serve documentation locally for workspacer

set -e

echo "Starting documentation server..."

# Check if mkdocs is installed
if ! command -v mkdocs &> /dev/null; then
    echo "Error: mkdocs not found. Install with: pip install '.[dev]'"
    exit 1
fi

# Serve the docs
echo "Documentation will be available at: http://127.0.0.1:8000"
echo "Press Ctrl+C to stop the server"
mkdocs serve

