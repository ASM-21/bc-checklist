# Accuracy

How far each value this tool shows can be trusted (CLAUDE.md A3). Accuracy here means two things: the unit list is what bc-dataset publishes, and your saved collection is never lost or changed by the tool.

The Stage 3 audit ran on 2026-10-30 ([AUDIT.md](AUDIT.md)): 20 seeded random records re-derived from the raw BCData files all matched the unit list. That checks the list against its upstream, not against the game. The table below is the builder's account; after the audit, the status labels changed twice (see the note under the table), and the unit list was rebuilt from live BCData (DECISIONS.md D52). Delta audit 2 (AUDIT.md, top section) checked that rebuild: the list is exactly what the refresh pipeline makes from bc-dataset's tables, and seeded records match those tables and the raw BCData copy, again against the upstream, not the game.

## Status table: game facts

Each game fact comes from bc-dataset (snapshot f48d1eb15a9b31b4af2dedf1e703b78dd962b180; game data sourced from BCData (https://git.battlecatsmodding.org/fieryhenry/BCData) which is hosted by fieryhenry (https://codeberg.org/fieryhenry), at commit 8644713). The statuses are the `verification` labels in bc-dataset's column registry (docs/inputs/bc-dataset/columns.yml), copied into `field_status` in `site/data/units.json`, with the registry's `independence_unproven` flag copied beside them. They are shown in the app under "How sure is each value?". Every status cell and count below is written by `make claims` from those files.

| Value | Status | Basis | Source | Notes |
|---|---|---|---|---|
| Unit ID (`unit_id`) | <!-- claim:status-unit_id -->single-source<!-- /claim --> | derived | bc-dataset ID_SCHEME.md: raw file number minus 1 (BCU; battlecatsinfo agrees, a consistency check) | Same IDs as this repo's Stage 1 reading (docs/RECON.md section 7). |
| Form number (`form`) | <!-- claim:status-form -->single-source<!-- /claim --> | derived | bc-dataset ID_SCHEME.md: row k of the unit file is form k (BCU) | |
| Rarity code | <!-- claim:status-rarity_code -->single-source<!-- /claim --> | source | bc-dataset `units.rarity_code`, unitbuy.csv index 13 (BCU; battlecatsinfo agrees, a consistency check) | Stage 1 also read the same column in BCU, tbcml and bcplanner; values equal for every en and jp unit. |
| Form names | <!-- claim:status-form_name -->single-source<!-- /claim --> | source | bc-dataset `names.name` | bc-dataset drops empty, repeated and placeholder names, so some forms show "Form N". Names are shown as each region's game files hold them: the EN list names unit 673 ネコチーター, in Japanese, because the EN game file holds that name (already in BCData's 14.4.0en resLocal/Unit_Explanation674_en.csv, checked by the suite orchestrator). |
| Level cap | <!-- claim:status-max_level -->single-source<!-- /claim --> | source | bc-dataset `units.max_level`, unitbuy.csv index 50 | Used only for a warning; an entry above it is saved. Whether players can reach it today is not checked (Q4). |
| Plus-level cap | <!-- claim:status-max_plus_level -->single-source<!-- /claim --> | source | bc-dataset `units.max_plus_level`, index 51 | Warning only, as above. |
| Which forms a unit has | <!-- claim:status-forms -->single-source<!-- /claim --> | derived | bc-dataset `unit_forms`, by its form rule (ID_SCHEME.md): the count in the picture book file (nyankoPictureBookData.csv cell 2, which a save editor reads as the number of forms), never more than the unit's stat file has rows (its D-60, D-66) | Read per region, so one unit can differ between regions: Heracrist (471) has 2 forms in en, kr and tw and 3 in jp, an open case upstream. |
| Game version per region | <!-- claim:status-game_version -->single-source<!-- /claim --> | source | BCData version folders at commit 8644713, via bc-dataset | The newest in BCData when bc-dataset fetched it; see "Known limits". |
| Rarity names | <!-- claim:status-rarity_label -->unverified<!-- /claim --> | none | none: bc-dataset publishes none (Q14) | Hidden. Rarities show as "Rarity 0" to "Rarity 5". |
| Shown in the Cat Guide | <!-- claim:status-in_cat_guide -->unverified<!-- /claim --> | none | none: bc-dataset publishes no flag (Q13) | Hidden. Completion counts every listed unit. |

Counts: verified-in-game <!-- claim:accuracy-count-verified-in-game -->0<!-- /claim -->, cross-checked <!-- claim:accuracy-count-cross-checked -->0<!-- /claim -->, cross-checked* <!-- claim:accuracy-count-cross-checked-star -->0<!-- /claim -->, single-source <!-- claim:accuracy-count-single-source -->8<!-- /claim -->, unverified <!-- claim:accuracy-count-unverified -->2<!-- /claim -->.

<!-- caveat:cross-checked-star -->No value is cross-checked now. Battle Cats Ultimate and battlecatsinfo agree on these columns, but battlecatsinfo's main developer said that most of its formulas were referenced from Battle Cats Ultimate early on (https://github.com/battlecatsinfo/battlecatsinfo.github.io/issues/50). A program that learned from another is not a second source, so that agreement counts as one source and bc-dataset relabeled every such column `single-source`; the comparison stays as a consistency check. The decisions and their basis are in [DECISIONS.md](DECISIONS.md) D46 and D49 (bc-dataset D-41 and D-53). Every value also comes from one copy of the game data, BCData on fieryhenry's Forgejo at 8644713. If a later source is shown to be independent, bc-dataset marks the column `cross-checked`, or `cross-checked*` (two sources agree, but they are not shown to be independent of each other); the app shows either with no code change. A person checking a value in the game makes it `verified-in-game`.

## Status table: this tool's own rules

These are not game facts, so they have no game status. Each is tested.

| Rule | Basis | Tested by |
|---|---|---|
| Completion: owned units over all units in the region's list (or over Cat Guide units once the flag exists), by rarity code | derived | tests/js/model.test.js: compared with an independent count on the real en list |
| A dataset update keeps saved data: missing units are archived, returning units restored, ticked forms the list no longer has stay saved and are named on screen, and the app says what changed | derived | tests/js/model.test.js (rename plus removal); tests/js/saves.test.js with a backup the app made on the older list (fixtures/saves/); browser checks in AUDIT.md (delta audit 2: load, import and an installed copy, with saves made by the older app on the older list) |
| Backup export then import gives back exactly the same data | derived | tests/js/model.test.js, tests/js/migrate.test.js |
| Older backup formats are migrated step by step; newer ones are refused | derived | tests/js/migrate.test.js (synthetic chain; the real chain is empty at format 1.0.0) |
| Bad imports (unknown, missing or wrong-type fields) are refused with the path of each problem, and nothing changes | derived | tests/js/validate.test.js, tests/test_contracts.py, browser check |
| `owned.json` matches schemas/owned.schema.json | derived | tests/test_site.py runs the app code in Node and validates its output |
| Unit list matches bc-dataset's tables: hashes, row counts, references, form counts | source | tests/test_units_data.py, tests/test_build_units.py |
| No request ever goes to another site | derived | tests/test_site.py (CSP and code scan), tools/site_offline_check.py |

## What the statuses mean

- `verified-in-game`: matches a person's in-game observation stored in tests/golden/.
- `cross-checked`: two independent sources agree.
- `cross-checked*`: two sources agree, but they are not shown to be independent of each other.
- `single-source`: one source only.
- `unverified`: plausible or missing, no source. Unverified values ship hidden.
- Basis `source`: read directly from upstream. `derived`: computed from sources by fixed rules. `modeled`: a forecast or heuristic. This tool has nothing modeled.

## Unverified items

Both are hidden in the app and listed in docs/OPEN_QUESTIONS.md:

1. Rarity names (Q2, Q14). The game's text file has two English label sets; which one players see is not checked, and bc-dataset publishes neither.
2. The Cat Guide flag (Q13). Without it, completion counts every listed unit.

## Known limits

<!-- caveat:form-list-derived -->Which forms a unit has is a rule bc-dataset derives, not one raw value: the picture book count, capped by the stat file's rows, with a fallback to other fields for units the picture book file does not list. The meaning of that count rests on one reading (a save editor's) and a few wiki cases. A form the game adds later, or that a region gets later, is missing until the files have it. The form list needs the human check in docs/HUMAN_VERIFICATION.md.

- The unit list is an unpublished bc-dataset snapshot, not yet a tagged release (README "Data status"; docs/DATA_MODEL.md). Its versions are the newest in BCData when bc-dataset fetched it; later game updates are missing until a refresh.
- bc-dataset leaves out unit IDs whose files only repeat the values of unit 0 (the Cat) and that have no name (its D-61, a default it applied that awaits Andrew). Those IDs are not in the list; a saved entry for one is archived, not deleted.
- Nothing has been checked in game yet. Golden cases are compared only when their game version equals the list's, so observations from today's game stay "skipped" until the list catches up; observations from wiki page revisions of the list's versions can be compared now.
- IndexedDB, persistent storage, installing the app and the update prompt run only in a browser. They were checked in headless Chromium (SELF_CHECK.md) but not yet on a real phone (docs/HUMAN_VERIFICATION.md).
