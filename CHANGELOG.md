# Changelog

All notable changes to this repo are listed here. The format follows
[Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and versions
follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).
Breaking changes to outputs or schemas happen only in major versions.

## [Unreleased]

### Fixed (Stage 3 audit, docs/AUDIT.md)

- `owned.json` leaves out ticked forms the current unit list does not
  have, and the app says how many; the profile keeps them.
- The service worker fills its cache past the browser's HTTP cache, so a
  new version cannot store old copies of app files.
- The hidden file input is out of the keyboard tab order.
- `python -m src.refresh.golden` exits 2 when the cases folder is missing,
  instead of reporting zero cases as a pass.
- README and docs/ACCURACY.md say what "cross-checked" covers for this list.

### Changed (after the Stage 3 audit)

- `units.json` schema 1.1.0: each region list carries `independence_unproven`
  beside `field_status`, copied from bc-dataset's registry. The app and docs
  show `cross-checked*` when two sources agree without shown independence
  (docs/DECISIONS.md D46).
- The unit list was rebuilt from bc-dataset snapshot b584f08 (after 04eb5bc).
  The unit records are unchanged; every game fact is now `single-source`,
  because battlecatsinfo is not independent of Battle Cats Ultimate (D48, D49).
- docs/ACCURACY.md and the README take their status cells and counts from
  `make claims`.
- NOTICE lists battlecatsinfo and the nyanko data crate, both via bc-dataset.
- `make ship-check` allows large data files in folders named `inputs` (D50).

### Added

- The checklist web app in `site/`: profiles per account and region,
  unit list with search, rarity and status filters and paging, owned and
  form ticks, optional level and plus level with soft cap warnings,
  wishlist, notes, completion overall and by rarity code, bulk mark and
  clear, archived view, backup export and import (merge), CSV and
  `owned.json` exports. Saves in IndexedDB, localStorage or memory; safe
  across tabs; backup reminder; persistent storage request.
- Installable and offline: service worker with a hashed version and a
  "Reload now" prompt; manifest and icon; strict Content-Security-Policy.
- The unit list for en, jp, kr and tw from an unpublished bc-dataset
  snapshot (17e5326 at first, now b584f08; to be replaced by tagged releases
  before launch).
- `src/refresh/build_units.py` (gated builder), `src/refresh/field_map.json`,
  `src/refresh/check_release.py` and the `refresh` and `pages` workflows.
- docs/PRIVACY.md, docs/FAQ.md, docs/SELF_CHECK.md and full versions of the
  README, ACCURACY, HUMAN_VERIFICATION, FIRST_RUN_CHECKLIST and
  LAUNCH_CHECKLIST.
- JSON Schemas for the profile backup, `owned.json` (for bc-counters), the
  unit list, its PROVENANCE.json and golden cases, with docs/DATA_MODEL.md.
- An empty, valid `site/data/units.json` and PROVENANCE.json. Real units come
  only from a bc-dataset release.
- The app's import check and migration harness (`site/app/`), tested with
  Node's built-in test runner against the same synthetic fixtures as the
  Python schema tests.
- The unit-list gate `python -m src.refresh.validate_units` and the golden
  case runner `python -m src.refresh.golden`.
- Synthetic fixtures in `fixtures/`, written by
  `tests/make_synthetic_fixtures.py`.
- From bc-template: shared tools in `tools/`: claims checker, console example runner, schema
  validator, data dictionary generator, canonical JSON writer, polite HTTP
  client, one-issue-per-failure GitHub issue tool, static site offline check,
  social preview renderer, keepalive and ship check.
- Makefile targets `verify`, `claims`, `examples`, `test`, `lint` and
  `ship-check`.
- CI and keepalive workflows with third-party actions pinned to commit SHAs.
- "Report a wrong value" issue form.
- Documentation, LICENSE, NOTICE, CITATION.cff, CONTRIBUTING.md and
  ROADMAP.md.

### Removed

- The bc-template demo files.
