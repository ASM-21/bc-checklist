# SPEC: bc-checklist

Repo name: `bc-checklist`. Alternates if there is a name collision: `bc-tracker`, `bc-collection`.
Repo description (apply later): "Private, offline Battle Cats collection checklist: cats and forms, levels, wishlist, completion stats. Runs in your browser, nothing is uploaded."
Extra topics: `collection-tracker`, `checklist`, `pwa`, `offline`, `local-first`.

Read the sections "Stage 1 stop conditions" and "Inputs from sibling repos" at the end of this file before starting Stage 1. This file is saved as docs/SPEC.md in the repo.

## 1. What this is and who it is for

A static web app (installable, works offline) where a player ticks which cats and forms they own, optionally records levels, keeps a wishlist and notes, and sees what is missing and how complete the collection is. All data stays in the browser. It exports and imports a documented JSON file, and exports CSV for spreadsheets. It also provides the owned-units input for bc-counters. Audiences: collectors and completionists, players deciding what to chase next, bc-counters users.

## 2. Why it is worth building, and the honest caveat

- godfat's Battle Cats Rolls supports an owned-cats code (a radix-62 bitmask, per research; verify), which shows that collection state is useful. No dedicated local-first tracker was found in the research, but a search on 18 Oct 2026 turned up GeckMan/Battle-Cats-Progress-Tracker and thasmin/bcplanner (see docs/inputs/RECON_SEEDS.md); compare them in Stage 1.
- Demand evidence is weak to moderate: no specific community request was retrieved. Keep v1 small and cheap to maintain. Do not add features beyond section 4.

## 3. Upstream facts to verify in Stage 1

- Unit list source: bc-dataset's `units`, `unit_forms` and `names` tables, or the BCData raw files via the GitHub mirror if bc-dataset does not exist yet. Record unit count, form counts and form names, rarity values and their names, and max levels, each with a source.
- godfat's owned-cats code: read the Battle Cats Rolls source (gitlab.com/godfat/battle-cats-rolls, Apache-2.0 per research). Record the exact encoding and what it covers. Implement import and export for it ONLY if the format is verified and documented; otherwise omit it and say so. Do not reverse-engineer from the live site by guesswork.
- Rarity names, form names and level caps are game facts: source them (A1). Do not hard-code from memory.

## 4. v1 scope

1. Unit list with search, filters (rarity, owned, missing, wishlist) and fast scrolling for several hundred rows (pagination or simple virtual scrolling, no framework).
2. Per unit: owned, forms unlocked, level and plus-level (optional), wishlist flag, short note.
3. Completion stats: overall and by rarity, with "what is missing" view. Bulk actions (mark all of a rarity, clear).
4. Multiple profiles (for example EN and JP accounts), region-aware lists.
5. Export and import JSON (`schemas/profile.schema.json`, `schema_version`, migrations), export CSV, and `owned.json` in the exact format bc-counters expects (`schemas/owned.schema.json`).
6. Installable PWA with a service worker, offline after first load, with a clear update mechanism that never discards user data.
7. Data refresh workflow: when bc-dataset publishes a new version, a workflow opens a pull request updating `site/data/units.json` and its PROVENANCE.json. New units appear as unowned. Removed or renamed units are kept in saved profiles as "archived", never deleted.

Later (v1.1 and v1.2, not now): talents, treasures by chapter, stage clears. Stretch: optional icon pack imported by the player from their own device and stored locally only (do not build in v1; PONOS art must never be hosted, CLAUDE.md section 3).

## 5. Privacy and safety (enforced by tests)

- No runtime network calls except same-origin static files. Add a Content-Security-Policy meta tag that blocks third-party requests, and a test that scans the built site for external URLs.
- No analytics, trackers, fonts or scripts from other hosts.
- A visible, plain warning in the README and the UI: "This tool never asks for your transfer code or confirmation code. Never enter them anywhere."
- docs/PRIVACY.md in plain words: data lives in this browser; clearing site data deletes it; export a backup.
- Storage durability: use IndexedDB with a localStorage fallback inside try/catch; request persistent storage where supported; show a gentle backup reminder after meaningful edits; never silently drop data on a failed write or a bad import (show a readable error and keep the old data).

