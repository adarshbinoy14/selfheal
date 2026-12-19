# selfheal

[![CI](https://github.com/adarshbinoy14/selfheal/actions/workflows/ci.yml/badge.svg)](https://github.com/adarshbinoy14/selfheal/actions/workflows/ci.yml)

Self-healing cloud infrastructure with agentic AI, built in public.

## The problem and the idea

When something breaks in a Kubernetes cluster, a person usually has to notice it, work out what went wrong and fix it. selfheal is a project to automate that loop: AI agents will diagnose a failure and fix it, auto-running low risk fixes and asking a human before high risk ones, with an audit log of every action. **Today (v0.1) only the watching part exists:** a sample app on a local cluster, monitored with Prometheus and Grafana, with a switch to break the app on purpose. The agents are not built yet.

## The loop

Observe, Diagnose, Decide, Heal.

| Step | What it means | Status |
| --- | --- | --- |
| Observe | Watch the app with Prometheus and Grafana | Done in v0.1 |
| Diagnose | An agent finds the cause of a failure | Planned |
| Decide | Guardrails pick auto-fix or ask a human, and log it | Planned |
| Heal | The fix is applied | Planned |

```mermaid
flowchart LR
  subgraph today["Exists today (v0.1)"]
    app["Sample app pod (FastAPI) on k3d"] --> prom["Prometheus: pod ready, restarts, CPU, memory"]
    prom --> graf["Grafana dashboard"]
  end
  subgraph planned["Planned, not built yet"]
    diag["Diagnose agent"] --> dec["Decide: guardrails"]
    dec --> heal["Heal: apply the fix"]
    dec -.-> human["Human approval for high risk"]
    heal --> audit["Audit log"]
  end
  prom -.-> diag
  heal -.-> app
  classDef planned stroke-dasharray: 5 5
  class diag,dec,heal,human,audit planned
```

Solid boxes exist today. Dashed boxes are planned. The sample app does not expose its own metrics yet (issue #19), so the dashboard uses Kubernetes pod metrics.

## Quick start

Tested with: Docker Desktop, kubectl 1.37.4, k3d 5.9.0, helm 4.3.3 and make. No cloud account is needed.

1. Start Docker Desktop.
2. Clone and start everything:

   ```
   git clone https://github.com/adarshbinoy14/selfheal.git
   cd selfheal
   make up
   ```

   `make up` creates the cluster, deploys the app, installs Prometheus and Grafana, and loads the dashboard. The first run took about 9 minutes for me (see Measured numbers).

3. Open Grafana at http://grafana.localhost:8080. The login is in `monitoring/values.yaml` (a local demo password only). Open the dashboard called "selfheal overview".

4. Break the app and fix it. In one terminal, start a port-forward and leave it running:

   ```
   kubectl port-forward -n selfheal svc/selfheal-app 8081:80
   ```

   In a second terminal:

   ```
   curl -X POST localhost:8081/break
   curl -i localhost:8081/health
   kubectl get pods -n selfheal
   curl -X POST localhost:8081/reset
   ```

   After `/break`, `/health` returns 503 and the pod shows `0/1`. After `/reset`, it recovers.

5. Remove everything:

   ```
   make down
   ```

Run `make help` to see all commands.

## What you should see

Healthy: pod Ready is 1 and restarts is 0.

![Grafana dashboard with pod Ready at 1 and restarts at 0](docs/images/grafana-healthy.png)

After `/break`: pod Ready drops to 0 (red). Restarts stays 0, because the app is unhealthy but the container has not crashed.

![Grafana dashboard with pod Ready at 0 in red and restarts at 0](docs/images/grafana-broken.png)

## Status

- [x] v0.1 Local cluster and observability
- [ ] v0.2 Failure injection and diagnosis
- [ ] v0.3 to v0.5: later milestones, see the Issues tab

## Measured numbers

One measurement each, on one MacBook Air (Apple Silicon, 16 GB), so treat them as examples and not guarantees.

| What | Result | When and where |
| --- | --- | --- |
| Full `make down` then `make up`, with monitoring | 8 min 52 s, 7 monitoring pods Running | December 2026, college Wi-Fi, one run |
| First cluster create (with image pulls) | about 107 s | same machine |
| Cluster create again (images cached) | about 24 s | same machine |
| Sample app image | 273 MB (59.3 MB compressed) | 18 Dec 2026 |
| Monitoring images on the two nodes | about 939 MB in total (about 716 MB if shared images are counted once) | 18 Dec 2026, `crictl images` on both k3d nodes |

The 939 MB is what the nodes hold, as reported by `crictl`. It is not a measured download size.

## Troubleshooting

If image pulls stall or are very slow on some networks, try another network and run `make up` again.

## Why I am building this

I am an M.E. Cloud Computing student looking for cloud, SRE and DevOps roles. Many tutorials stop at deploying an app, and I wanted a project that also covers running it and fixing it when it breaks. So far I have built the base: a FastAPI app on a local Kubernetes cluster (k3d), packaged with Docker, installed with Helm and Make, checked by GitHub Actions, and watched with Prometheus and Grafana. The self-healing agents come next, and I am building it in public, one small milestone at a time.

## Decisions

- [ADR 0001: probe strategy](docs/adr/0001-probe-strategy.md)

## License

See [LICENSE](LICENSE).


