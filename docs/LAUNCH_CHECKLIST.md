# Launch checklist

What Andrew does by hand when the repo is ready to go public (CLAUDE.md section 6). Draft only: nothing here is posted by an AI session.

## Launch blockers

These must be done before anyone is told about the app.

1. **Replace the snapshot with a tagged bc-dataset release.** `site/data/units.json` is now built from an unpublished bc-dataset snapshot (commit b584f08f476cf88cb5b26d501b28ba4980432a63). Andrew's decision 2 requires a tagged release. Publish bc-dataset's releases for en, jp, kr and tw, then run the `refresh` workflow and merge its pull request after the checks in docs/FIRST_RUN_CHECKLIST.md item 0. The README "Data status" line and the app footer then name the release tags.
2. **Stage 3 audit.** Done on 2026-10-30: docs/AUDIT.md. Verdict: ship after bc-dataset publishes tagged releases (blocker B1) and the phone checks pass (B2). The cross-checked label (M2) was settled after the audit (docs/DECISIONS.md D46, D49: every game fact is now single-source). The changes made after the audit had their own delta audit (docs/AUDIT.md, top section); B1 and B2 still stand.
3. **Phone checks.** docs/HUMAN_VERIFICATION.md steps 1 and 2 pass on at least one Android and one iPhone browser.

## Before creating the repo

1. Search GitHub for `bc-checklist`, `bc-tracker` and `bc-collection`, by name and by description (Stage 1 could not run GitHub repository search; docs/RECON.md section 6). Keep `bc-checklist` unless a Battle Cats repo with that name appears.

## Repo settings

- Description: "Private, offline Battle Cats collection checklist: cats and forms, levels, wishlist, completion stats. Runs in your browser, nothing is uploaded."
- Topics: `battle-cats`, `the-battle-cats`, `nyanko-daisensou`, `ponos`, `collection-tracker`, `checklist`, `pwa`, `offline`, `local-first`.
- Upload `.github/social-preview.png` as the social preview.
- Create the label `wrong-value` (used by the "Report a wrong value" issue form).
- Pages: set the source to "GitHub Actions", then run the `pages` workflow. The app is served at https://asm-21.github.io/bc-checklist/ (the address the README uses).
- Actions: allow GitHub Actions to create pull requests (the `refresh` workflow needs it).

## Before announcing

- Confirm the launch blockers above are done.
- Consider whether to wait until bc-dataset publishes the Cat Guide flag and rarity names (docs/OPEN_QUESTIONS.md Q13, Q14); without them completion counts every listed unit and rarities show as numbers, and the announcement should say so.
- After v1 exists, send a short, friendly note to the maintainer of GeckMan/Battle-Cats-Progress-Tracker, the closest existing tool, with no request attached (Andrew's task, decided 2026-10-22).

## Where to announce

r/battlecats, the community pages of the Battle Cats Wiki on Miraheze, and Battle Cats Discord servers whose rules allow tool posts.

## Draft announcement

I made bc-checklist, a free collection checklist for The Battle Cats. Tick the cats and forms you own, note levels, keep a wishlist and see what you are missing, with a separate profile for each account (EN, JP, KR, TW). It runs in your browser, works offline, and nothing is uploaded: no account, and it never asks for a transfer code. You can export a backup, a CSV, or an owned list for bc-counters. Every value shows how well it has been checked; for now rarities show as numbers and completion counts every listed unit. Unofficial fan project, not affiliated with PONOS. Wrong value? There is a form to report it.
