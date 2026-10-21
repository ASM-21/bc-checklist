# Decisions

Format: ID, date, decision, reason. Stage 1 decisions are conservative defaults taken without asking (CLAUDE.md section 0). Andrew can overturn any of them.

| ID | Date | Decision | Reason |
|---|---|---|---|
| D1 | 2026-10-19 | Did not read the bc-events or bc-dataset folders, or their specs in the project docs. Built no stand-in for bc-dataset output. | Orchestrator instruction; CLAUDE.md section 8 says sibling inputs come only from finished repos. |
| D2 | 2026-10-19 | Used the BCData GitHub mirror (commit ce139aa) as the recon source for unit facts, and recorded its staleness (EN 14.7.0, JP 15.0.0, frozen 2026-06-18). | Spec stop condition allows BCData; A10 allows a mirror when live hosts are blocked (Forgejo and Codeberg were blocked). |
| D3 | 2026-10-19 | Clones and extracted files kept in the session scratchpad. No upstream data or counting script committed. | CLAUDE.md section 3 (no raw dumps) and Stage 1 "no product code". |
| D4 | 2026-10-19 | Read BCU, tbcml, bcplanner and GeckMan's tracker for column meanings only. No code copied. | No licence (BCU, bcplanner, GeckMan) or GPL-3.0 (tbcml); CLAUDE.md section 3. |
| D5 | 2026-10-19 | Read only the README and LICENSE of BCSFE-Python. | It is a save editor, a lane the suite avoids; it was not needed for any fact. |
| D6 | 2026-10-21 | godfat owned-cats code interop is out of v1. | Format could not be verified from source (spec GO WITH CHANGES condition). Revisit only after a session reads the source at a pinned commit. |
| D7 | 2026-10-21 | Keep optional level and plus-level fields in v1. Use unitbuy cols 50 and 51 as soft caps (warn, never block or clamp), labeled with their status. | Cols 50 and 51 are cross-checked by three implementations; whether they are the real reachable caps is not verified. Soft caps avoid rejecting a correct player entry. If Stage 2 finds bc-dataset does not publish caps, drop level validation and keep free entry. |
| D8 | 2026-10-21 | Recommend that Stage 2 builds `site/data/units.json` only from a tagged bc-dataset release, never from the frozen mirror. The mirror may be used only for a small, licence-labeled real fixture if bc-dataset is late. | The mirror lacks about a year of units; shipping it would show players a wrong list. Spec: "recommend waiting rather than building on a guess". |
| D9 | 2026-10-21 | Recommend telling the maintainer of GeckMan/Battle-Cats-Progress-Tracker about bc-checklist before launch, and listing it, bcplanner and battle-cats-gacha-explorer under related tools. | Closest active tool; different model (hosted accounts versus local-first). Coordination over competition (CLAUDE.md section 0). |
| D10 | 2026-10-21 | Default unit set for completion stats: undecided, listed as Q1. Proposed default for Stage 2: Cat Guide rows (picture book col 0 = 1), with a toggle to show the rest as "not in Cat Guide". | Cat Guide is what players compare against in game; the flag is single-source, so it must be labeled. |
| D11 | 2026-10-21 | Spec vs. sibling inputs: no differences can be listed yet because docs/inputs/bc-dataset/ is empty. | CLAUDE.md section 8 requires this list once inputs exist; to be done when they arrive. |
