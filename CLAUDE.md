# GitHub profile README (zulfiqaralimir)

## How to start
- **Open:** `D:\zulfiqaralimir-profile`, then run `claude` in that folder.
- **Fonts:** see TYPOGRAPHY.md; needs `pip install fonttools`.
- **Use:** `README.md` is a two-column page (profile card left, content right). Rebuild every SVG with `python scripts/build_assets.py` (needs `pip install fonttools`). Refresh the stats cards with `GITHUB_TOKEN=$(gh auth token) python scripts/update_stats.py` (the Action does this weekly).
- **Inputs/outputs:** edit card text in `PROJECTS` inside `scripts/build_assets.py`; outputs land in `assets/`. Workflow: `.github/workflows/update-stats.yml`.
- **Pending:** profile is live. Pin 6 repos by hand on the profile page. FirePulse AI card has no link while its repo is private. Add Google Scholar only if a profile URL exists.

## Notes
- github-readme-stats.vercel.app was returning DEPLOYMENT_PAUSED on 2026-12-05, hence the self-generated stats cards.
- Only verified claims: no unpublished paper is described as published.
