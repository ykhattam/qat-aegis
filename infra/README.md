# infra — Agent 1 (not started)

OpenTofu for the OCI PAYG compartment (2 OCPU / 12 GB quota, $1 billing alert),
the `Soter-PQC` retention bucket, Tailscale ACLs and the cold x86 fallback
bootstrap.

Before any PR: `tofu fmt -check && tofu validate` must pass and compartment
hard-quotas must be present. No `tofu apply` without human custodian sign-off.
