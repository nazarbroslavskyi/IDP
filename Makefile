.DEFAULT_GOAL := help
SHELL := bash

.PHONY: help install dev test lint format typecheck hooks audit

APP_PATH := src/helpdesk/main.py

help: ## List available commands
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-10s %s\n", $$1, $$2}'

install: ## Install dependencies and git hooks (run once after clone)
	uv sync
	uv run pre-commit install

dev: ## Run the dev server with auto-reload
	uv run fastapi dev $(APP_PATH)

test: ## Run the test suite
	uv run pytest

lint: ## Check code style and errors (no changes)
	uv run ruff check .
	uv run ruff format --check .

format: ## Auto-fix and format code
	uv run ruff check . --fix
	uv run ruff format .

typecheck: ## Run static type checking
	uv run pyright

hooks: ## Run all pre-commit hooks on all files
	uv run pre-commit run --all-files

audit: ## Check dependencies for known vulnerabilities
	uv audit --preview-features audit-command
