# Stage 1 report: bc-checklist

Date: 2026-10-21. Recon only; no product code. Details and citations: docs/RECON.md. Questions: docs/OPEN_QUESTIONS.md. Choices: docs/DECISIONS.md.

## Verdict

GO WITH CHANGES.

- Deciding condition: "godfat's owned-cats code format cannot be verified from source: omit that interop and say so." The battle-cats-rolls source on gitlab.com was blocked in this sandbox, so the format was not read. Interop is out of v1.
- First NO-GO condition (unit list with forms, rarity and level caps) is not triggered: BCData's GitHub mirror provides all four, and three independent implementations agree on the columns. But the mirror is frozen at EN 14.7.0 and JP 15.0.0 (last data commit 2025-11-06), and bc-dataset has no output yet. So the change is: Stage 2 may build M1 (schemas, harness, app shell) now, but `site/data/units.json` must come from a tagged bc-dataset release. Do not ship the mirror's list.
- Second NO-GO condition (a maintained tool already does this) is not triggered. The closest tool, GeckMan's Battle Cats Progress Tracker, is active but hosted, account-based, single-profile and unlicensed. No local-first, offline, multi-profile tracker with documented export was found.

Source counts (frozen mirror, derived): EN 14.7.0 lists 830 unit IDs, of which 708 are flagged as shown in the Cat Guide, with 1,817 forms among them. JP 15.0.0 lists 837 unit IDs, 796 in the Cat Guide, 2,010 forms. Rarity names are sourced from the game's own text file `localizable.tsv` in BCData (EN only), with the code-to-name mapping from one implementation.

## Evidence table

| Upstream fact | Source | Result | Status |
|---|---|---|---|
| Unit list exists in BCData (unitbuy.csv, one row per unit ID) | BCData mirror ce139aa; BCU, tbcml, bcplanner | 830 rows EN 14.7.0; 837 JP 15.0.0 | cross-checked (layout); data stale |
| Mirror freshness | BCData mirror latest.txt and README | EN 14.7.0, JP 15.0.0, KR 14.7.0, TW 14.7.0; frozen 2026-06-18 | single-source (S1) |
| Rarity is unitbuy col 13 | BCU PackData.java, tbcml cats.py, bcplanner parsers.ts | all three agree | cross-checked |
| Rarity codes 0 to 5 | unitbuy col 13 values | 0..5 present | cross-checked (BCU RARITY_TOT = 6 agrees) |
| Rarity English names | BCData localizable.tsv lines 227 to 232 and 521 to 526 | two label sets that differ for codes 4 and 5 | single-source (strings); mapping single-source (bcplanner) |
| Rarity names JP, KR, TW | none read | not checked | unverified |
| Form count is picture book col 2 | tbcml, bcplanner | agree | cross-checked |
| Form names: Unit_Explanation{id+1}_{lang}.csv, line per form | tbcml, bcplanner, GeckMan | agree | cross-checked |
| "Shown in Cat Guide" is picture book col 0 | tbcml | one source | single-source |
| "Not obtainable" is unitbuy col 57 = -1 | tbcml | one source | single-source |
| Base max level is unitbuy col 50 | BCU, tbcml, bcplanner | agree | cross-checked (column); reachability of cap unverified |
| Plus max level is unitbuy col 51 | BCU, tbcml, bcplanner | agree | cross-checked (column) |
| Col 49 = base max without catseyes | tbcml | one source | single-source |
| godfat owned-cats code format | battle-cats-rolls source | not readable (gitlab.com blocked) | unverified |
| godfat licence Apache-2.0 | GitLab page via WebFetch | lead only | unverified |
| Live BCData (Forgejo) state | WebFetch | lead: new layout, last commit 2026-09-22, no licence | unverified |
| Current versions (global 15.6, JP 15.7) | none reachable | leads: EN 15.6.1 (third-party README) | unverified |
| Fandom wiki stale | WebFetch of Fandom main page | lead: lists 13.5 as current | unverified |
| Miraheze wiki as canonical | not reachable (proxy 403, WebFetch error) | not checked | unverified |

No item is `verified-in-game`; that needs a human (Stage 2 HUMAN_VERIFICATION.md).

## What failed or is unverified

