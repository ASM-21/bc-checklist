# Stage 3 audit: bc-checklist

Audit run by a fresh Claude session that did not build the repo, on 2026-10-23 and 2026-10-29 to 2026-10-30 (UTC), in a cloud sandbox behind an egress proxy. Audited commit: c119fcd (end of Stage 2). Fixes are commits ee6bf46 to 247fa35 plus the commit that adds this file. Builder claims were treated as unverified; docs/DECISIONS.md and docs/PROGRESS.md were read only at step 6.

## Summary

Verdict: **do not ship yet; ship after the listed fixes and the two human items below.** The code and the data plumbing hold up: every re-derived record matches the raw game files, round trips are lossless, the importer survived fuzzing, and the site makes no requests to other origins. What blocks launch is outside this repo's code: the unit list is an unpublished bc-dataset snapshot built from a BCData mirror frozen at EN 14.7.0 and JP 15.0.0, so about a year of cats is missing, and nothing has been tried on a real phone.

Counts by severity: blocker 2 (both need a human or bc-dataset; not fixable here), major 3 (1 fixed, 1 fixed in docs with a decision left to Andrew, 1 open), minor 7 (3 fixed, 4 open).

Top risks:

1. Stale list. Players on today's game will see a list missing every unit added after EN 14.7.0 / JP 15.0.0. The README says so at the top, but the product is not useful to current players until a tagged bc-dataset release from current data is vendored.
2. "Cross-checked" is weaker than it sounds. All values come from one upstream copy (BCData mirror ce139aa); the label means two community implementations agree on column meanings. Now scoped in README and ACCURACY; relabeling is Andrew's call.
3. Completion denominator. Completion counts all 830 EN units, while the Cat Guide shows 708 (picture book flag, single-source). A player's percentage will not match the game. Documented on screen and in the README.

Needs a human: tagged bc-dataset release (blocker 1); phone checks (blocker 2, docs/HUMAN_VERIFICATION.md steps 1 and 2); the cross-checked relabel decision (major 2); GitHub name-collision search (docs/LAUNCH_CHECKLIST.md).

## 1. Fresh clone: make verify and make ship-check

Clone of c119fcd into the session scratchpad, then `make verify` and `make ship-check`.

| Command | Result |
|---|---|
| `make verify` | pass. ruff clean; pytest 290 passed, 2 skipped (both in tests/tools/test_ship_check.py, "runs only in bc-template itself"); node --test 76 pass; schemas ok (6 schemas, 21 data files, warning "tests/golden/*.json matches no files"); data dictionary current; claims ok (29 markers, 6 caveats); examples ok (5 commands); site offline check ok; social preview ok. |
| `make ship-check` | pass ("ready to ship"). |

Re-run after the fixes, from a fresh clone of the final commit: see section 10.

## 2. Acceptance criteria (docs/SPEC.md section 11)

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | `make verify` passes from a fresh clone | met | section 1 and section 10 |
| 2 | No requests to other origins (test enforced); works offline after first load | met in headless Chromium; not on a real phone | tests/test_site.py (CSP, code scan), tools/site_offline_check.py; Playwright at 360x740: 40 requests, 0 to other origins, service worker in control, offline reload shows saved data |
| 3 | Export, import and migration round-trip losslessly under test | met | tests/js/model.test.js and migrate.test.js; audit script: backup export, clear site data, import in the browser gave identical stats; Node round trip byte-equal; migration chain is empty at 1.0.0 (only a SYNTHETIC chain is tested) |
| 4 | owned.json matches its schema and is documented for bc-counters | met after fix 76bf306 | browser export validated with jsonschema against schemas/owned.schema.json; docs/DATA_MODEL.md "owned.json for bc-counters". Before the fix, an export could hold forms the list does not have (major 1) |
| 5 | Every number in the README comes from `make claims` | met | `tools/claims.py --lint-numbers`: README's only loose numbers are "30" (heading), "3" (seconds in the example) and "2.0" (licence name) |
| 6 | Rarity names, form names, level caps sourced, with statuses | partly met | form names and caps sourced (bc-dataset, cross-checked label, see major 2); rarity names unsourced in bc-dataset, hidden and labeled unverified (D30 says so) |
| 7 | Final report lists the human checks needed on a real phone | met | docs/STAGE2_REPORT.md item 4, docs/HUMAN_VERIFICATION.md steps 1 and 2 |

