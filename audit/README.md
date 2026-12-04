# audit — Agent 6 (not started)

Cross-model PR auditor and CI runner for Qat-Aegis: `tofu validate`, OPA client
boundary checks, Sigstore digest pinning, and review by a different model family
than the authoring agent. Blocks merge on any S >= 5 finding.

Bermuth's gate policies are audited in the Bermuth repository; this runner
verifies only the tokens and signed bundles reaching Qat-Aegis.
