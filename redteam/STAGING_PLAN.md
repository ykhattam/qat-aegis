# Red-team staging twin — accepted scope (2026-12-14)

Status: **designed, not deployed**. No containers were pulled or started.

## Corrections to the source analysis

- Qat-Aegis is **not** an archived spec: it is `v1.0-PERSONAL`, an active local
  runtime with 77 tests and a simulated activation pipeline.
- There is **no deployed gatekeeper VPS and no 12 GB ARM budget in use** today;
  Personal Lab Mode is laptop-only. The staging twin does not exist yet.
- "Agent 5" is a charter, not a spawned agent. `redteam/` currently contains
  the flood simulator and tests only.
- GGA still owns the Q1 2027 slot — that part of the analysis is correct.
- Version pins need updating: **Suricata 8.0.8** (2026-10-29, security release)
  and **Zeek 9.0.2** (2026-12-02, critical use-after-free fixes). Do not use
  older 8.0.x/9.0.x builds.

## Accept — staging only

1. **Passive network ground truth:** pick **Zeek 9.0.2** first for connection,
   DNS and TLS metadata; add Suricata 8.0.8 later only if signature alerts are
   needed. Run it inside an isolated Docker network, watching only synthetic
   multi-hop traffic. This gives independent verification that canary/lateral
   rules trigger, without touching the production telemetry path.
2. **Lightweight vulnerable targets:** OWASP Juice Shop (preferred, small and
   current) or DVWA; avoid Metasploitable (old, heavy). Use them purely as
   pivot targets for synthetic multi-hop recall tests, not for manual hacking.

## Reject

- **Wazuh / ELK:** memory-heavy and duplicates Vector + WORM + Tetragon. Also
  irrelevant while there is no production ARM node.
- **Manual Kali / Metasploit workflows:** interactive and non-reproducible;
  Agent 5's job is scripted, repeatable fuzzing.
- **pfSense / VirtualBox topologies:** desktop-lab patterns; segmentation here
  is Tailscale ACLs, cloud security groups and OPA, not VM appliances.

## Safety rules before anything is started

- Docker network: internal-only, no published host ports, no host mounts.
- No Tailscale, no cloud account, no route to real services.
- Pin images by digest; verify checksums; tear down after each campaign.
- Canary values must be synthetic — never real credentials or customer data.
- Record results as signed evidence bundles; report FP/recall separately.
- The <1% FP / >95% recall targets remain **unmeasured** until a campaign runs.

## Why defer now

CASMI closes 2026-12-14, GGA owns Q1, and no deployment budget or custody
exists. Docker is available locally, but starting intentionally vulnerable
containers is an explicit decision — not something to do as a side effect.
