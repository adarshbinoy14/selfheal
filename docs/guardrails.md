#Guardrails


| action | risk tier | decision | reason |
|restart_pod | low | automatic | idempotent|
|rollout_restart| medium | needs approval| risky and consequential|
|scale_deployement | medium | needs approval | currently not available|
|delete_namespace | high | needs approval| hugh stake  | 

##Limits

The guard only compares the name, kubeconfig rights remain, RBAC is a latter issue