Status: STAGE 2 IN PROGRESS

# Progress: bc-checklist

- Stage: 2 (build). Stage 1 finished 2026-10-21 with GO WITH CHANGES; Andrew accepted all seven recommended defaults on 2026-10-22 (docs/DECISIONS.md D12).
- Milestone: M1 (contracts) done on 2026-10-22; contracts rechecked against bc-dataset's inputs and aligned on 2026-10-23. M2 (core) is next. Its inputs have arrived (docs/inputs/bc-dataset/, orchestrator commit aaeb0b5), but M2 waits for a session prompt that starts it.
- Session scope: M1 only (orchestrator message of 2026-10-23: finish M1, do not start M2).

## Done

Stage 1: docs/RECON.md, docs/OPEN_QUESTIONS.md, docs/STAGE1_REPORT.md, decisions D1 to D11.

Stage 2, M1 (contracts):

- Schemas in schemas/: profile backup, owned.json for bc-counters, units.json, its PROVENANCE.json, golden cases. Each stores its current version as the `default` of `schema_version`. docs/DATA_DICTIONARY.md regenerated; docs/DATA_MODEL.md written, with claims and console examples.
- Empty but valid site/data/units.json and site/data/PROVENANCE.json (no real units until a bc-dataset release, D12).
- Browser modules site/app/contract.js, validate.js (hand-written backup validator) and migrate.js (parse, migrate step by step, validate, refuse newer versions). Node tests in tests/js/ run with `node --test`.
- Python: src/refresh/contracts.py, validate_units.py (the unit-list gate) and golden.py (golden-case loader and comparator), with tests in tests/test_contracts.py and tests/test_golden.py.
- Synthetic fixtures in fixtures/ (valid, invalid, invariant; golden pass, fail, skipped), written by tests/make_synthetic_fixtures.py. Python's jsonschema and the Node validator are run over the same folders.
- Claims producer claims/checklist.py; caveats units-empty-until-dataset, synthetic-fixtures, owned-without-form.
- Template demo removed. NOTICE lists every upstream source read in Stage 1 with its licence status. pyproject.toml and CITATION.cff descriptions set from the spec.
- Skeleton docs given short interim content so `make ship-check` passes and CI stays green after the demo is gone (D26). M4 rewrites them.
- Decisions D12 to D27 logged. Q1 and Q9 closed in docs/OPEN_QUESTIONS.md.
- `make verify` and `make ship-check` both pass.

Recheck against bc-dataset inputs (2026-10-23, still M1, no M2 code):

- docs/RECON.md section 7: bc-dataset 17e5326 tables (from the dev-only zips, read in the scratchpad, nothing committed) compared with the Stage 1 mirror reading. Rarity codes and level caps equal for every unit; ID schemes match; form counts differ on 1 Cat Guide unit per region.
- Differences logged as D28 to D36: no Cat Guide flag in bc-dataset (D29), no rarity names (D30), field names adopted from bc-dataset (`rarity_code`, `max_level`; D31), forms and names taken as published (D32), stale game versions (D33), snapshot identified by commit plus table hashes (D34), all four regions (D35), ID schemes unchanged (D36).
- Contracts aligned: units.json and golden-case schemas renamed to bc-dataset's field names; `dataset_commit` and `source_commit` added; the gate no longer warns when no rarity labels exist at all; tests pin the bc-dataset sample columns the builder will need.
- docs/OPEN_QUESTIONS.md: Q1 reopened, Q2 to Q5, Q7, Q10 updated, Q13 to Q16 added. docs/ACCURACY.md and docs/DATA_MODEL.md updated.

## Next: M2 (core)

The inputs are in docs/inputs/bc-dataset/ and the recheck is done (D28 to D36). The full tables are not in the repo: they are in the dev-only release zips listed in docs/inputs/bc-dataset/PROVENANCE.json (scratchpad paths, development only).

1. Decide how to vendor the snapshot so CI can rebuild units.json without the dev zips: commit only the needed columns of bc-dataset's units, unit_forms and names tables under a `data` folder with their csv_sha256 (D34), or vendor units.json alone. Log it.
2. Map bc-dataset's registry `verification` labels onto `field_status` (D21, D32); `in_cat_guide` and `rarity_label` are `unverified` (D29, D30).
3. Write src/refresh/ build code that turns the bc-dataset tables into site/data/units.json plus PROVENANCE.json, gated by `python -m src.refresh.validate_units`. Build real (small, licence-checked) fixtures from the inputs.
5. Then the v1 core from docs/SPEC.md section 4 items 1 to 5: list with search and filters, per-unit state, completion stats and bulk actions, profiles, export and import (JSON, CSV, owned.json), storage durability. Edge-case tests from SPEC section 8.

## Blockers

- Needs Andrew: D29 (completion counts every listed unit because bc-dataset has no Cat Guide flag, against decision 3) and D33 (the list is from game versions en 14.7.0, jp 15.0.0, so newer units are missing). Asking bc-dataset for the Cat Guide flag and rarity names (Q13, Q14) would remove both gaps.
- bc-dataset's audit is unfinished and nothing is published; a rebuild of the snapshot may be needed (Q16).
- Human tasks (Andrew): the GitHub name search before creating the repo; contacting GeckMan's tracker maintainer after v1 (docs/LAUNCH_CHECKLIST.md).

## Resume prompt

"Read CLAUDE.md, docs/SPEC.md, docs/PROGRESS.md, docs/DECISIONS.md (D28 to D36), docs/RECON.md section 7 and docs/DATA_MODEL.md. Then read docs/inputs/bc-dataset/. Run Stage 2 milestone M2 as listed under 'Next' in docs/PROGRESS.md. After the milestone run make verify, commit, and update docs/PROGRESS.md. Do not run the audit."
