#!/bin/bash

# Upload script for Django AIDA Notifications to PyPI
# Usage: ./upload_to_pypi.sh [test|prod]

set -e

MODE=${1:-test}

echo "Django AIDA Notifications - PyPI Upload Script"
echo "=============================================="
echo ""

# Check if .pypirc exists
if [ ! -f ~/.pypirc ]; then
    echo "❌ Error: ~/.pypirc not found!"
    echo "Please copy .pypirc.template to ~/.pypirc and add your API tokens"
    exit 1
fi

# Clean previous builds
echo "🧹 Cleaning previous builds..."
rm -rf dist/ build/ *.egg-info/

# Build the package
echo "📦 Building package..."
python -m build

# Check the package
echo "✅ Validating package..."
twine check dist/*

if [ "$MODE" == "test" ]; then
    echo ""
    echo "📤 Uploading to TestPyPI..."
    echo "Repository: https://test.pypi.org/legacy/"
    twine upload --repository testpypi dist/*
    echo ""
    echo "✅ Package uploaded to TestPyPI!"
    echo ""
    echo "To install from TestPyPI:"
    echo "pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ django-aida-notifications"
    
elif [ "$MODE" == "prod" ]; then
    echo ""
    echo "⚠️  WARNING: You are about to upload to PRODUCTION PyPI!"
    echo "This action cannot be undone for this version."
    read -p "Are you sure? (yes/no): " confirm
    
    if [ "$confirm" == "yes" ]; then
        echo ""
        echo "📤 Uploading to PyPI..."
        echo "Repository: https://upload.pypi.org/legacy/"
        twine upload dist/*
        echo ""
        echo "✅ Package uploaded to PyPI!"
        echo ""
        echo "To install from PyPI:"
        echo "pip install django-aida-notifications"
    else
        echo "Upload cancelled."
        exit 0
    fi
else
    echo "❌ Invalid mode: $MODE"
    echo "Usage: $0 [test|prod]"
    exit 1
fi

echo ""
echo "🎉 Done!"