Spec section 8 edge cases, checked by the audit beyond the builder's tests: dataset update that renames one unit, removes another and drops a form (script below: removed unit archived with all fields kept, renamed unit's `last_seen_name` updated, unit restored intact when it returns; dropped form exposed major 1); unknown, missing and wrong-type fields (fuzz below); two tabs and full storage (tests/js/store.test.js, read, not re-run beyond `node --test`).

## 3. Twenty records re-derived from raw sources

Raw source: the BCData GitHub mirror at ce139aac2d644ecca895e90fc1151f8f1729ae74, the commit docs/RECON.md and site/data/PROVENANCE.json name as the origin of bc-dataset 17e5326. Sparse clone in the session scratchpad (nothing committed). Files: `<ver><region>/DataLocal/unitbuy.csv` (row = unit_id; index 13 rarity, 50 max level, 51 max plus level), `DataLocal/unitNNN.csv` (NNN = unit_id + 1), `resLocal/Unit_Explanation{unit_id+1}_{lang}.csv` (line k = form k, first field = name; separator `|` for en, kr, tw and `,` for ja).

Sampling: Python `random.Random(20261029).sample` of 20 (region, unit_id) pairs over all four regions of site/data/units.json. Seed **20261029**.

| Region | unit_id | rarity raw / json | max level | plus level | forms (json) | names raw vs json | Result |
|---|---|---|---|---|---|---|---|
| en | 356 | 1 / 1 | 50 / 50 | 0 / 0 | 2 | all raw names empty; json null | match |
| en | 603 | 3 / 3 | 50 / 50 | 70 / 70 | 2 | Tatewaki Kuno (Gi), Tatewaki Kuno (third line repeats) | match |
| en | 741 | 4 / 4 | 60 / 60 | 70 / 70 | 2 | Voluptuous Peony - Daji, Daji & Cat (third repeats) | match |
| jp | 94 | 3 / 3 | 50 / 50 | 0 / 0 | 3 | 3 of 3 equal | match |
| jp | 241 | 4 / 4 | 60 / 60 | 70 / 70 | 3 | 3 of 3 equal | match |
| jp | 281 | 2 / 2 | 50 / 50 | 0 / 0 | 2 | 2 equal, third repeats | match |
| jp | 331 | 4 / 4 | 60 / 60 | 70 / 70 | 3 | 3 of 3 equal | match |
| jp | 599 | 4 / 4 | 60 / 60 | 70 / 70 | 2 | 2 equal, third repeats | match |
| kr | 68 | 3 / 3 | 50 / 50 | 70 / 70 | 3 | 3 of 3 equal | match |
| kr | 70 | 2 / 2 | 50 / 50 | 0 / 0 | 3 | 3 of 3 equal | match |
| kr | 146 | 2 / 2 | 50 / 50 | 80 / 80 | 3 | 3 of 3 equal | match |
| kr | 210 | 1 / 1 | 50 / 50 | 60 / 60 | 3 | 3 of 3 equal | match |
| kr | 217 | 2 / 2 | 50 / 50 | 80 / 80 | 2 | 2 equal, third repeats | match |
| kr | 518 | 2 / 2 | 50 / 50 | 0 / 0 | 2 | 2 equal, third repeats | match |
| tw | 119 | 4 / 4 | 60 / 60 | 70 / 70 | 3 | 3 of 3 equal | match |
| tw | 308 | 2 / 2 | 50 / 50 | 80 / 80 | 3 | 3 of 3 equal | match |
| tw | 341 | 4 / 4 | 60 / 60 | 70 / 70 | 3 | 3 of 3 equal | match |
| tw | 354 | 4 / 4 | 60 / 60 | 70 / 70 | 2 | 2 equal, third empty | match |
| tw | 456 | 4 / 4 | 60 / 60 | 70 / 70 | 3 | 3 of 3 equal | match |
| tw | 706 | 3 / 3 | 50 / 50 | 0 / 0 | 3 | 3 of 3 equal | match |

