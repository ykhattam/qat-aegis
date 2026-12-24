# GitHub Pages site — Qat-Aegis

Source: `docs/index.html`, `docs/assets/style.css`, `docs/assets/logo.svg`.

Static, dependency-free landing page in the **Qat Lab visual family** ("dark
void brutalism"): `#080808` void, `#0F1319` panels, `#222E3D` 1px grid lines,
`#00FF66` signal green, `#FFB800` amber, sharp corners, uppercase spaced
wordmark, circular emblem (`docs/assets/logo.svg`), 1px-gap card grids and
monospace spec blocks. No external fonts, JS, or CDN.

**Separate site, shared aesthetic — not a merged website.** See
`DEMAND_TEST.md` → "Co-marketing boundary": Qat Lab's zero-persistence
guarantee conflicts with Qat-Aegis's decision ledger, and the projects have
different jobs, buyers and maturity. Only the visual language is shared.

**Status: published at `https://ykhattam.github.io/qat-aegis/`** (MIT license,
public repo). Still **v1.0-PERSONAL / Gate 0 FAIL** — publishing the page does
not change any claim or deployment status.

## Claim hygiene for future edits

Verify every claim against `docs/DEMAND_TEST.md` and `RELEASE.md`. Never add
FIDO2, WORM, PQC, SPIFFE, compliance, novelty or benchmark claims without
signed evidence.

## Design freeze (2026-12-24)

- **Aesthetics:** Qat-Aegis now shares Qat Lab's "dark void brutalism" system.
  Both sites are visually coherent. Further redesign is deferred until demand
  signals exist; do not re-theme either site on taste alone.
- **Fonts:** keep system-local display and monospace stacks. Qat Lab's system
  explicitly avoids external font egress; loading webfonts would add network
  dependencies and weaken its zero-egress posture.
- **Paradigms / features:** no new paradigms on either site. The intake rule in
  `docs/INNOVATION.md` requires a named unmet requirement, $0 falsifiable
  testing and displacement or measured comparison against an existing component.
- **Only real visual gap:** Aegis's `og:image` is the SVG emblem rather than a
  1200x630 social preview like Qat Lab's. Optional, low priority, no claims.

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
