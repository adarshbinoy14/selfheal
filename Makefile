.PHONY: help up down clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "} {printf "%-8s %s\n", $$1, $$2}'

up: ## Create the cluster and deploy everything
	@echo "not implemented yet, see issue 8"

down: ## Tear everything down
	@echo "not implemented yet, see issue 8"

clean: ## Delete python cache folders so the repo stays tidy
	@find . -name __pycache__ -type d -prune -exec rm -rf {} +
	@rm -rf .pytest_cache .ruff_cache
