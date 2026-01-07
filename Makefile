# GHOST Backend - Makefile
# Version: 1.0.0
# Automation for development, testing, and deployment

.PHONY: help install install-dev install-test clean test lint format security docs run dev build deploy

# Default target
help: ## Show this help message
	@echo "GHOST Backend - Available Commands:"
	@echo "=================================="
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# Environment setup
install: ## Install all dependencies
	pip install --upgrade pip
	pip install -r requirements.txt

install-dev: ## Install all dependencies (same as install)
	pip install --upgrade pip
	pip install -r requirements.txt
	pre-commit install

install-test: ## Install all dependencies (same as install)
	pip install --upgrade pip
	pip install -r requirements.txt

# Environment management
venv: ## Create virtual environment
	python -m venv venv
	@echo "Virtual environment created. Activate with:"
	@echo "Windows: venv\\Scripts\\activate"
	@echo "Unix/Mac: source venv/bin/activate"

clean: ## Clean up cache and temporary files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/
	rm -rf dist/
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/

# Code quality
format: ## Format code with black and isort
	black app/ tests/ main.py
	isort app/ tests/ main.py

lint: ## Run linting checks
	flake8 app/ tests/ main.py
	mypy app/ main.py
	bandit -r app/ -f json -o bandit-report.json

security: ## Run security checks
	bandit -r app/
	safety check -r requirements.txt
	safety check -r requirements-dev.txt

# Testing
test: ## Run all tests
	pytest

test-unit: ## Run unit tests only
	pytest -m "unit"

test-integration: ## Run integration tests only
	pytest -m "integration"

test-coverage: ## Run tests with coverage report
	pytest --cov=app --cov-report=html --cov-report=term-missing

test-fast: ## Run tests without slow tests
	pytest -m "not slow"

# Database
db-init: ## Initialize database
	aerich init -t app.core.database.TORTOISE_ORM

db-migrate: ## Create new migration
	aerich migrate

db-upgrade: ## Apply migrations
	aerich upgrade

db-downgrade: ## Rollback last migration
	aerich downgrade

db-reset: ## Reset database (WARNING: destroys data)
	rm -rf migrations/
	aerich init -t app.core.database.TORTOISE_ORM
	aerich init-db

# Development server
run: ## Run production server
	python main.py

dev: ## Run development server with reload
	uvicorn main:app --reload --host 0.0.0.0 --port 8000

dev-debug: ## Run development server with debug logging
	uvicorn main:app --reload --host 0.0.0.0 --port 8000 --log-level debug

# Documentation
docs: ## Generate documentation
	mkdocs build

docs-serve: ## Serve documentation locally
	mkdocs serve

docs-deploy: ## Deploy documentation
	mkdocs gh-deploy

# Build and deployment
build: ## Build application for production
	python -m build

docker-build: ## Build Docker image
	docker build -t ghost-backend:latest .

docker-run: ## Run Docker container
	docker run -p 8000:8000 ghost-backend:latest

docker-compose-up: ## Start services with docker-compose
	docker-compose up -d

docker-compose-down: ## Stop services with docker-compose
	docker-compose down

# Dependency management
deps-update: ## Update dependencies
	pip-compile requirements.in
	pip-compile requirements-dev.in
	pip-compile requirements-test.in

deps-sync: ## Sync dependencies with lock files
	pip-sync requirements.txt

deps-tree: ## Show dependency tree
	pipdeptree

deps-check: ## Check for outdated dependencies
	pip list --outdated

# Quality assurance
qa: format lint security test ## Run all quality assurance checks

ci: ## Run CI pipeline locally
	make clean
	make install-test
	make format
	make lint
	make security
	make test-coverage

# Pre-commit
pre-commit-install: ## Install pre-commit hooks
	pre-commit install

pre-commit-run: ## Run pre-commit on all files
	pre-commit run --all-files

pre-commit-update: ## Update pre-commit hooks
	pre-commit autoupdate

# Utilities
check-setup: ## Check if environment is properly set up
	python scripts/check_setup.py

test-deps: ## Test dependencies for conflicts and compatibility
	python scripts/test_dependencies.py

requirements-freeze: ## Freeze current environment to requirements
	pip freeze > requirements-frozen.txt

fix-deps: ## Fix common dependency issues
	pip install --upgrade pip
	pip install -r requirements.txt --force-reinstall
	python scripts/test_dependencies.py

emergency-recovery: ## Run emergency recovery process
	python scripts/emergency_recovery.py

backup-state: ## Backup current state
	python scripts/emergency_recovery.py --backup-only

# Performance
profile: ## Profile the application
	python -m cProfile -o profile.stats main.py

benchmark: ## Run performance benchmarks
	pytest tests/benchmarks/ -v

# Monitoring
health-check: ## Check application health
	curl -f http://localhost:8000/health || exit 1

logs: ## Show application logs
	tail -f logs/app.log

# Backup and restore
backup-db: ## Backup database
	pg_dump $(DATABASE_URL) > backup_$(shell date +%Y%m%d_%H%M%S).sql

# Environment variables
env-example: ## Create .env.example from .env
	cp .env .env.example
	sed -i 's/=.*/=/' .env.example