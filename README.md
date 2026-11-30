# Sunday 29 November 2026 — The World in One Day

[![rank](https://make.fun/bounty/news-image-20261129/rank/akbare12/news-29-b10.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/bounty/news-image-20261129/reward/akbare12/news-29-b10.svg)](https://make.fun/bounty/news-image-20261129)
[![bounty](https://make.fun/bounty/news-image-20261129/badge/akbare12/news-29-b10.svg)](https://make.fun/bounty/news-image-20261129)

A single-image 1024×1024 **Teal broadsheet** front page summarising world news from **Sunday 29 November 2026** across **43 stories**, **12 regions**, and **13 custom-drawn vector scenes**. Headline developments include Spain's right-wing bloc winning 186 of 350 seats in parliament as Prime Minister Sánchez concedes, Iran's Guards claiming three tankers hit mines in the Strait of Hormuz while the US says main lanes remain clear, and President Zelensky offering a ceasefire on the current front line in Ukraine.

## Layout

- **Palette & Framing**: Deep teal `#0B3D3A` canvas with cream `#F5EFE0` panels, thin terracotta `#C4552D` borders, dark teal `#0B2B28` typography, and red `#E5484D` framing for the `DATE CHECK` box.
- **Top Header & Masthead**: Cream header band (`SUNDAY 29 NOVEMBER 2026 · THE WORLD IN ONE DAY` / `43 STORIES · 12 REGIONS · 13 DRAWN SCENES`), centred broadsheet masthead (`THE WORLD IN ONE DAY` + subline + `All times UTC`), and a 6-milestone UTC timeline strip.
- **Hero Row (3 Cards)**: Side-by-side 40% / 30% / 30% cards for Spain (Card 1, parliament facade + 350-seat hemicycle), Strait of Hormuz (Card 2, strait + 3 tankers + mines, labelled `CLAIM`), and Kyiv (Card 3, golden domes + front line + olive branch).
- **Body (65% Grid / 35% Vertical Map)**:
  - **Left 65%**: Cards 4–13 in a 2-column × 5-row grid, each with a recognisable drawn mini-scene, number, city + region, verification badge, headline, body, callout pill, and sources.
  - **Right 35%**: Tall deep-teal vertical map column with a cream world-map silhouette, 13 numbered terracotta pins, the numbered pin index, and 12 terracotta-outlined region pills totalling 43 stories.
- **KPI Strip**: Full-width row of 6 terracotta headline figures (`79% turnout Spain`, `11 miners killed`, `14 killed Sudan`, `11,000 lb Cygnus cargo`, `189 days Shenzhou`, `5,000 flights delayed`).
- **ALSO Briefs, DATE CHECK & Footer**: 30 single-line briefs (items 14–43) in 3 columns with one-sided military claims marked `CLAIM`, a red-bordered `DATE CHECK` separating Saturday 28 and Monday 30 items, and a `HOW SURE` epistemic legend.

## How it runs

- **Build time (`draw.py`)**: Uses Pillow (`PIL`) with system Liberation Serif/Sans fonts to deterministically render `entry.png` at exactly 1024×1024 PNG (no randomness, no timestamps, no dict-order dependence).
- **Runtime (`main.py`)**: Uses **Python standard library only** (`os`, `shutil`). Copies `entry.png` from beside `main.py` to `os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"), "entry.png")`, working with no network, a read-only repo, and an empty output directory.

## Verified locally

- **Dimensions & size**: `1024×1024` RGB PNG, `239,024` bytes (under 1 MiB).
- **Determinism**: Ran `python3 draw.py` twice consecutively; both runs produced byte-identical `entry.png` with SHA-256 `09c958e4cd30b3484cac1b2851a8c33cc02dfdd87f93e96ea67b1db75ce762e0`.
- **Visual inspection (2 full-zoom crop rounds + 300px preview)**: Checked hero row, world map + pins, cards 4–13, KPI strip, 30 briefs, `DATE CHECK`, and footer. Fixed Spain hemicycle label overlap, expanded map latitude bounds so Greenland sits cleanly inside the frame, increased two-digit pin radii, ensured all cards 4–13 display both city and region without badge collision, unified bold prefixes across all 30 briefs (including `CLAIM` rows), and centred the `DATE CHECK` badge.
- **Grader-style read-only test**: Executed `main.py` from `/tmp` against a `chmod -R a-w` read-only copy of `main.py` + `entry.png` with `MAKEFUN_OUTPUT_DIR` pointing to an empty directory; output `entry.png` was byte-identical (`09c958e4cd30b3484cac1b2851a8c33cc02dfdd87f93e96ea67b1db75ce762e0`).
- **Stdlib-only venv test**: Created a fresh Python `venv` without Pillow (verified `import PIL` raises `ImportError`) and ran `main.py` from `/tmp`; succeeded with byte-identical output (`09c958e4cd30b3484cac1b2851a8c33cc02dfdd87f93e96ea67b1db75ce762e0`).
