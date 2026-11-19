# Real bc-dataset fixtures

These folders are small real captures of bc-dataset output (the dev-only release zips described by bc-dataset commit f48d1eb15a9b31b4af2dedf1e703b78dd962b180, the snapshot copied into docs/inputs/bc-dataset/; built by bc-dataset 9d8aafd from fieryhenry's BCData on his Forgejo at 8644713, EN 15.6.1 and JP 15.7.2). They are not synthetic.

Each folder has the layout of a bc-dataset release zip: `PROVENANCE.json` (bc-dataset's own file, unchanged) and `csv/` with the `units`, `unit_forms`, `names` and `_columns` tables. Only rows are dropped: the first 30 unit IDs of `units` and `unit_forms`, their unit names in `names`, and the registry rows for those three tables in `_columns`. `_versions` is rewritten with the row counts and SHA-256 of the cut-down tables, so the builder's hash gate can run on them.

They hold names and numbers only (CLAUDE.md section 3): no art, no descriptions, no raw game files. Licence: bc-dataset is Apache-2.0 (suite rule); the game facts belong to PONOS.

Made by `python tests/make_real_fixtures.py <release zips>`.
