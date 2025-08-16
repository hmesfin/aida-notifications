# Publishing Django AIDA Notifications to PyPI

This guide explains how to publish the Django AIDA Notifications package to PyPI.

## Prerequisites

1. **PyPI Account**: Create accounts at:
   - Production: https://pypi.org/account/register/
   - Test: https://test.pypi.org/account/register/

2. **API Tokens**: Generate API tokens for both environments:
   - Production: https://pypi.org/manage/account/token/
   - Test: https://test.pypi.org/manage/account/token/

3. **Configure .pypirc**: 
   ```bash
   cp .pypirc.template ~/.pypirc
   # Edit ~/.pypirc and add your API tokens
   ```

## Publishing Process

### 1. Update Version

Edit the version in:
- `setup.py`
- `pyproject.toml`
- `aida_notifications/__init__.py`

### 2. Update CHANGELOG

Add release notes to `CHANGELOG.md`

### 3. Run Tests

```bash
# Run linting
make lint

# Run tests
make test
```

### 4. Build Package

```bash
# Clean and build
make build
```

### 5. Upload to TestPyPI (Recommended First)

```bash
# Upload to test repository
./upload_to_pypi.sh test

# Test installation
pip install --index-url https://test.pypi.org/simple/ \
            --extra-index-url https://pypi.org/simple/ \
            django-aida-notifications
```

### 6. Upload to Production PyPI

```bash
# Upload to production
./upload_to_pypi.sh prod

# Verify installation
pip install django-aida-notifications
```

## Post-Publishing

### Create GitHub Release

1. Tag the release:
   ```bash
   git tag -a v1.0.0 -m "Release version 1.0.0"
   git push origin v1.0.0
   ```

2. Create release on GitHub:
   - Go to https://github.com/aida-notifications/django-aida-notifications/releases
   - Click "Create a new release"
   - Select the tag
   - Add release notes from CHANGELOG

### Update Documentation

1. Update README badges
2. Update installation instructions
3. Update any version-specific documentation

## Version Management

We follow [Semantic Versioning](https://semver.org/):
- **MAJOR.MINOR.PATCH**
- **MAJOR**: Breaking changes
- **MINOR**: New features (backwards compatible)
- **PATCH**: Bug fixes (backwards compatible)

## Troubleshooting

### Common Issues

1. **Authentication Failed**
   - Check API token in ~/.pypirc
   - Ensure token has upload permissions

2. **Version Already Exists**
   - You cannot re-upload the same version
   - Increment version number and rebuild

3. **Package Name Taken**
   - Choose a different name in setup.py/pyproject.toml

4. **Invalid Package**
   - Run `twine check dist/*` to validate
   - Check for missing files in MANIFEST.in

## Manual Upload (Alternative)

If the script doesn't work:

```bash
# Build
python -m build

# Check
twine check dist/*

# Upload to Test PyPI
twine upload --repository testpypi dist/*

# Upload to Production PyPI
twine upload dist/*
```

## Package URLs

Once published, the package will be available at:

- **PyPI**: https://pypi.org/project/django-aida-notifications/
- **TestPyPI**: https://test.pypi.org/project/django-aida-notifications/
- **Documentation**: https://django-aida-notifications.readthedocs.io/
- **GitHub**: https://github.com/aida-notifications/django-aida-notifications/

## Support

For issues with publishing, check:
- PyPI Status: https://status.python.org/
- PyPI Help: https://pypi.org/help/
- Packaging Guide: https://packaging.python.org/