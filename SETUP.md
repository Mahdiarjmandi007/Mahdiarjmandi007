# Setup

This is a GitHub profile README — the special repository whose `README.md` is
rendered on your GitHub profile page.

## 1. Publish it

1. Create a **public** repository named exactly **`Mahdiarjmandi007`**.
   Do not initialize it with a README (or pull before pushing).
2. From this folder:

```bash
git init
git add .
git commit -m "Add profile README"
git branch -M main
git remote add origin https://github.com/Mahdiarjmandi007/Mahdiarjmandi007.git
git push -u origin main
```

The profile page will pick up `README.md` automatically.

## 2. Enable the daily refresh

- Open the **Actions** tab and enable workflows.
- If the auto-commit step fails, go to **Settings → Actions → General →
  Workflow permissions** and select **Read and write permissions**.

The workflow in `.github/workflows/update-profile-art.yml` refreshes the
contribution heatmap, the stats line and all generated SVGs every day at
~05:17 UTC.

## 3. Personalize

| What | Where |
| --- | --- |
| Hero (name, role, chips, prompt) | `scripts/make_hero.py` |
| Neofetch card | `scripts/make_info_card.py` |
| Heatmap layout and colors | `scripts/render_heatmap_svg.py` |
| Project cards | `scripts/make_project_cards.py` |
| Contact badges | `README.md` |
| Avatar | `assets/avatar.jpg` |

After editing, regenerate the art (no third-party packages required):

```bash
python scripts/make_hero.py
python scripts/make_info_card.py
python scripts/render_heatmap_svg.py
python scripts/make_project_cards.py
```

## Notes

- If you change your GitHub avatar, replace `assets/avatar.jpg` and rerun
  `python scripts/make_hero.py`. The avatar is embedded in the SVG so it renders
  reliably on GitHub.
- Contribution data comes from the public
  [jogruber contributions API](https://github.com/grubersjoe/github-contributions-api).
  If the API is unavailable, the previous `data/contributions.json` is kept.
- Repository stars, followers and repo count come from the GitHub REST API.
