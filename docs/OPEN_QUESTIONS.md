# Open questions

Opened in Stage 1 (2026-10-21). Each item says who or what can close it. Evidence is in docs/RECON.md.

| # | Question | Why it matters | Current state | Closed by |
|---|---|---|---|---|
| Q1 | Which units belong in the checklist: every unitbuy row, only "obtainable" rows (col 57 != -1), or only rows shown in the Cat Guide (picture book col 0 = 1)? | Sets the denominator of every completion percentage. EN 14.7.0 mirror: 830 / 726 / 708. | Product choice closed 2026-10-22 by Andrew: Cat Guide units by default, with a labeled toggle to all units (D12, D13). Still open: the flag's meaning is single-source (tbcml). | bc-dataset's column registry, plus a human comparing the in-game Cat Guide count. |
| Q2 | Which English rarity labels match what players see: `rarity_name_1..6` (Normal ... Uber Rare, Legend Rare) or `picBook_Rarity0..5` (... Uber Super Rare, Legendary)? And is the code-to-label mapping code r -> rarity_name_{r+1}? | Rarity names are shown on every row and filter. | Strings are S1 (BCData localizable.tsv, EN 14.7.0). Mapping single-source (bcplanner). | Human check in game or on the Miraheze wiki; bc-dataset `names` table. |
| Q3 | Japanese (and kr, tw) rarity labels and form names. | Region-aware profiles. | Not read. | bc-dataset `names` table. |
| Q4 | Are unitbuy cols 50 and 51 the level caps a player can reach today, and what is col 49? | Level field validation. | Cols 50 and 51 cross-checked as base max and plus max (BCU, tbcml, bcplanner). Col 49 single-source. | bc-dataset registry; human check of 3 units. |
| Q5 | Exact meaning of the last two unitbuy columns (egg form IDs) and how egg units' forms should be counted. | Form chips for a small set of units. | BCU and tbcml both relate them to eggs; detail unverified. | bc-dataset registry. |
| Q6 | godfat's owned-cats code format. | Optional interop. | Source not readable here (gitlab.com blocked; WebFetch could not open files). | A session with gitlab.com access reading the battle-cats-rolls source at a pinned commit. |
| Q7 | Current game versions per region. | Data version in the footer; staleness warnings. | Unverified. Leads: EN 15.6.1 (gacha-explorer README), Forgejo last commit 2026-09-22 (WebFetch). Mirror frozen at EN 14.7.0, JP 15.0.0. | bc-dataset release metadata. |
| Q8 | Licence or terms covering BCData and PONOS game data facts. | Allowed use. | No BCData licence found; PONOS terms not fetched. | Andrew's judgment; optionally a question to fieryhenry. |
| Q9 | The exact `owned.json` shape bc-counters will read. | v1 scope item 5 and acceptance criterion 4. | Closed 2026-10-22: Andrew decided bc-checklist defines a minimal schema and bc-counters adopts it. Defined in M1 as schemas/owned.schema.json (D15, D16; docs/DATA_MODEL.md). | Closed. |
| Q10 | Live BCData layout on Forgejo (`game_data/`, `metadata.json`) versus the mirror's `<version><region>/` folders. | How bc-dataset (and any fallback here) finds files. | Lead only (WebFetch). | bc-dataset Stage 1. |
| Q11 | Is the Fandom wiki stale? | CLAUDE.md section 1 claim. | Lead: Fandom main page lists 13.5 as current version. Miraheze not reachable here. | A session with access to both wikis. |
| Q12 | Full GitHub name-collision search for bc-checklist, bc-tracker, bc-collection, by name and description. | Findability. | Repository search unavailable here; partial checks found nothing. | Andrew, using GitHub search before creating the repo. |
