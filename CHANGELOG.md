# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.1] - 2026-12-19

First milestone: a local cluster with monitoring and a sample app that can be broken on purpose.

### Added

- Sample app (FastAPI) with `/health`, `/work`, `POST /break` and `POST /reset`, plus tests and ruff linting
- Dockerfile for the sample app
- Local k3d cluster config
- Kubernetes manifests for the app, with a readiness probe on `/health` and ADR 0001 explaining the probe choice
- CI workflow that runs lint and tests
- Prometheus and Grafana installed with Helm (kube-prometheus-stack 96.2.1)
- Auto-loaded "selfheal overview" Grafana dashboard
- One command setup: `make up`
- README with quick start, screenshots and measured numbers

### Fixed

- `make deploy` now restarts the rollout so a rebuilt image is picked up

[Unreleased]: https://github.com/adarshbinoy14/selfheal/compare/v0.1...HEAD
[0.1]: https://github.com/adarshbinoy14/selfheal/releases/tag/v0.1
