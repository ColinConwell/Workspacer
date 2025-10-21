#!/bin/bash
# Build workspacer package for distribution

set -e

echo "Building workspacer package..."

# Clean previous builds
rm -rf build/ dist/ *.egg-info

# Check if build is installed
if ! python -c "import build" 2>/dev/null; then
    echo "Installing build tool..."
    pip install build
fi

# Build the package
python -m build

echo "✓ Package built successfully!"
echo "  Distribution files in: dist/"
echo ""
echo "To test the package locally:"
echo "  pip install dist/workspacer-*.whl"
echo ""
echo "To upload to PyPI:"
echo "  pip install twine"
echo "  twine check dist/*"
echo "  twine upload dist/*"