- Blocked for shell and git (proxy CONNECT 403, 2026-10-19): gitlab.com, codeberg.org, git.battlecatsmodding.org, battlecats.miraheze.org, battle-cats.fandom.com, bc.godfat.org. GitHub web pages answered 403 from the session gateway; GitHub repository search was unavailable.
- WebFetch could not open Miraheze or Codeberg pages, and was refused on GitLab raw files (robots).
- Not verified: godfat code format; current game versions; which unit set the Cat Guide counts; the right rarity label set; non-English labels; whether level caps in cols 50 and 51 are reachable today; BCData and PONOS terms.
- Must be rechecked once bc-dataset outputs are copied into docs/inputs/bc-dataset/: unit counts per region; form counts and form names; rarity codes and the rarity name table; level caps (cols 49 to 51); the obtainable and Cat Guide flags; `unit_id` and `form` ID scheme against row-index IDs used here; the column registry against every column meaning in RECON.md section 3.2; current game version per region; and D11 (list spec versus input differences).

## Proposed scope changes

1. Drop godfat code import and export from v1 (D6). Mention it in the FAQ as not supported and why.
2. Units data only from a tagged bc-dataset release (D8). Stage 2 M2 and M3 data steps wait for it.
3. Level and plus-level stay optional with soft, labeled caps (D7). If bc-dataset does not publish caps, keep free entry with no cap check.
4. Default completion denominator is the Cat Guide set, with a labeled toggle (D10, Q1).
5. Show rarity labels from the dataset's names table with their status; if Q2 is unresolved at launch, show the rarity code's label set used and its status in the UI.
6. The bc-counters `owned.json` contract needs Andrew's confirmation or bc-counters inputs before M1 freezes `schemas/owned.schema.json` (Q9).

## Licence and terms findings

- BCData: no licence file at the mirror commit; lead says none on Forgejo either. Data is PONOS game data; the suite only uses derived facts (names, IDs, codes, counts), no art and no dumps.
- Battle Cats Ultimate common library: no licence file. Read only.
- tbcml and BCSFE-Python: GPL-3.0. Read only (BCSFE only README and licence).
- bcplanner, GeckMan tracker: no licence. Read only.
- battle-cats-gacha-explorer: Unlicense. Read only; no code reused.
- godfat battle-cats-rolls: Apache-2.0 per a summarized page; unverified; not used in v1.
- PONOS terms and Miraheze licence: not checked here.
- Nothing found suggests the planned use is disallowed. NOTICE in Stage 2 must list BCData as "licence: none found".

## Name collision result

GitHub repository search was not available here, so the required search by name and description was not run. Partial checks on 2026-10-21: no public repo at ASM-21/bc-checklist, ASM-21/bc-tracker or ASM-21/bc-collection (git ls-remote), and a web search found no repo with those names. Andrew should run the GitHub search before creating the repo. No rename proposed.

## Decisions I need from Andrew

1. Accept GO WITH CHANGES and omit godfat interop from v1? Recommended default: yes.
2. Wait for a tagged bc-dataset release before any real units.json, allowing only M1 to start now? Recommended default: yes.
3. Completion denominator: Cat Guide units, all obtainable units, or every row? Recommended default: Cat Guide units, with a toggle.
4. Keep optional level fields with soft caps? Recommended default: yes, warn only.
5. Define `owned.json` here (bc-checklist owns the schema) or wait for bc-counters? Recommended default: bc-checklist defines a minimal schema (`schema_version`, `region`, `game_version`, list of `unit_id` with `form` and optional `level`), and bc-counters adopts it.
6. Contact GeckMan's tracker maintainer before launch? Recommended default: yes, a short friendly note after v1 exists, no request.
7. Run the GitHub name search yourself before creating the repo? Recommended default: yes; keep `bc-checklist` unless a Battle Cats repo with that name appears.

## Stage 2 estimate

- M1 contracts (profile, owned and units schemas; migrations harness; golden loader; Node test runner setup; empty-but-valid site data): 1 session. Can start now.
- M2 core (list, filters, virtual scroll, per-unit state, completion stats, profiles, export and import, CSV, storage durability): 1 to 2 sessions. Needs a real units.json from bc-dataset for honest fixtures.
- M3 delivery (PWA and service worker update flow, refresh workflow opening PRs from bc-dataset releases, Pages workflow, CSP and external-URL test): 1 session.
- M4 docs and handoff (README, PRIVACY, DATA_MODEL, FAQ, ACCURACY, HUMAN_VERIFICATION with phone checks, checklists, 5-record self-check): 1 session.
- Total: 4 to 5 sessions, gated after M1 on the bc-dataset release.
