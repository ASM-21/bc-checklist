Status: STAGE 1 COMPLETE

# Progress: bc-checklist

- Stage: 1 (recon), complete on 2026-10-21. Started 2026-10-19; paused by a usage limit and resumed 2026-10-21.
- Milestone: none (Stage 2 not started).
- Verdict: GO WITH CHANGES. See docs/STAGE1_REPORT.md.

## Done

- docs/RECON.md: reachability tests, BCData mirror facts and counts, column meanings from BCU, tbcml and bcplanner, licence evidence, existing-tool comparison, partial name check.
- docs/OPEN_QUESTIONS.md (Q1 to Q12), docs/DECISIONS.md (D1 to D11), docs/STAGE1_REPORT.md.

## Next

- Andrew answers the seven decisions in docs/STAGE1_REPORT.md.
- When bc-dataset publishes a release, copy its ID_SCHEME.md, units, unit_forms, names tables (or release link with hashes) and registry/columns.yml into docs/inputs/bc-dataset/, then recheck the items listed in STAGE1_REPORT.md under "What failed or is unverified".
- The orchestrator merges bc-template files in.

## Blockers

- bc-dataset has no output yet (needed for real units.json, M2 onward).
- Hosts blocked in the Stage 1 sandbox: gitlab.com, codeberg.org, git.battlecatsmodding.org, battlecats.miraheze.org, battle-cats.fandom.com, bc.godfat.org. GitHub repository search unavailable.

## Resume prompt

"Read CLAUDE.md, docs/SPEC.md, docs/PROGRESS.md, docs/STAGE1_REPORT.md and docs/DECISIONS.md. Andrew's decisions are: <answers>. Run Stage 2, milestone M1 only, unless docs/inputs/bc-dataset/ now holds a tagged release, in which case first recheck the Stage 1 items listed in STAGE1_REPORT.md."
