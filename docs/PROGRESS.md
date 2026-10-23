Status: STAGE 2 COMPLETE

# Progress: bc-checklist

- Stage: 2 (build), complete on 2026-10-23. M1 to M4 done; `make verify` and `make ship-check` pass, also from a fresh clone.
- Next: Stage 3, the independent audit, by a fresh session. It has not been run.
- Final report: docs/STAGE2_REPORT.md. Self-check (not the audit): docs/SELF_CHECK.md.

## Done

- Stage 1 (2026-10-21): GO WITH CHANGES; Andrew accepted all seven defaults (D12).
- M1 (2026-10-22): schemas, validators, golden harness, claims, synthetic fixtures; recheck against bc-dataset inputs and field names aligned (D28 to D36).
- M2 (2026-10-23): src/refresh/build_units.py with gates and src/refresh/field_map.json; site/data/units.json from the bc-dataset snapshot 17e5326 (en, jp, kr, tw), tied to docs/inputs by table hashes (D37, D38); site/app/model.js and store.js with Node tests.
- M3: the site (index.html with CSP, main.js, app.css, sw.js, manifest, icon), src/site_version.py, src/refresh/check_release.py, workflows pages.yml and refresh.yml with SHA-pinned actions; headless Chromium checks.
- M4: README, PRIVACY, FAQ, DATA_MODEL, ACCURACY, HUMAN_VERIFICATION, FIRST_RUN_CHECKLIST, LAUNCH_CHECKLIST, MAINTAINING, SELF_CHECK, STAGE2_REPORT, NOTICE, CHANGELOG, ROADMAP, CONTRIBUTING.
- Decisions D12 to D45 in docs/DECISIONS.md.

## Launch blockers (docs/LAUNCH_CHECKLIST.md)

1. Replace the unpublished snapshot with tagged bc-dataset releases (refresh workflow pull request).
2. Stage 3 audit.
3. Phone checks (docs/HUMAN_VERIFICATION.md steps 1 and 2).

## Open (docs/OPEN_QUESTIONS.md)

- Q13 Cat Guide flag and Q14 rarity names from bc-dataset; when they arrive, only src/refresh/field_map.json changes.
- Q15 form count of en unit 714 and jp unit 202; Q4 level caps; Q2 rarity label set; Q12 name search (Andrew).
- Q16 bc-dataset's unfinished audit; a rebuild of the snapshot may be needed.

## Resume prompt

"Stage 3 audit of bc-checklist: read CLAUDE.md, docs/SPEC.md, docs/PROGRESS.md and docs/STAGE2_REPORT.md, then audit as CLAUDE.md section 0 and A12 describe, writing docs/AUDIT.md."
