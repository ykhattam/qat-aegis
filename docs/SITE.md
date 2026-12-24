# GitHub Pages site — Qat-Aegis

Source: `docs/index.html`, `docs/assets/style.css`, `docs/assets/logo.svg`.

Static, dependency-free landing page in the aesthetic of comparable developer
security projects: dark charcoal surface, thin grid, restrained mint accent,
monospace metadata, and a simple geometric gate mark (`docs/assets/logo.svg`).

**Status: published at `https://ykhattam.github.io/qat-aegis/`** (MIT license,
public repo). Still **v1.0-PERSONAL / Gate 0 FAIL** — publishing the page does
not change any claim or deployment status.

## Claim hygiene for future edits

Verify every claim against `docs/DEMAND_TEST.md` and `RELEASE.md`. Never add
FIDO2, WORM, PQC, SPIFFE, compliance, novelty or benchmark claims without
signed evidence.

## Pages configuration (no workflow needed)

GitHub → repository **Settings → Pages → Build and deployment**:
- Source: `Deploy from a branch`
- Branch: `master`, folder: `/docs` (GitHub Pages branch source only accepts `/` or `/docs`)

## Preview locally

```sh
cd docs && python3 -m http.server 8000
# open http://127.0.0.1:8000
```

## Files

- `docs/index.html` — single-page content, semantic HTML, no external fonts or JS
- `docs/assets/style.css` — responsive dark theme, one accent colour
- `docs/assets/logo.svg` — simple gate mark, also used as favicon
