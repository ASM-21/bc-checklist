# Human verification

Checks only a person can do, ordered by impact (CLAUDE.md A8). This is an interim version written at milestone M1. No check can be done yet, because there is no unit list or app to compare against. Full step-by-step instructions are written in M4.

## How to record a result

Each observation becomes one file in `tests/golden/`, in the format of `schemas/golden_case.schema.json` (docs/DATA_MODEL.md, "Golden cases"):

- `case_id`: a short ID, also used as the file name, for example `en-15.6.0-cat-guide-count`.
- `kind`: `cat_guide_count` or `unit`.
- `region`, `game_version`: as shown in the game, or as stated on the wiki page.
- `unit_id`, `form`: the unit and form you looked at (null for a count).
- `observed`: only the values you actually looked at: `count`, `name`, `rarity_label`, `form_count`, `max_base_level`, `max_plus_level`.
- `source` (`in-game` or `wiki`), `evidence` (a wiki revision URL, or exact steps plus the screenshot name in the issue), `observed_by` (your GitHub name), `observed_date`.

Then run `python -m src.refresh.golden`. A case that does not match the unit list fails the build until the data or the case is fixed.

## Planned checks

1. Count the units in the in-game Cat Guide for EN and for JP, and compare with the app's count.
2. Compare 20 unit names and rarities, chosen at random by the app, with the in-game Cat Guide or the Miraheze wiki.
3. Note which rarity labels the game shows (docs/OPEN_QUESTIONS.md Q2).
4. Check the level caps of 3 units (Q4).
5. Install the app on a phone, turn on airplane mode, and confirm it still opens and saves.
6. Export a backup, clear the site's data, import the backup, and confirm nothing was lost.
