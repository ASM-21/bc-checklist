Status: STAGE 3 COMPLETE

# Progress: bc-checklist

- Post-audit changes (2026-11-01, 2026-11-05): cross-checked* carried from bc-dataset, unit list rebuilt from bc-dataset 04eb5bc, plus_level decision, NOTICE and claim fixes; listed at the end of docs/AUDIT.md. Then (D49) battlecatsinfo counted as one source with BCU, unit list rebuilt from bc-dataset b584f08, every status single-source. Delta audit of 3c6c89e..b14d04c done on 2026-11-06 (docs/AUDIT.md, top section): changes sound, 10 minor (7 fixed in 4512e51, 1b68d2c, 01c8e90; 3 open), 3 nits; ship verdict unchanged, B1 and B2 still open.
- Post-audit changes after the delta audit (2026-11-19 and 2026-11-20; last audited commit ce4c197), not audited yet, listed at the top of docs/AUDIT.md:
  - bbb10e8 (orchestrator): bc-dataset inputs copied from f48d1eb, live game data (EN, KR, TW 15.6.1; JP 15.7.2).
  - 07f536b: unit list rebuilt from those zips with build_units.py (en 830 to 874 units, jp 837 to 870, kr 830 to 875, tw 830 to 874); service worker VERSION bumped; real fixtures remade (D52, D55).
  - 6fb46f6: saved progress across a data change; four silent spots fixed and tested with a backup made on the old list (D53).
  - 5006179: BCData credit in footer, README, NOTICE and PROVENANCE.json; docs updated for the new data (D54).
  - d5d76bf: these lists (AUDIT.md and this file).
  - f806605: long profile names no longer widen the page at 360 px; Playwright test tests/js/layout.test.js, skipped where Playwright is not installed (D56).
  - The commit that adds the last two rows: unit 673's Japanese name explained in docs/ACCURACY.md, no data change (D57).
  - `make verify` and `make ship-check` pass from a fresh clone.
- Stage: 2 (build), complete on 2026-10-23. M1 to M4 done; `make verify` and `make ship-check` pass, also from a fresh clone.
- Stage 3 (audit), complete on 2026-10-30: docs/AUDIT.md. Verdict: do not ship yet; ship after the launch blockers below. 2 blockers (need bc-dataset and a phone), 3 major (1 fixed, 1 fixed in docs with a decision left, 1 open by design), 7 minor (3 fixed). Fixes ee6bf46 to 247fa35, each with a test.
- Next: a delta audit of the post-audit changes (resume prompt below); then Andrew's decisions in docs/AUDIT.md ("Needs a human") and the launch steps.
- Final report: docs/STAGE2_REPORT.md. Self-check (not the audit): docs/SELF_CHECK.md.

## Done

- Stage 1 (2026-10-21): GO WITH CHANGES; Andrew accepted all seven defaults (D12).
- M1 (2026-10-22): schemas, validators, golden harness, claims, synthetic fixtures; recheck against bc-dataset inputs and field names aligned (D28 to D36).
- M2 (2026-10-23): src/refresh/build_units.py with gates and src/refresh/field_map.json; site/data/units.json from the bc-dataset snapshot 17e5326 (en, jp, kr, tw), tied to docs/inputs by table hashes (D37, D38); site/app/model.js and store.js with Node tests.
- M3: the site (index.html with CSP, main.js, app.css, sw.js, manifest, icon), src/site_version.py, src/refresh/check_release.py, workflows pages.yml and refresh.yml with SHA-pinned actions; headless Chromium checks.
- M4: README, PRIVACY, FAQ, DATA_MODEL, ACCURACY, HUMAN_VERIFICATION, FIRST_RUN_CHECKLIST, LAUNCH_CHECKLIST, MAINTAINING, SELF_CHECK, STAGE2_REPORT, NOTICE, CHANGELOG, ROADMAP, CONTRIBUTING.
- Decisions D12 to D45 in docs/DECISIONS.md; post-audit D46 to D51; after the delta audit D52 to D57.

## Launch blockers (docs/LAUNCH_CHECKLIST.md)

1. Replace the unpublished snapshot with tagged bc-dataset releases (refresh workflow pull request). The data itself is now current (bc-dataset f48d1eb); the tag is still missing, so B1 stays open.
2. Phone checks (docs/HUMAN_VERIFICATION.md steps 1 and 2).

## Open (docs/OPEN_QUESTIONS.md)

- Q13 Cat Guide flag and Q14 rarity names from bc-dataset; when they arrive, only src/refresh/field_map.json changes.
- Q15 closed for this repo by the rebuild (en 714 and jp 202 now 2 forms; still a human check); Heracrist 471 (2 forms in en, kr, tw; 3 in jp) open upstream. Q4 level caps; Q2 rarity label set; Q12 name search (Andrew).
- Q16 bc-dataset's delta audit of its D-54 to D-68 has not run; if it changes the outputs, the inputs are recopied and the list rebuilt. bc-dataset's D-61 (placeholders left out) awaits Andrew there.

## Resume prompt

Delta audit: "bc-checklist, delta audit of the post-audit changes ce4c197..HEAD (bbb10e8, 07f536b, 6fb46f6, 5006179, d5d76bf, f806605 and the commit after it). You did not build these. Read CLAUDE.md, then docs/AUDIT.md (top section: the list and the builder's checks, which are claims to re-check, not results), and read docs/DECISIONS.md D52 to D57 and docs/PROGRESS.md only after your own checks. Re-derive at least 20 seeded random records of site/data/units.json from the dev-only bc-dataset zips named in docs/inputs/bc-dataset/PROVENANCE.json (sha256 there); check the before and after counts and the upstream changes D52 lists (placeholders, form counts, renames); try to break the saved-progress handling with backups made on the old list (fixtures/saves/, tests/js/saves.test.js) in Node and in a browser at 360 px; check that the BCData credit is where the data is shown or shipped; run make verify and make ship-check from a fresh clone. Fix clear defects in place with a test, record findings at the top of docs/AUDIT.md, keep the Status line of docs/PROGRESS.md, and leave B1 and B2 open."

After that: "bc-checklist after the audits: read CLAUDE.md, docs/PROGRESS.md and docs/AUDIT.md. When bc-dataset has tagged releases, run the refresh workflow, check its pull request against docs/FIRST_RUN_CHECKLIST.md, and rerun make verify and make ship-check."
