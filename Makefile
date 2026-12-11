
.DEFAULT_GOAL := help

.PHONY: help install test lint check

help: ## Show available commands
	@echo "FleetSense Phase 2 - Available commands"
	@echo "  make help     - Show available commands"
	@echo "  make install  - Install locked dependencies"
	@echo "  make test     - Run pytest"
	@echo "  make lint     - Run Ruff"
	@echo "  make check    - Run tests and lint"

install: ## Install dependencies from lock file
	uv sync --locked

test: ## Run automated tests
	uv run pytest

lint: ## Check code quality
	uv run ruff check .

check: lint test ## Run all checks
