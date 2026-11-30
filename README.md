# Sunday 29 November 2026 — The World in One Day

[![rank](https://make.fun/bounty/news-image-20261129/rank/akbare12/news-29-b10.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/bounty/news-image-20261129/reward/akbare12/news-29-b10.svg)](https://make.fun/bounty/news-image-20261129)
[![bounty](https://make.fun/bounty/news-image-20261129/badge/akbare12/news-29-b10.svg)](https://make.fun/bounty/news-image-20261129)

One image that sums up Sunday 29 November 2026: 43 stories across 12
regions, 13 of them drawn as picture cards with mini-scenes, the other 30
as one-line briefs with their sources.

## The day at a glance

- **Spain swings right** — PP + UPN + Vox take 186 of 350 seats; Sánchez concedes after 8 years in power.
- **Hormuz** — Iran's Guards say 3 tankers hit mines (claim, not verified: the US says the main lanes are clear).
- **Kyiv** — Zelensky offers a ceasefire on the current front line.
- **Crete** — 2,027 migrant arrivals in one day, the most this year.
- **Shenzhou-23** lands with Pakistan's first astronaut after 189 days in orbit.
- **Bern** — Swiss voters ease limits on arms exports, 54.3% yes.

## Layout

A dark navy masthead with the date in white, then a wide Spain hero card
beside a vertical KPI sidebar of six big numbers (186 seats, 79% turnout,
3 tankers, 2,027 arrivals, 54.3% yes, 189 days in orbit). Cards 2–13
follow in three rows of four. A full-width world map with numbered pins
sits below the cards, then the 30-brief ALSO list in two columns, the
red-bordered DATE CHECK, and the HOW SURE footer. Every card carries a
badge — OFFICIAL, CONFIRMED, REPORTED or CLAIM — and one-sided numbers
are labelled CLAIM. A strip of 12 region pills under the masthead adds
up to the 43 stories, and a UTC strip lists the day's six milestones.

## How it runs

`draw.py` (Pillow, build time only) renders `entry.png` at 1024×1024.
`main.py` is standard library only and copies `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png`, so it runs in the grader's stdlib-only
sandbox with no network. The render is deterministic: running `draw.py`
twice produces byte-identical output.

## Verified locally

- `entry.png` is 1024×1024 and under 1 MiB.
- `draw.py` run twice gives byte-identical output.
- `main.py` was checked from a different working directory with
  `MAKEFUN_OUTPUT_DIR` pointing at an empty folder, a read-only copy of
  the repository, and a stdlib-only venv without Pillow.

## License

MIT — see LICENSE.
