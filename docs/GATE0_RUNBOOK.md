# Gate 0 runbook — human custody and deployment

This is what **you** must do; the agent cannot hold hardware, open cloud accounts
or bind ACLs. Local rehearsal is already available:

```
cd research/qat-aegis && python3 scripts/rehearsal.py
```

It passed 9/9 on 2026-12-08 using dev keys. It is not a production test.

## 1. Physical root of trust

- [ ] Open a **secondary isolated cloud account** (separate identity and payment
      instrument from the primary tenancy).
- [ ] Enroll **2-of-3 hardware FIDO2 passkeys**; store them in separate physical
      locations. Record only serial labels, never PINs.
- [ ] Verify **zero cross-account IAM trust links** between production and the
      archive account. This is a hard stop.
- [ ] Keep all agent-generated code in worktrees; only you sign merges that
      touch custody, cloud or FIDO2 configuration.

## 2. Primary tenancy — quota and billing

- [ ] Enable OCI **Pay-As-You-Go** on the primary tenancy.
- [ ] Set compartment hard quota: **2 OCPU / 12 GB RAM**.
- [ ] Configure a **$1.00 billing alert** and a budget with notification.
- [ ] Confirm no public SSH (`0.0.0.0/0` closed); management over Tailscale only.
- [ ] Provision the Ampere A1 gatekeeper (`VM.Standard.A1.Flex`, 2/12), Ubuntu
      minimal, NTP on, `/policy` mounted `:ro`.
- [ ] If ARM capacity is unavailable, use the prepared x86 fallback path
      ($6–8/mo) and record the cost exception.

## 3. `Soter-PQC` archive

- [ ] Create the archive bucket in the **secondary** account.
- [ ] OCI object retention rules have a mandatory **14-day delay** before lock;
      R2 bucket locks are not full S3 Object Lock. Lock the rule, then perform
      the spec's own test: **delete and overwrite must be rejected**.
- [ ] Record the rejection as evidence:
      `python3 audit/evidence.py sign evidence-input.json evidence.json`.
- [ ] Establish TLS 1.3 with **X25519MLKEM768** (OpenSSL 3.5+), wrap per-batch
      AES-256-GCM keys, verify no MTU fragmentation (`<1400 B` payloads,
      fragmentation `<0.5%`).
- [ ] Re-verify zero IAM trust after every IAM/network change.

## 4. Identity and gate rollout

- [ ] Deploy OpenBao 2.7.3 sealable namespaces; OIDC tokens **<=15 min**, JIT
      privileged access **<=30 min**; purge static `.env` secrets.
- [ ] SPIFFE/SPIRE workload identities for telemetry batch signing.
- [ ] Bermuth gate: install production signing key from HSM/KMS, verify OPA
      bundle with `opa build --verification-key`, run `opa test -v` on the
      pinned v1.23.0 binary.
- [ ] **Coordinated rollout:** extend the JSON Schema and GBNF to the five
      extension fields, deploy the updated Qat client (`accept_extensions=True`),
      then canary-flip `EMIT_EXTENSIONS`. Never flip it before both sides deploy.
- [ ] Shared replay/rate state must replace the process-local caches before
      multi-process deployment.

## 5. Telemetry and deception

- [ ] Validate the Vector template with a real `vector validate`; current
      `vector.toml.example` is TOML-parse-checked only.
- [ ] Smoke-test Tetragon/Falco eBPF on Ampere Ubuntu.
- [ ] Run the flood gate (`python3 redteam/flood_sim.py`; currently 0% drop).
- [ ] Implement conformal canary calibration on a benign corpus and a synthetic
      attack suite; report alpha (benign FP) and beta (miss) separately. Target:
      <1% FP and >95% multi-hop recall — **not yet measured**.
- [ ] 30-day shadow dry-run before any Tier-1 automation goes live.

## 6. Exit evidence

Each item below needs a signed evidence bundle and a reviewer:

| Gate 0 criterion | Evidence |
| --- | --- |
| Zero cross-account IAM links | IAM policy export + review signature |
| WORM lock | Test-delete rejection transcript |
| Hybrid PQC write | TLS group negotiation + MTU report |
| Short-lived CI credentials | OIDC config + TTL check |
| OPA denial suite | `opa test -v` output and signed bundle |

## Zero-cost variant — pressure-tested caveats (2026-12-08)

### 1. OCI reclamation — the short burst does not work

The rule uses the **95th percentile** of CPU plus network plus memory over 7
days (memory applies only to A1). A 5-minute `stress-ng` run every 6 days is
about 0.05% of samples in the window; you need roughly **5% of samples above
20%** (≈8.4 hours per 7-day window) to move the 95th percentile. Use
`stress-ng --cpu 1 --timeout 300` only as a smoke test, not as the mitigation.

Preferred mitigation: **PAYG** (card attached, but $0 while inside Always Free
limits) removes idle reclamation; keep the $1 alert. If staying on pure Always
Free, sustain ~25% CPU on one OCPU (≈186 OCPU-hr/mo, ~12% of the 1,500 allowance)
or accept the reclamation risk.

### 2. Tailscale ACL ceiling

Personal plan is free for non-commercial use: 6 users, unlimited personal
devices, **3 ACL groups**, 50 tagged resources. If segmentation later needs
mgmt → secrets, mgmt → telemetry, secrets → telemetry plus customer tenants,
three groups will not express it.

Workaround: run **Headscale** (OSS control plane, compatible with Tailscale
clients) on the A1 — no 3-group ceiling — but you then own the control plane,
DERP, backups and upgrades. Start flat with 3 groups; move to Headscale only
when a concrete segmentation requirement appears.

### 3. eBPF on Ampere — verify, don't assume

Do **not** assume kernel 6.8 is required. Tetragon supports 4.19+ and recommends
arm64 **5.10 or later**; 5.15 is in its tested kernel matrix. Check the actual
image at boot (`uname -r`) — Ubuntu 24.04 images may already ship 6.8.

Verification commands:

```
tetra probe config          # CONFIG_DEBUG_INFO_BTF, BPF_JIT, CGROUP options
sudo tetra probe            # runtime feature probe
ls -l /sys/kernel/btf/vmlinux
cat /sys/kernel/security/lockdown   # must not be confidentiality
```

Falco has no `modern_ebpf=false` toggle. Its engines are `kmod`, `modern_ebpf`,
`replay` and `nodriver`; `nodriver` means **no live kernel events**, not
"userspace-only telemetry". If modern eBPF fails on the image, use `kmod`; if
neither works, fall back to userspace Vector/OTel telemetry and record the eBPF
dimension as UNVERIFIED.

## What I cannot do from here

Open the cloud accounts, buy or enroll FIDO2 keys, run `tofu apply`, bind
Tailscale ACLs, or sign production evidence. No `tofu`/`terraform` binary is
available in this session, so no infrastructure was applied or validated.
