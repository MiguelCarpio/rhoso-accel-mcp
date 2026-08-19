.PHONY: help install local http test

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*##' $(MAKEFILE_LIST) | \
		awk 'BEGIN{FS=":.*##"}{printf "  %-12s %s\n", $$1, $$2}'

install: ## Create venv and install deps (uv)
	uv venv
	uv pip install -e ".[dev]"

local: ## Run the MCP server over stdio (local agent, e.g. Claude CLI)
	TRANSPORT=stdio uv run rhoso-accel-mcp

http: ## Run the MCP server over HTTP (remote/CI agent)
	TRANSPORT=http uv run rhoso-accel-mcp

test: ## Run tests
	uv run pytest -q
