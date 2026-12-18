
.DEFAULT_GOAL := help

.PHONY: help install test lint check features

help: ## Show available commands
	@echo "FleetSense Phase 2 - Available commands"
	@echo "  make help      - Show available commands"
	@echo "  make install   - Install locked dependencies"
	@echo "  make test      - Run pytest"
	@echo "  make lint      - Run Ruff"
	@echo "  make check     - Run tests and lint"
	@echo "  make features  - Build the feature table"

UV := /c/Users/Akhilesh/AppData/Local/Programs/Python/Python311/Scripts/uv.exe

install: ## Install dependencies from lock file
	"$(UV)" sync --locked

test: ## Run automated tests
	"$(UV)" run pytest

lint: ## Check code quality
	"$(UV)" run ruff check .

check: lint test ## Run all checks

features: ## Build hourly demand features
		"$(UV)" run python scripts/build_features.py
