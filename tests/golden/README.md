# Golden cases

Each `*.json` file here records one thing a person saw in the game or on the Battle Cats Wiki on Miraheze (CLAUDE.md A1, source S4). The format is `schemas/golden_case.schema.json`, described in docs/DATA_MODEL.md. The file name, without `.json`, must equal `case_id`.

`python -m src.refresh.golden` compares every case with `site/data/units.json`. A case is compared only when its region and game version match the unit list exactly; otherwise it is reported as skipped. `make verify` fails if any case fails.

No case is recorded yet. The steps to record one are in docs/HUMAN_VERIFICATION.md.
