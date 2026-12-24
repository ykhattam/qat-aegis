# GitHub Pages site — Qat-Aegis

Static, dependency-free landing page in the aesthetic of comparable developer
security projects: dark charcoal surface, thin grid, restrained mint accent,
monospace metadata, and a simple geometric gate mark (`assets/logo.svg`).

**Status: built, not published.** No Pages branch, workflow, remote or deployment
was created. The repo currently has no git remote.

## Before enabling Pages

1. Add a `LICENSE` file (`docs/DEMAND_TEST.md` forbids publishing repo code
   before one exists).
2. Decide public visibility — the site lives inside the repo, so making the repo
   public publishes both.
3. Replace `OWNER/REPO` in `index.html` (the "source" link in the header) with
   the real GitHub path.
4. Verify every claim against `docs/DEMAND_TEST.md` and `RELEASE.md`. Never add
   FIDO2, WORM, PQC, SPIFFE, compliance, novelty or benchmark claims without
   signed evidence.

## Enable Pages (manual, no workflow needed)

GitHub → repository **Settings → Pages → Build and deployment**:
- Source: `Deploy from a branch`
- Branch: `main`, folder: `/site`

## Preview locally

```sh
cd site && python3 -m http.server 8000
# open http://127.0.0.1:8000
```

## Files

- `index.html` — single-page content, semantic HTML, no external fonts or JS
- `assets/style.css` — responsive dark theme, one accent colour
- `assets/logo.svg` — simple gate mark, also used as favicon