## 6. UX standard

- Mobile first: large touch targets, one-handed use, no horizontal scroll, keyboard accessible, readable contrast, light and dark via prefers-color-scheme, `lang` set, labels on every control.
- No images of game art. Rows show name, unit ID and form chips. Rarity colors are defined in CSS and are not copied from the game.
- Plain language everywhere. Empty states explain what to do next. Import errors say what is wrong and where.
- Every number on screen (counts, percentages) is computed from the loaded data, and the data version is shown in the footer.

## 7. Docs to write

README (the order in CLAUDE.md section 5; first section is a three-step "start in 30 seconds" and the safety warning), docs/PRIVACY.md, docs/DATA_MODEL.md (profile and owned schemas with examples), docs/FAQ.md ("why no icons", "how do I back up", "does this connect to my account" with a plain no, "how do I move between devices"), docs/MAINTAINING.md.

## 8. Edge cases that need tests

Dataset update that adds, renames or removes units; profile from an older schema version (migration); importing a file with unknown fields, missing fields or wrong types; two tabs open at once; storage unavailable or full; a unit with a different form count between regions; a profile for a region whose list differs; very long notes; service worker updating while the app is open.

## 9. Accuracy plan specific to this tool

Adversarial audit items below are run in Stage 3 by a fresh session. Stage 2 runs only the 5-record self-check from CLAUDE.md section 9.

- Accuracy here means list correctness and data safety. Tests: unit and form counts equal the dataset's; IDs stable across dataset versions; export then import round-trips exactly; migrations are lossless; owned.json validates against its schema; no external URLs in the build; completion stats recomputed independently in the test and compared.
- Human verification items: compare the unit count and a sample of 20 names and rarities against the in-game cat guide or the Miraheze wiki; install the PWA on a phone and verify offline use; export, clear site data, import, and confirm nothing is lost; if godfat code interop was implemented, round-trip a real code from the live site.
- Adversarial audit: simulate a dataset update that renames a unit and removes another and show saved profiles survive intact; fuzz the importer with malformed files; list every place where a rarity, form name or level cap rests on one source.

## 10. Repo layout

`site/` (index.html, app modules, service worker, manifest, `data/units.json`, PROVENANCE.json), `src/refresh/` (the Python script that builds units.json from dataset tables), `schemas/`, `fixtures/`, `tests/` (Python for data, plus plain JS tests runnable with Node's built-in test runner, no heavy tooling), `docs/`, `.github/workflows/{ci.yml, refresh.yml, pages.yml, keepalive.yml}`.

## 11. Acceptance criteria

1. `make verify` passes from a fresh clone.
2. The built site makes no requests to other origins (test enforced) and works offline after first load.
3. Export, import and migration round-trip losslessly under test.
4. `owned.json` matches its published schema and is documented for bc-counters.
5. Every number in the README comes from `make claims`.
6. Rarity names, form names and level caps are sourced, with statuses in ACCURACY.md.
7. The final report lists the human checks needed on a real phone.

## Stage 1 stop conditions

NO-GO if any of these holds after you have actually tried:
- A unit list with forms, rarity and level caps cannot be sourced from bc-dataset output in docs/inputs/ or from BCData. If bc-dataset has not produced a real unit list yet, recommend waiting rather than building on a guess.
- An existing maintained tracker already covers local-first, offline, multi-profile collection tracking with export, and this tool has no clear differentiator. Recommend contributing to it or narrowing the scope.

GO WITH CHANGES if:
- godfat's owned-cats code format cannot be verified from source: omit that interop and say so.
- Level caps cannot be sourced: ship ownership and forms without level fields.

Also report how many units and forms the source lists, and how rarity names are sourced.

## Inputs from sibling repos

Copy from the finished bc-dataset into `docs/inputs/bc-dataset/`: docs/ID_SCHEME.md, the real `units`, `unit_forms` and `names` tables or a release link with hashes, registry/columns.yml. The unit list in the app is built from these.
