# Guardrails


| action | risk tier | decision | reason |
|---|---|---|---|
|restart_pod | low | automatic | replaces one pod, but with one replica there is a short outage|
|rollout_restart| medium | needs approval| restarts every pod in deployment,implemented in v0.2|
|scale_deployment | medium | needs approval | not implemented in v0.2|
|delete_namespace | high | always denied | huge stake  | 
|no_action | none | automatic | changes nothing |

If the model's confidence is low, any action except a denied one needs approval.
An action that is missing from the table is denied.

## Limits

The guard only compares the name, kubeconfig rights remain, RBAC is a later issue