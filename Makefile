IMAGE:= selfheal-app
APP:= selfheal-app 
CLUSTER := selfheal
K3D_CONFIG := k3d/cluster.yaml
.PHONY: help run up down clean build  stop

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "} {printf "%-8s %s\n", $$1, $$2}'

up: ## Create the cluster if missing and show its nodes 
	@k3d cluster list $(CLUSTER) >/dev/null 2>&1 || k3d cluster create --config $(K3D_CONFIG) --timeout 5m
	@kubectl --context k3d-$(CLUSTER) get nodes

down: ## Delete the cluster
	@k3d cluster delete $(CLUSTER)

clean: ## Delete python cache folders so the repo stays tidy
	@find . -name __pycache__ -type d -prune -exec rm -rf {} +
	@rm -rf .pytest_cache .ruff_cache

build:## Builds the sample-app image
	@docker build -t $(IMAGE) sample-app

run: ## run the app on port 8000
	@docker run -d --rm --name $(APP) -p 8000:8000 $(IMAGE)

stop: ## Stop the container
	@docker stop $(APP) || true