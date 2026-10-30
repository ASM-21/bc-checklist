# Accuracy

How far each value this tool shows can be trusted (CLAUDE.md A3). Accuracy here means two things: the unit list is what bc-dataset publishes, and your saved collection is never lost or changed by the tool.

The Stage 3 audit ran on 2026-10-30 ([AUDIT.md](AUDIT.md)): 20 seeded random records re-derived from the raw BCData files all matched the unit list. That checks the list against its upstream, not against the game. The table below is the builder's account, with the audit's note on "cross-checked" added after it.

## Status table: game facts

Each game fact comes from bc-dataset (snapshot 17e53266ed28a26d561f740e82436f2a8b1d763b, built from the BCData GitHub copy at ce139aac). The statuses are the `verification` labels in bc-dataset's column registry (docs/inputs/bc-dataset/columns.yml), copied into `field_status` in `site/data/units.json` and shown in the app under "How sure is each value?".

| Value | Status | Basis | Source | Notes |
|---|---|---|---|---|
| Unit ID (`unit_id`) | cross-checked | derived | bc-dataset ID_SCHEME.md: raw file number minus 1 (BCU, battlecatsinfo) | Same IDs as this repo's Stage 1 reading (docs/RECON.md section 7). |
| Form number (`form`) | cross-checked | derived | bc-dataset ID_SCHEME.md: row k of the unit file is form k (BCU, nyanko) | |
| Rarity code | cross-checked | source | bc-dataset `units.rarity_code`, unitbuy.csv index 13 (BCU, nyanko) | Stage 1 also read the same column in BCU, tbcml and bcplanner; values equal for every en and jp unit. |
| Form names | cross-checked | source | bc-dataset `names.name` | bc-dataset drops empty, repeated and placeholder names, so some forms show "Form N". |
| Level cap | cross-checked | source | bc-dataset `units.max_level`, unitbuy.csv index 50 | Used only for a warning; an entry above it is saved. Whether players can reach it today is not checked (Q4). |
| Plus-level cap | cross-checked | source | bc-dataset `units.max_plus_level`, index 51 | Warning only, as above. |
| Which forms a unit has | single-source | derived | bc-dataset `unit_forms`, by its form rule (ID_SCHEME.md) | Differs from the picture book form count on one Cat Guide unit per region (Q15). |
| Game version per region | single-source | source | BCData folder names, via bc-dataset | Old versions; see "Known limits". |
| Rarity names | unverified | none | none: bc-dataset publishes none (Q14) | Hidden. Rarities show as "Rarity 0" to "Rarity 5". |
| Shown in the Cat Guide | unverified | none | none: bc-dataset publishes no flag (Q13) | Hidden. Completion counts every listed unit. |

Counts: verified-in-game 0, cross-checked 6, single-source 2, unverified 2.

What "cross-checked" covers here (Stage 3 audit, docs/AUDIT.md): the label is copied from bc-dataset's registry, where it means two community implementations (BCU and nyanko, or BCU and battlecatsinfo) agree on a column's meaning or an ID rule. Every value still comes from a single upstream copy, the BCData GitHub mirror at ce139aac, and the implementations are not shown to be independent of each other (docs/RECON.md section 3.2). No value has a second, separate data source. Whether to keep the label or relabel these rows `single-source` is a suite-wide decision for Andrew and bc-dataset.

## Status table: this tool's own rules

These are not game facts, so they have no game status. Each is tested.

| Rule | Basis | Tested by |
|---|---|---|
| Completion: owned units over all units in the region's list (or over Cat Guide units once the flag exists), by rarity code | derived | tests/js/model.test.js: compared with an independent count on the real en list |
| A dataset update keeps saved data: missing units are archived, returning units restored | derived | tests/js/model.test.js (rename plus removal), browser check in SELF_CHECK.md |
| Backup export then import gives back exactly the same data | derived | tests/js/model.test.js, tests/js/migrate.test.js |
| Older backup formats are migrated step by step; newer ones are refused | derived | tests/js/migrate.test.js (synthetic chain; the real chain is empty at format 1.0.0) |
| Bad imports (unknown, missing or wrong-type fields) are refused with the path of each problem, and nothing changes | derived | tests/js/validate.test.js, tests/test_contracts.py, browser check |
| `owned.json` matches schemas/owned.schema.json | derived | tests/test_site.py runs the app code in Node and validates its output |
| Unit list matches bc-dataset's tables: hashes, row counts, references, form counts | source | tests/test_units_data.py, tests/test_build_units.py |
| No request ever goes to another site | derived | tests/test_site.py (CSP and code scan), tools/site_offline_check.py |

## What the statuses mean

- `verified-in-game`: matches a person's in-game observation stored in tests/golden/.
- `cross-checked`: two independent sources agree.
- `single-source`: one source only.
- `unverified`: plausible or missing, no source. Unverified values ship hidden.
- Basis `source`: read directly from upstream. `derived`: computed from sources by fixed rules. `modeled`: a forecast or heuristic. This tool has nothing modeled.

## Unverified items

Both are hidden in the app and listed in docs/OPEN_QUESTIONS.md:

1. Rarity names (Q2, Q14). The game's text file has two English label sets; which one players see is not checked, and bc-dataset publishes neither.
2. The Cat Guide flag (Q13). Without it, completion counts every listed unit.

## Known limits

<!-- caveat:form-list-derived -->Which forms a unit has is a rule bc-dataset derives from several raw fields, not one raw value. A form that exists in the game but leaves no trace in those fields would be missing, and a placeholder row could be listed. The form list needs the human check in docs/HUMAN_VERIFICATION.md.

- The unit list is an unpublished bc-dataset snapshot from old game versions (README "Data status"; docs/DATA_MODEL.md).
- Nothing has been checked in game yet. Golden cases are compared only when their game version equals the list's, so observations from today's game stay "skipped" until the list catches up; observations from wiki page revisions of the list's versions can be compared now.
- IndexedDB, persistent storage, installing the app and the update prompt run only in a browser. They were checked in headless Chromium (SELF_CHECK.md) but not yet on a real phone (docs/HUMAN_VERIFICATION.md).
