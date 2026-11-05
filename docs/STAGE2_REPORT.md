# Stage 2 report: bc-checklist

Date: 2026-10-23. Final report in the form of CLAUDE.md section 10. The audit has not been run.

1. **Built.** A private, offline Battle Cats collection checklist (site/): profiles per account and region (EN, JP, KR, TW), owned and form ticks, levels, wishlist, notes, completion by rarity code, bulk actions, backup import and export, CSV and owned.json for bc-counters. Installable, works offline, no request to any other site. A gated builder makes the unit list from bc-dataset; weekly refresh and Pages workflows. One command: `make verify`.
2. **Status counts (game facts), as of Stage 2:** verified-in-game 0, cross-checked 6, single-source 2, unverified 2. After the audit these were relabeled (D46, then D49: all single-source); current counts are in docs/ACCURACY.md.
3. **Not verified, and why.** Rarity names and the Cat Guide flag: bc-dataset publishes neither, so both are hidden; completion counts every listed unit. The list is an unpublished snapshot from old game versions (en, kr, tw 14.7.0; jp 15.0.0). Nothing was checked in game (no game access). Phone install and real-device storage are untested; headless Chromium checks passed (docs/SELF_CHECK.md).
4. **Top human tasks.** (1) Publish tagged bc-dataset releases and merge the refresh pull request (launch blocker). (2) Phone backup round trip and offline install (docs/HUMAN_VERIFICATION.md steps 1, 2). (3) Ask bc-dataset for the Cat Guide flag and rarity names (Q13, Q14). (4) Spot-check 20 units in game (step 3). (5) Turn on Pages and Actions pull requests (docs/FIRST_RUN_CHECKLIST.md).
5. **Decisions for Andrew.** Launch with completion over all listed units and numeric rarities, or wait for Q13 and Q14. Keep the optional plus_level in owned.json (D16; decided yes on 2026-10-23, D47).
6. **Name collision.** GitHub repository search was unavailable here; partial checks found no clash. Andrew's search is still owed.
7. **Audit.** Not run. The 5-record self-check (5 of 5 match) is not the audit.

Spec acceptance criteria: 1 to 5 and 7 met; 6 met for form names and level caps, not met for rarity names (no source in bc-dataset, D30).
