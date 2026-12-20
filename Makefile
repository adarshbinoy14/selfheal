IMAGE:= selfheal-app
APP:= selfheal-app
CLUSTER := selfheal
NAMESPACE := selfheal
K3D_CONFIG := k3d/cluster.yaml
CHART_VERSION := 96.2.1
CHART := prometheus-community/kube-prometheus-stack
.PHONY: help run up down clean build  stop deploy undeploy status monitoring monitoring-down dashboards cluster

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "} {printf "%-16s %s\n", $$1, $$2}'

up: cluster deploy monitoring ## One command: cluster, app, monitoring, dashboard

cluster: ## Create, start or reuse the cluster, then show nodes
	@if ! k3d cluster list $(CLUSTER) >/dev/null 2>&1; then k3d cluster create --config $(K3D_CONFIG) --timeout 5m; \
	elif [ -z "$$(docker ps -q --filter name=k3d-$(CLUSTER)-server-0)" ]; then \
	k3d cluster start $(CLUSTER); \
	fi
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

deploy: build ## Build, load the image, apply the manifests, wait
	@k3d image import $(IMAGE):latest -c $(CLUSTER)
	@kubectl apply -f k8s/namespace.yaml 
	@kubectl apply -f k8s/
	@kubectl rollout restart deployment/$(APP) -n $(NAMESPACE)
	@kubectl rollout status deployment/$(APP) -n $(NAMESPACE)

undeploy: ## Remove the app from the cluster
	@kubectl delete -f k8s/ --ignore-not-found

status: ## Show pods and services
	@kubectl get pods,svc -n $(NAMESPACE)

monitoring: ## Install or upgrade Prometheus and Grafana
	@helm repo add --force-update prometheus-community https://prometheus-community.github.io/helm-charts
	@kubectl apply -f k8s/namespace.yaml
	@helm upgrade --install monitoring $(CHART) \
		--version $(CHART_VERSION) \
		-n monitoring --create-namespace \
		-f monitoring/values.yaml \
		--wait --timeout 10m
	@kubectl apply -f monitoring/servicemonitor.yaml
	@$(MAKE) dashboards

monitoring-down: ## Remove Prometheus and Grafana
	@helm delete monitoring -n monitoring

dashboards: ## Load the Grafana dashboard from monitoring/dashboards
	@kubectl create configmap selfheal-dashboard -n monitoring \
		--from-file=monitoring/dashboards/selfheal-overview.json \
		--dry-run=client -o yaml \
	| kubectl label --local -f - grafana_dashboard=1 -o yaml \
	| kubectl apply -f -