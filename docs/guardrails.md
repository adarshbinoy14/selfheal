# Guardrails


| action | risk tier | decision | reason |
|---|---|---|---|
|restart_pod | low | automatic | replaces one pod, but with one replica there is a short outage|
|rollout_restart| medium | needs approval| not implemented in v0.2|
|scale_deployment | medium | needs approval | not implemented in v0.2|
|delete_namespace | high | always denied | huge stake  | 
|no action | none | automatic | no reason

## Limits

The guard only compares the name, kubeconfig rights remain, RBAC is a latter issue