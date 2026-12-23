# Changelog

All notable changes to this repo are listed here. The format follows
[Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and versions
follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).
Breaking changes to outputs or schemas happen only in major versions.

## [Unreleased]

### Fixed

- tests/js/layout.test.js no longer hangs `node --test` (and so `make test`
  and `make verify`) on a machine where Playwright is installed but its
  Chromium is not. It now skips with a note there, as D56 intends, and if
  Chromium fails to start it fails at once instead of leaving its test
  server open.

### Changed

- The README links the live app and shows one screenshot of it
  (docs/img/site-units.png, D58).

- The unit list is rebuilt from bc-dataset's 16.x releases (en-16.0.0,
  jp-16.1.0, kr-16.0.0, tw-16.0.0): 12 new cats in EN, KR and TW and 10 in JP,
  none removed. Saved profiles keep everything they had.

- The unit list now comes from bc-dataset's first published releases
  (en-15.6.1, jp-15.7.2, kr-15.6.1, tw-15.6.1) instead of an unpublished
  snapshot. The cats and forms are the same game versions as before; the app
  footer now names the release tags, so anyone can download the exact data the
  list was built from and check it. The weekly refresh takes newer releases from
  here on.

### Fixed

- The weekly refresh failed every time bc-dataset published newer releases
  (issue #4): it rebuilt the unit list but left the copied inputs in
  docs/inputs/bc-dataset/ on the old releases, so `make verify` compared the
  new list with the old data and stopped. The refresh now copies the samples,
  the data dictionary and the provenance from the same release zips
  (src/refresh/inputs_copy.py). The earlier `refresh:fetch` failure (issue #2)
  came from bc-dataset's releases not being public yet; they are now.

- Accessibility: text boxes and drop-down menus now have borders with at least
  3:1 contrast in light and dark mode (WCAG 2.1 1.4.11), so they can be found on
  the page by people with low vision; the borders were about 1.5:1.

### Changed (bc-dataset f48d1eb, live game data)

- The unit list was rebuilt from bc-dataset snapshot f48d1eb, whose game
  data is sourced from BCData on fieryhenry's Forgejo: EN, KR and TW 15.6.1
  and JP 15.7.2 (before: 14.7.0, and JP 15.0.0). Units: EN 830 to 874, JP
  837 to 870, KR 830 to 875, TW 830 to 874 (docs/DECISIONS.md D52).
- Form counts now come from the picture book file, bounded by the stat
  file's rows (bc-dataset D-60, D-66), so some units list fewer or more
  forms: EN 714 and JP 202 now have 2; Heracrist (471) has 2 in EN, KR and
  TW and 3 in JP.
- Placeholder unit IDs are left out (bc-dataset D-61): 155 in every
  region, 788 in EN, TW and JP, JP 497 to 500 and 740 to 745. Saved
  entries for them are archived, not deleted.
- The data credit for BCData is in the app footer, README, NOTICE and
  site/data/PROVENANCE.json (D54).

### Fixed (layout, D56)

- A long profile name no longer makes the page scroll sideways on a phone.
  The picker cuts the name short and shows it in full as its title and in
  its options.

### Fixed (saved progress across a data change, D53)

- A ticked form that a new unit list no longer has is named on its unit
  and in the profile's notice, instead of disappearing from the screen.
  It stays saved, as before.
- Importing a backup says which units were archived and which ticked
  forms the list lacks.
- On load, the note for every changed profile is shown, not only the
  last one.
- The `owned.json` export says how many owned archived units it leaves
  out.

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
  snapshot (17e5326 at first, now f48d1eb; to be replaced by tagged releases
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
