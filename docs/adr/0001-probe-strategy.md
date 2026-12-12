# 0001: Probe Strategy

Status: Accepted

## Context
the selfheal project relies on an AI agent determining automatic or set pattern resolution or user intervention when a pod fails or when the /health shows broken

## Decision
I am deciding on going with readiness probe cause, even if the app fails the pod keeps running but is removed from service list and traffic will not be sent to the pod unlike the other two options where one is really limited and only checks booting, and another that akss only about failure of the pod and goes into restart protocol and subsequntly reseting the health which means the agent will not able to even see it, let alone recognize, diagonize and resolve 

## Consequences
Now the broken pod will have a running but 0/1 ready, the service endpoints are closed and prometheus can see no traffic is being sent so we can actually observe the whole operation

## Tradeoff 
it is that the  availability solely dependent on the AI agent being alive all the time. with only 1 replica the active end points will be zero and will only change if the agent is active and identifies this and resolves.