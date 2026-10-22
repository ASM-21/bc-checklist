# Fixtures

Every file here is SYNTHETIC: made up by `tests/make_synthetic_fixtures.py` to test plumbing only (CLAUDE.md A5). File names start with `SYNTHETIC_`, and every name, note and label inside starts with "SYNTHETIC". The unit IDs, rarity codes, form counts and level caps are invented and are not game data.

Folders say what each file must do:

- `valid/`: passes its schema and every extra rule.
- `invalid/`: fails its schema.
- `invariant/`: passes its schema but breaks a rule the schema cannot express (order, repeats). The app or the refresh gate must refuse it.
- `golden/pass`, `golden/fail`, `golden/skipped`: SYNTHETIC golden cases and the result each must give against `units/valid/SYNTHETIC_units.json`.

To change a fixture, edit the script and run `python tests/make_synthetic_fixtures.py` from the repo root.
