Status: STAGE 3 COMPLETE

# Progress: bc-checklist

- Post-audit changes (2026-11-01, 2026-11-05): cross-checked* carried from bc-dataset, unit list rebuilt from bc-dataset 04eb5bc, plus_level decision, NOTICE and claim fixes; listed at the end of docs/AUDIT.md. Then (D49) battlecatsinfo counted as one source with BCU, unit list rebuilt from bc-dataset b584f08, every status single-source. Delta audit of 3c6c89e..b14d04c done on 2026-11-06 (docs/AUDIT.md, top section): changes sound, 10 minor (7 fixed in 4512e51, 1b68d2c, 01c8e90; 3 open), 3 nits; ship verdict unchanged, B1 and B2 still open.
- Stage: 2 (build), complete on 2026-10-23. M1 to M4 done; `make verify` and `make ship-check` pass, also from a fresh clone.
- Stage 3 (audit), complete on 2026-10-30: docs/AUDIT.md. Verdict: do not ship yet; ship after the launch blockers below. 2 blockers (need bc-dataset and a phone), 3 major (1 fixed, 1 fixed in docs with a decision left, 1 open by design), 7 minor (3 fixed). Fixes ee6bf46 to 247fa35, each with a test.
- Next: Andrew's decisions in docs/AUDIT.md ("Needs a human"), then launch steps.
- Final report: docs/STAGE2_REPORT.md. Self-check (not the audit): docs/SELF_CHECK.md.

## Done

- Stage 1 (2026-10-21): GO WITH CHANGES; Andrew accepted all seven defaults (D12).
- M1 (2026-10-22): schemas, validators, golden harness, claims, synthetic fixtures; recheck against bc-dataset inputs and field names aligned (D28 to D36).
- M2 (2026-10-23): src/refresh/build_units.py with gates and src/refresh/field_map.json; site/data/units.json from the bc-dataset snapshot 17e5326 (en, jp, kr, tw), tied to docs/inputs by table hashes (D37, D38); site/app/model.js and store.js with Node tests.
- M3: the site (index.html with CSP, main.js, app.css, sw.js, manifest, icon), src/site_version.py, src/refresh/check_release.py, workflows pages.yml and refresh.yml with SHA-pinned actions; headless Chromium checks.
- M4: README, PRIVACY, FAQ, DATA_MODEL, ACCURACY, HUMAN_VERIFICATION, FIRST_RUN_CHECKLIST, LAUNCH_CHECKLIST, MAINTAINING, SELF_CHECK, STAGE2_REPORT, NOTICE, CHANGELOG, ROADMAP, CONTRIBUTING.
- Decisions D12 to D45 in docs/DECISIONS.md; post-audit D46 to D51.

## Launch blockers (docs/LAUNCH_CHECKLIST.md)

1. Replace the unpublished snapshot with tagged bc-dataset releases (refresh workflow pull request).
2. Phone checks (docs/HUMAN_VERIFICATION.md steps 1 and 2).

## Open (docs/OPEN_QUESTIONS.md)

- Q13 Cat Guide flag and Q14 rarity names from bc-dataset; when they arrive, only src/refresh/field_map.json changes.
- Q15 form count of en unit 714 and jp unit 202; Q4 level caps; Q2 rarity label set; Q12 name search (Andrew).
- Q16 bc-dataset's unfinished audit; a rebuild of the snapshot may be needed.

## Resume prompt

"bc-checklist after the Stage 3 audit: read CLAUDE.md, docs/PROGRESS.md and docs/AUDIT.md. When bc-dataset has tagged releases, run the refresh workflow, check its pull request against docs/FIRST_RUN_CHECKLIST.md, and rerun make verify and make ship-check."
