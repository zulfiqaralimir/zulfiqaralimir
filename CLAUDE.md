# GitHub profile README (zulfiqaralimir)

## How to start
- **Open:** `D:\zulfiqaralimir-profile`, then run `claude` in that folder.
- **Fonts:** see TYPOGRAPHY.md; needs `pip install fonttools`.
- **Use:** `README.md` is the profile page. Regenerate the static SVGs (banner, divider, project cards) with `python scripts/build_assets.py`. Refresh the activity cards with `GITHUB_TOKEN=$(gh auth token) python scripts/update_stats.py` (the Action does this weekly once published).
- **Inputs/outputs:** edit card text in `PROJECTS` inside `scripts/build_assets.py`; outputs land in `assets/`. Workflow: `.github/workflows/update-stats.yml`.
- **Pending:** the GitHub repo `zulfiqaralimir/zulfiqaralimir` does not exist yet, so the profile is not live. Create it public, push this folder, then run the workflow once. Decide about the private FirePulse AI repo (its card has no link). Add Google Scholar only if a profile URL exists.

## Notes
- github-readme-stats.vercel.app was returning DEPLOYMENT_PAUSED on 2026-12-05, hence the self-generated stats cards.
- Only verified claims: no unpublished paper is described as published.
