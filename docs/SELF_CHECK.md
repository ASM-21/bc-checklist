# Stage 2 self-check

This is the builder's 5-record self-check from CLAUDE.md section 9 (A12). **It is not the audit.** The Stage 3 audit, by a fresh session that did not build this repo, has not been run.

Done on 2026-10-23 against commit e9bb85d's `site/data/units.json` (unpublished bc-dataset snapshot 17e53266ed28a26d561f740e82436f2a8b1d763b).

## Five records re-derived by hand

Method: a scratch script, separate from the builder, picked five (region, unit_id) pairs with a fixed seed (20261023), read bc-dataset's `units`, `unit_forms` and `names` tables straight from the dev-only release zips with Python's csv module, assembled each record, and compared it with the shipped record field by field. For EN and JP it also read the raw BCData `unitbuy.csv` (mirror commit ce139aac, Stage 1 extract) at the unit's row: column 13 (rarity), 50 (level cap) and 51 (plus-level cap). The mirror is the same upstream as bc-dataset, so this second comparison checks the reading, not the source.

| Region | unit_id | Shipped forms (names) | Rarity code | Level cap | Plus cap | Equal to bc-dataset tables | Raw unitbuy 13 / 50 / 51 |
|---|---|---|---|---|---|---|---|
| en | 259 | 0 Radiant Aphrodite, 1 Megaphrodite, 2 Almighty Aphrodite | 4 | 60 | 70 | yes | 4 / 60 / 70 |
| jp | 270 | 0 狂乱のユキ, 1 狂乱のユキ＆ネコ, 2 狂乱のネコ耳ユキ | 4 | 60 | 70 | yes | 4 / 60 / 70 |
| kr | 797 | 0 고양이 카이오, 1 고양이 카이오CC | 1 | 50 | 20 | yes | not extracted in Stage 1 |
| tw | 206 | 0 (no name), 1 (no name) | 1 | 50 | 10 | yes | not extracted in Stage 1 |
| en | 546 | 0 Papaluga, 1 Papalan Pasalan, 2 Sukelan Kakulan | 4 | 60 | 70 | yes | 4 / 60 / 70 |

Result: 5 of 5 records equal the source tables in every field; the three with raw rows also equal the raw values. `in_cat_guide` is null in all five, as designed (no flag in the data). The tw record shows how a unit with no names appears: "Unit 206 (no name in the data)" and chips "Form 0", "Form 1".

## Whole-list checks (automated, every `make verify`)

- Per region, the unit count and the total form count equal bc-dataset's `_versions` row counts in docs/inputs/bc-dataset/ (tests/test_units_data.py).
- Every input table's SHA-256 recorded in PROVENANCE.json equals the csv_sha256 in docs/inputs/bc-dataset/samples/*/_versions.csv.
- Every sample row in docs/inputs/bc-dataset/samples/*/units.csv matches the shipped record.

## Browser checks (headless Chromium, 2026-10-23)

Run from a scratch script with the Chromium build that ships with this sandbox's tools, serving `site/` locally. Not part of CI. A real phone is still needed (docs/HUMAN_VERIFICATION.md steps 1, 2 and 7).

| Check | Result |
|---|---|
| Page loads at phone size (390 by 844) with no console error, no page error and no failed request | pass |
| Every request went to the page's own origin | pass (one origin) |
| No horizontal scrolling at phone width | pass |
| Create a profile; tick a form; the unit becomes owned; completion updates (1 of 830) | pass |
| Saved in IndexedDB; the tick survives a reload | pass |
| A second tab's edit (wishlist) shows up in the first tab without losing the first tab's tick | pass |
| Service worker activates; with the network off, a reload still shows the list and the tick | pass |
| Search "macho" finds 15 units | pass |
| Export backup and owned.json download; the owned.json lists only the form ticked | pass |
| Import the backup in a separate browser profile: same completion | pass |
| Importing a file from a newer format is refused with a plain message; saved data unchanged | pass |
| Changing the site's files and data: the "new version is ready" banner appears; "Reload now" reloads | pass |
| A unit removed from the list moves to "Archived" with its saved data and last known name | pass |
| Dark color scheme applies | pass |

Not checked here: installing to a home screen, persistent storage being granted, and screen reader output.
