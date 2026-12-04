# redteam — Agent 5 (not started)

Isolated Docker twin and adversarial campaigns: multi-hop canary chains, fake
IAM honey-keys, prompt-injection payloads, malformed requests and
denial-of-wallet floods. At least 25% of cases target the gate **contract**
(token forgery, expiry, wildcard target), but the gate implementation itself
lives in Bermuth `gate/` — this directory only exercises the client boundary.

Never touches production control planes. Calibration target: <1% operational FP
and >95% synthetic multi-hop recall.