20 of 20 match on rarity code, both caps and every non-null form name. Every sampled unit file has 3 rows; the form count (2 or 3) is bc-dataset's derived rule (repeated or empty third name and no true-form fields), and in all 20 cases the dropped third form had a repeated or empty name, consistent with that rule. This checks that the app reproduces its upstream faithfully; it does not check the upstream against the game.

Extra whole-list check against `nyankoPictureBookData.csv` column 2 (form count per tbcml and bcplanner): en differs on units 479, 567, 673, 714; jp on 202 and 673. Only en 714 and jp 202 are Cat Guide units, which matches docs/RECON.md section 7 and OPEN_QUESTIONS Q15. For jp 202 the raw JP names give three distinct names while the picture book says 2; for en 714 the EN names give three distinct names while the JP names repeat. One of the two readings is wrong for each; only the game can settle it.

## 4. Headline claims and analyst choices

| README claim | Choice it rests on | Varied to | Result | Survives? |
|---|---|---|---|---|
| EN 830 units (JP 837, KR 830, TW 830) | count every unitbuy row | Cat Guide flag (picture book col 0 = 1) | EN 708, JP 796 | survives only as "units in the data list". Not the number of cats a player can own; the README says so (caveat completion-counts-all) |
| same | same | "obtainable" (unitbuy col 57 != -1, single-source) | EN 726, JP 820, KR 746, TW 748 | same as above |
| EN 2062 forms (JP 2080, KR 2063, TW 2062) | bc-dataset's derived form rule | picture book col 2 summed over all rows | EN 2049 (826 rows), JP 2077 | does not survive a change of rule; disclosed by caveat form-list-derived |
| same | same | Cat Guide units only | EN 1818 (1817 by picture book), JP 2011 (2010) | as above |
| EN 114 units with no name (JP 36, KR 99, TW 90) | bc-dataset drops empty, repeated, digit-only and placeholder names | count only units whose raw name file has no non-empty first field | EN 97, JP 0, KR 83, TW 73 | survives as stated ("no name in the data", meaning bc-dataset's names table). The gap is placeholders such as "730_1" and "156-1"; JP's 36 are all placeholders. Not a defect |
| Game versions en 14.7.0, jp 15.0.0, kr 14.7.0, tw 14.7.0 | BCData mirror folder names | `latest.txt` at ce139aa | same four strings | survives |
| Status table (6 cross-checked) | bc-dataset registry labels | independence test of A3 (two sources with a separate origin) | none of the six has a second data source; agreement is between implementations reading one copy | does not survive as plain "two independent sources agree". See major 2 |

Places where a different reasonable choice changes results, besides the table: which rarity label set (two English sets in localizable.tsv, Q2/Q14); whether caps at unitbuy index 50 and 51 are what a player can reach today (Q4); completion as `floor` to one decimal (`percent` in model.js), so 0.25% shows as 0.2%.

## 5. Legal and content sweep

| Check | Result |
|---|---|
| Game art, audio, sprites, fonts in the repo | none. Only binary: .github/social-preview.png (text and shapes, made by tools/social_preview.py). site/icon.svg is flat shapes |
| Raw data dumps | none. site/data/units.json is a derived table (1.4 MB, names and numbers). docs/inputs/bc-dataset/samples has 20-row samples per table; fixtures/bc-dataset has cut-down real tables of up to 88 rows |
| Full in-game descriptions or story text | none. Only names, which the suite policy allows |
| Secrets | none (pattern scan for GitHub tokens, AWS keys, private keys, Slack tokens; only hits are the scanner and its tests) |
| Personal data | none. Only email addresses are the noreply commit address and example.invalid / example.com in tests. No employer named |
| Commit author and committer on every commit | `Andrew Morrissey <77601626+ASM-21@users.noreply.github.com>` on all commits, including the audit's |
| Non-affiliation text | verbatim in README.md, NOTICE, site/index.html footer, and docs/TAKEDOWN.md |
| docs/TAKEDOWN.md | present, plain, names issues and the GitHub profile |
| NOTICE upstream licences | lists bc-dataset, BCData (twice), BCU, tbcml (GPL-3.0), bcplanner, GeckMan's tracker, battle-cats-gacha-explorer (Unlicense), BCSFE-Python, godfat (unverified). Missing: Battle-Cats-Complete's "nyanko" data crate and battlecatsinfo, which bc-dataset cites for the statuses this repo shows (minor 5) |
| Copied code | Token shingle comparison (10-token windows, comments stripped) of model.js, store.js, validate.js, main.js and build_units.py against bcplanner parsers.ts, utils.ts and CatCollectionDialog.tsx at 128e2b2, tbcml cats.py at 9bb62d9 and GeckMan's sync-bcdata.ts at 62e35aa: at most 16 shared windows per pair, all generic JavaScript idioms (`.sort((a, b) => a - b)`, `throw new Error(\`HTTP ${`). No sign of copying. BCU (Java) is a different language and shares no structure with these modules |
| Action SHAs | all six pins equal the tag they name (`git ls-remote`) |

## 6. Statuses in docs/ACCURACY.md

- verified-in-game: 0 claimed; tests/golden/ holds only README.md. Consistent.
- cross-checked: 6 claimed (unit_id, form, rarity code, form names, level cap, plus-level cap). All six take their values from one origin, BCData at ce139aa, and bc-dataset's two "sources" are implementations (BCU, nyanko, battlecatsinfo) that read the same kind of files and are not shown to be independent (docs/RECON.md section 3.2 says so itself). This is a finding under A3 (major 2).
- single-source and unverified rows match field_status in units.json and what the app hides.
- DECISIONS D28 already says the bc-dataset recheck "is a consistency check, not a cross-check", but the ACCURACY table did not carry that through.

## 7. Docs

- Every command in README and docs runs: `make examples` ok (5 commands). The three CLIs named in README without a console block (`build_units`, `check_release`, `golden`) were run with `--help` and error paths (section 8).
- Numbers: README is clean (section 2, criterion 5). docs/ACCURACY.md has loose numbers ("cross-checked 6", "single-source 2" and so on); they are hand counts of the table above them and they are right, but no claim marker ties them (minor 6).
- Scoped words: "verified" appears only in status names and in "Assumed, not verified" sentences; "accurate" only in the heading "How accurate it is", which links to the status table. "Cross-checked" was the one unscoped claim (major 2, fixed in docs).

## 8. CLI and site

CLI: every module's `--help` prints a description, two copy-paste examples and exit codes. Error paths give "error:" or "FAIL gate:" plus "What to do", no traceback, and the documented exit codes: missing source 2, not-JSON 2, missing file 2, bad tag 2, untagged snapshot without `--commit` 1, 96.4% of units disappearing 1, release listing HTTP 403 2 (api.github.com answered 403 in this sandbox; bc-dataset releases are not public yet). Defect found: `golden --cases <missing folder>` printed "0 case(s)" and exited 0 (minor 1, fixed).

Site (Playwright with /opt/pw-browsers Chromium, 360x740, touch, served by `python -m http.server`):

- No horizontal scroll at start, with the list, and with a unit's details open (scrollWidth 360 = clientWidth).
- `lang="en"`, transfer-code warning visible, dark mode via prefers-color-scheme changes the background.
- Keyboard: visible 3px focus outline on every stop; form chips toggle with Enter. Defect found: focus landed on the hidden, unlabeled file input (minor 2, fixed).
- Network: 40 requests, none to another origin; no console errors.
- Offline: after the service worker took control, an offline reload showed the saved collection.
- Data safety: export backup, delete IndexedDB and localStorage, import: same counts. A malformed backup was refused with path-level problems and the saved data stayed.
- Touch targets: checkboxes render 22x22 px and the "hide nameless" box 13x13; each sits inside a larger label, so the hit area is bigger, but this was not measured on a phone (minor 7).

Importer fuzz: 3007 inputs (7 hand-made, 3000 seeded mutations of a real backup with seed 20261029: deleted fields, wrong types, extra fields, huge strings, NUL, `__proto__`). 0 crashes, 298 accepted; every accepted file also passes `schemas/profile.schema.json` in Python jsonschema (0 disagreements).

## 9. Findings

### Blockers

**B1. The unit list is an unpublished, stale snapshot.** Evidence: site/data/PROVENANCE.json (`tag: null`, `source_commit` 17e5326), units.json game versions en/kr/tw 14.7.0 and jp 15.0.0; BCData mirror README at ce139aa says it is no longer updated. Reproduce: `python -m src.refresh.validate_units` and read the footer of the app. Not fixable in this repo: needs bc-dataset to publish tagged releases from current data, then the refresh workflow's pull request. Already listed by the builder as a launch blocker.

**B2. Nothing has run on a real phone.** PWA install, IndexedDB durability, `navigator.storage.persist()` and the update banner were checked only in headless Chromium. Needs a human: docs/HUMAN_VERIFICATION.md steps 1 and 2.

### Major

**M1. owned.json could list forms the unit list does not have. Fixed in 76bf306.** `toOwned` exported every ticked form. After a dataset update that drops a form (bc-dataset's derived form rule can change), or after importing a backup from another list, owned.json named `game_version` 14.7.0 yet held a (unit_id, form) pair that list lacks, which bc-counters would trust. Reproduce on c119fcd: tick forms 0 to 2 of EN unit 714, reconcile with a list where 714 has two forms, call `toOwned`: three entries. Fix: unlisted forms are left out and counted; the app's message says how many; the profile keeps them. Test: tests/js/model.test.js "owned.json leaves out ticked forms the list does not have". DATA_MODEL.md updated.

**M2. "Cross-checked" rests on one data origin. Docs fixed in 247fa35; relabel open.** Section 6. The README and app showed "two independent sources agree" for six values that all come from one BCData copy. Fix: a guarded caveat (`cross-checked-scope`) in README and a paragraph in ACCURACY.md stating exactly what the label covers. Not changed: the `field_status` values in units.json and the in-app status text, because they are copied from bc-dataset's registry by design (D21, D32) and changing them is a suite-wide decision. Needs Andrew: keep the label with the caveat, or have bc-dataset relabel these columns `single-source`.

**M3. Completion percentage does not match the Cat Guide. Open by decision.** Completion counts 830 EN units; the Cat Guide (picture book col 0, single-source) has 708, and 114 listed units have no name. A player who owns every cat sees about 85%. The builder chose this because bc-dataset has no Cat Guide flag (D29) and it is disclosed on screen and in the README. Not a code defect; it stays a product risk until bc-dataset publishes the flag (Q13).

### Minor

**m1. `golden --cases <missing folder>` passed. Fixed in ee6bf46.** Now exits 2 with "is not a folder of golden cases". Test: tests/test_golden.py.

**m2. Hidden file input in the tab order. Fixed in df63cee.** `tabindex="-1"` and `aria-hidden` on the input; the visible Import button opens it. Test: tests/test_site.py; rechecked in Chromium.

**m3. Service worker could cache stale files. Fixed in dbda237.** `cache.addAll(FILES)` goes through the HTTP cache, so a new version could store old copies of modules that GitHub Pages lets browsers keep. Install now uses `cache: "reload"`. Test: tests/test_site.py; offline reload rechecked.

**m4. Form count disagreement on two Cat Guide units (en 714, jp 202).** Section 3. Open: needs an in-game look (Q15).

**m5. NOTICE lacks two upstreams bc-dataset cites.** Battle-Cats-Complete's nyanko data crate (commit 9597acbc) and battlecatsinfo (MIT per bc-dataset's ID_SCHEME.md, commit 4baf8c1b) underlie the statuses this app shows. This repo read neither, so they are second-hand; adding them with "via bc-dataset, licence unverified here" is a small doc change for the next maintenance pass. Not fixed: the licence status could not be checked from this sandbox without reading those repos, and guessing it would break A1.

**m6. ACCURACY.md counts are not claim markers.** "verified-in-game 0, cross-checked 6, single-source 2, unverified 2" are hand counts. Correct today; nothing keeps them in step. Not fixed: adding a producer means parsing a doc table, which is beyond a clear defect fix.

**m7. Small native checkboxes.** 22x22 px and 13x13 px inside larger labels. Check on a phone during HUMAN_VERIFICATION step 1; enlarge in CSS if they are hard to hit.

Not findings, noted: `check_release --dry-run` cannot reach api.github.com here (HTTP 403); the two skipped pytest tests apply only to bc-template; `make verify` warns that tests/golden has no cases, which is honest.

## Fixes

| Commit | Finding | Test |
|---|---|---|
| ee6bf46 | m1 golden missing folder | tests/test_golden.py::test_missing_cases_folder_is_an_error_not_a_pass |
| 76bf306 | M1 owned.json unlisted forms | tests/js/model.test.js "owned.json leaves out ticked forms..." |
| dbda237 | m3 service worker HTTP cache | tests/test_site.py::test_service_worker_install_bypasses_http_cache |
| df63cee | m2 file input tab order | tests/test_site.py::test_hidden_file_input_is_out_of_the_tab_order |
| 247fa35 | M2 cross-checked scope (docs) | caveat marker `cross-checked-scope`, enforced by tools/claims.py |

No fix changed a headline number or the scope.

## Unfixed, with reasons

- B1, B2: need bc-dataset and a person with a phone.
- M2 relabel: suite-wide decision; the status values are copied from bc-dataset by design.
- M3: waits on bc-dataset's Cat Guide flag (Q13).
- m4: needs the game.
- m5: licences not checkable here without reading the repos; avoid guessing.
- m6, m7: improvements, not clear defects.

## 10. Final fresh-clone run

After the last fix, a fresh clone of the commit that adds this file: `make verify` pass (pytest 293 passed, 2 skipped; node --test 77 pass; claims ok with 7 caveats) and `make ship-check` pass.

Audit scripts (seeded sampler, picture book comparison, variant counts, update simulation and fuzzer, Playwright check) were kept in the session scratchpad, not committed, because they read upstream game files that the repo must not hold.

## Post-audit changes

Made after this audit under Andrew's decisions (2026-10-23 and 2026-10-31), on the orchestrator's instruction. They have not been re-audited.

| Commit | Change | Finding |
|---|---|---|
| 3d68b08 | units.json carries bc-dataset's `independence_unproven` per field (schema 1.1.0); the app shows `cross-checked*` with its meaning; unit list rebuilt from the bc-dataset 04eb5bc snapshot (same unit records; form names now single-source); real fixtures remade (D46, D48) | M2 |
| 0159a45 | ACCURACY.md and README status cells and counts come from `make claims`; `cross-checked*` explained in both, with a new caveat marker | M2, m6 |
| 6f5cfb3 | DECISIONS.md D47: owned.json keeps the optional plus_level | none (decision) |
| 38ca455 | NOTICE lists battlecatsinfo (MIT) and the nyanko crate (licence unverified here), both via bc-dataset | m5 |
| 8103de4 | battlecatsinfo counts as one source with BCU (its issue 50): unit list rebuilt from bc-dataset b584f08, every status single-source, docs, claims and NOTICE updated (D49) | M2 |

| a7871da | ship-check allows folders named `inputs`, because the bc-dataset registry copy in docs/inputs is now 314 KB (D50) | none (tooling) |
Still open: B1 (tagged bc-dataset releases) and B2 (phone checks), both outside this repo; the data is still EN, KR, TW 14.7.0 and JP 15.0.0.
