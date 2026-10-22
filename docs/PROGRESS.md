Status: STAGE 2 IN PROGRESS

# Progress: bc-checklist

- Stage: 2 (build). Stage 1 finished 2026-10-21 with GO WITH CHANGES; Andrew accepted all seven recommended defaults on 2026-10-22 (docs/DECISIONS.md D12).
- Milestone: M1 (contracts) done on 2026-10-22. M2 (core) is next and waits for bc-dataset's real unit data.
- Session scope set by Andrew: M1 only, then stop.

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

## Next: M2 (core)

Starts only when the orchestrator has copied bc-dataset's outputs into docs/inputs/bc-dataset/ (ID_SCHEME.md, the units, unit_forms and names tables or a release link with hashes, registry/columns.yml).

1. Read docs/inputs/bc-dataset/ first. List every difference between it and the spec or these schemas in docs/DECISIONS.md (D11, D27). The inputs win over every contract guess: unit_id and form numbering, rarity codes and labels, Cat Guide flag, level caps, game versions per region.
2. Recheck the Stage 1 items in docs/STAGE1_REPORT.md under "What failed or is unverified" against the inputs.
3. Map bc-dataset's column registry onto `field_status` (D21). Adjust schemas/units.schema.json if needed, with a version bump and a DECISIONS entry.
4. Write src/refresh/ build code that turns the bc-dataset tables into site/data/units.json plus PROVENANCE.json, gated by `python -m src.refresh.validate_units`. Build real (small, licence-checked) fixtures from the inputs.
5. Then the v1 core from docs/SPEC.md section 4 items 1 to 5: list with search and filters, per-unit state, completion stats and bulk actions, profiles, export and import (JSON, CSV, owned.json), storage durability. Edge-case tests from SPEC section 8.

## Blockers

- bc-dataset outputs are not in docs/inputs/bc-dataset/ yet. M2 cannot start without them.
- Human tasks (Andrew): the GitHub name search before creating the repo; contacting GeckMan's tracker maintainer after v1 (docs/LAUNCH_CHECKLIST.md).

## Resume prompt

"Read CLAUDE.md, docs/SPEC.md, docs/PROGRESS.md, docs/DECISIONS.md and docs/DATA_MODEL.md. Then read everything in docs/inputs/bc-dataset/. Run Stage 2 milestone M2 as listed under 'Next' in docs/PROGRESS.md. After the milestone run make verify, commit, and update docs/PROGRESS.md. Do not run the audit."
