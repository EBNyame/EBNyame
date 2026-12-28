# How this profile works

Nothing on the profile depends on an outside widget service. GitHub Actions draws each graphic as an SVG and stores it in this repository.

| Part | Made by | Updates |
|:--|:--|:--|
| Header, typing lines, buttons, project result, cloth, totals and languages | `profile/build.py`, run by `.github/workflows/profile.yml` | Daily, saved to the `profile-assets` branch |
| Christmas and New Year banner | `festive/festive.py`, run by `.github/workflows/festive.yml` | Dec 1 to Jan 7, between the `festive` comments in the main README |

## Change something

- **Name, role, typing lines or buttons:** edit the "Edit these" section at the top of `build.py`. Saving it redraws everything within a few minutes.
- **Colours:** edit `INK`, `CREAM`, `GOLD`, `GREEN`, `RED` and `BLUE` in the same place.
- **Projects, tools and milestones:** edit the main `README.md`.
- **Redraw now:** go to Actions, choose Profile graphics, then Run workflow.

## Good to know

- The figures come from GitHub's API, using the token that Actions provides. There are no secrets to set up.
- The current streak appears only when it reaches 7 days. Until then, active days are shown.
- Jupyter notebooks count as Python in the language bar.
- Animations stop for visitors who have reduced motion turned on.
- The typeface is Bricolage Grotesque (SIL Open Font License), drawn as outlines so it looks the same on every device.

## Run it on your computer

```bash
npm install --no-save --prefix . @fontsource/bricolage-grotesque@5.3.2
pip install fonttools
GITHUB_TOKEN=your_token python profile/build.py out
```
