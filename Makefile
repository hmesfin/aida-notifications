.PHONY: help install dev-install test lint format clean build upload docs

help:
	@echo "Available commands:"
	@echo "  install      Install the package"
	@echo "  dev-install  Install the package with dev dependencies"
	@echo "  test         Run tests with coverage"
	@echo "  lint         Run Ruff linter"
	@echo "  format       Format code with Ruff"
	@echo "  clean        Clean build artifacts"
	@echo "  build        Build distribution packages"
	@echo "  upload       Upload to PyPI (requires credentials)"
	@echo "  docs         Generate documentation"

install:
	pip install -e .

dev-install:
	pip install -e .[dev,redis,celery]
	pre-commit install

test:
	pytest tests/ --cov=aida_notifications --cov-report=html --cov-report=term

lint:
	ruff check .
	mypy aida_notifications --ignore-missing-imports

format:
	ruff check . --fix
	ruff format .

clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf .ruff_cache/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

build: clean
	python -m build

upload: build
	twine upload dist/*

docs:
	@echo "Documentation generation not configured yet"