
# selfheal

Self healing Kubernetes infrastructure using agentic AI.

A small app runs on a local Kubernetes cluster. Prometheus watches it. When something breaks, AI agents work out what went wrong and fix it, but only within limits. the remediation is subjected to a guardrail that determines risk and directs either automated responses or human intervention.

## Status

Just started. Nothing runs yet. The checklist below is the real roadmap.

## How it works

The loop is Observe, Diagnose, Decide, Heal.

```mermaid

flowchart LR

    A[Sample app on local k3d cluster] -->|metrics and logs| B[Prometheus and Grafana]

    B -->|alerts| C[Diagnostic agent]

    C -->|diagnosis| D{Guardrail}

    D -->|low risk| E[Remediation agent]

    D -->|high risk| F[Human approval]

    F --> E

    E -->|kubectl action| A

    D --> G[(Audit log)]

    E --> G

```

## Roadmap

- [ ] v0.1: one command (`make up`) starts a local cluster, a sample app, Prometheus and Grafana

- [ ] v0.2: failure injector (crash loop, memory leak) and Prometheus alerts

- [ ] v0.3: diagnostic agent turns alerts, logs and events into a plain English diagnosis

- [ ] v0.4: guardrail with risk tiers, remediation agent, audit log, first full loop

- [ ] v0.5: more failure types, Chaos Mesh, reliability results (recovery time and success rate)

- [ ] Later: GitOps, secrets management, optional Azure deployment

## Why I am building this

Just to get an idea of hands on locally run kind of a lab project 

## License

MIT

