# RECON: bc-checklist, Stage 1

Recon run by a Claude subagent on 2026-10-19 and 2026-10-21 (UTC), in a cloud sandbox behind an egress proxy. Every result below was tested in this run unless marked otherwise. "Lead" means read through a summarizing tool (WebFetch or WebSearch) or stated by a third party; a lead is never S1 or S3 evidence.

Rules followed: CLAUDE.md sections 0, 3, 4 and docs/SPEC.md. No product code was written. Clones and extracted files live in the session scratchpad, not in this repo. No upstream data was committed.

## 1. What is in docs/inputs/ versus what the spec expects

| Expected (SPEC "Inputs from sibling repos") | Present on 2026-10-19 | Note |
|---|---|---|
| docs/inputs/bc-dataset/docs/ID_SCHEME.md | No | bc-dataset is in its own Stage 1; nothing exists yet. |
| bc-dataset `units`, `unit_forms`, `names` tables (or release link with hashes) | No | Same. |
| bc-dataset registry/columns.yml | No | Same. |
| docs/inputs/RECON_SEEDS.md | Yes | Treated as hypotheses. Results per lead in section 5. |

Consequence: the spec's primary unit-list source does not exist yet. Per the spec's stop condition, the BCData fallback was tried (section 3). No stand-in for bc-dataset output was built.

## 2. Reachability tests

User-Agent on every shell request: `bc-checklist-recon (+https://github.com/ASM-21/bc-checklist)`. One request per resource. A proxy 403 to CONNECT was recorded as blocked and not retried.

| Host / URL | Method | Date (UTC) | Result |
|---|---|---|---|
| https://gitlab.com/godfat/battle-cats-rolls | curl | 2026-10-19 | blocked (proxy CONNECT 403) |
| https://gitlab.com/godfat/battle-cats-rolls.git | git ls-remote | 2026-10-19 | blocked (proxy CONNECT 403) |
| https://gitlab.com/godfat/battle-cats-rolls | WebFetch | 2026-10-21 | reachable as a summarized page: lead says project exists, 2,016 commits, links a file labeled "Apache License 2.0". File tree did not load. |
| https://gitlab.com/godfat/battle-cats-rolls/-/raw/master/README.md | WebFetch | 2026-10-21 | refused by the tool (robots disallowed). Not fetched another way. |
| https://codeberg.org/fieryhenry | curl | 2026-10-19 | blocked (proxy CONNECT 403) |
| https://codeberg.org/fieryhenry/BCData.git | git ls-remote | 2026-10-19 | blocked (proxy CONNECT 403) |
| https://codeberg.org/fieryhenry/BCData | WebFetch | 2026-10-21 | tool error, not reachable |
| https://git.battlecatsmodding.org/ and /fieryhenry/BCData | curl, git ls-remote | 2026-10-19 | blocked (proxy CONNECT 403) |
| https://git.battlecatsmodding.org/fieryhenry/BCData | WebFetch | 2026-10-21 | reachable as a summarized page (lead only, see section 3.4) |
| https://battlecats.miraheze.org/wiki/Cat_Guide | curl | 2026-10-19 | blocked (proxy CONNECT 403) |
| https://battlecats.miraheze.org/wiki/Rarity and /wiki/Battle_Cats_Wiki | WebFetch | 2026-10-21 | tool error on both, not reachable |
| https://battle-cats.fandom.com/ | curl | 2026-10-19 | blocked (proxy CONNECT 403) |
| https://battle-cats.fandom.com/wiki/Battle_Cats_Wiki | WebFetch | 2026-10-21 | lead: main page lists "Version 13.5" as current version (dates June and July 2024). Consistent with the staleness hypothesis in CLAUDE.md section 1, not proof of it. |
| https://bc.godfat.org/ | curl | 2026-10-19 | blocked (proxy CONNECT 403). Not needed: the spec forbids reverse-engineering the code from the live site. |
| https://github.com/<owner>/<repo> web pages | curl | 2026-10-19 | HTTP 403 from the session's GitHub gateway ("GitHub access to this repository is not enabled for this session"). |
| https://api.github.com/ | curl | 2026-10-19 | 200 for the root; repository endpoints answer only for repos attached to this session. Repository search not available. |
| github.com public repos via git ls-remote / git clone | git | 2026-10-19, 2026-10-21 | works |
| raw.githubusercontent.com | curl | 2026-10-19 | reachable (301 on root) |

## 3. Upstream facts the spec asks to verify

### 3.1 Unit list source

Primary (bc-dataset tables): not available, see section 1.

Fallback (BCData via the GitHub mirror, as the spec allows):

- Repo: https://github.com/fieryhenry/BCData, pinned commit `ce139aac2d644ecca895e90fc1151f8f1729ae74` (HEAD on 2026-10-19), committed 2026-06-18T08:13:10Z with message "Mention how this is no longer used". 275 commits.
- Freshness (S1, `latest.txt` at that commit): `14.7.0en`, `15.0.0jp`, `14.7.0kr`, `14.7.0tw`. Top-level folders match. Last data commits: "jp 15.0.0" on 2025-11-06, "updated game data" on 2025-10-21.
- README at that commit (S1) says the repo is no longer used by new versions of the save editor and that new data lives on the self-hosted Forgejo instance (https://git.battlecatsmodding.org/fieryhenry/BCData).
- So the mirror is frozen. The lead from section 3.4 suggests live data is at least one year newer. Any list built from the mirror would be missing units added since EN 14.7.0 and JP 15.0.0.
- Licence: no LICENSE or COPYING file anywhere in the tree at the pinned commit (checked with `git ls-tree -r`). Status: none found.

Files read at the pinned commit (blob ids for re-checking):

| File | Blob | Rows | sha256 of extracted copy |
|---|---|---|---|
| 14.7.0en/DataLocal/unitbuy.csv | e82ac929619fa9d96500197da8641f326a8ae727 | 830 (all 63 columns) | e9b03e41597af751f3179e41a07f78aceb203ddfc93604bbaedd234531da82b3 |
| 14.7.0en/DataLocal/nyankoPictureBookData.csv | efdf70cc27ca839dd83db58c232707acde0d5b29 | 826 | 67870cd6904cf868834b5e400a53d14dfaa94ce17e7116fb071cedbae333c626 |
| 14.7.0en/DataLocal/unitlevel.csv | (fetched) | 830 | bae243d1d870224f95620fa1565fec68debf853cc9bfa7e3f17065ca2d7a2158 |
| 14.7.0en/resLocal/localizable.tsv | 6ddcffd26f9cd4ceebd88fe9c7786b06dfb505b6 | 1611 lines | not extracted |
| 14.7.0en/resLocal/Unit_Explanation1_en.csv | 60f206b8a0d9c9b8d3adac14a611aae9f3368220 | 3 | not extracted |
| 15.0.0jp/DataLocal/unitbuy.csv | (fetched) | 837 (all 63 columns) | f9ef1ef46192dce5759a457f27073e879ea7cc7b19d079023844abde7f439a62 |
| 15.0.0jp/DataLocal/nyankoPictureBookData.csv | (fetched) | 837 | cdf8a5259b8b61b19d0fa398f5ca97e5b3ad05c80e6faf82052d4078f1088a60 |

File counts at the pinned commit: EN 14.7.0 has 830 `DataLocal/unitNNN.csv` files and 825 `resLocal/Unit_Explanation*_en.csv` files. JP 15.0.0 has 837 of each.

### 3.2 Column meanings (from independent implementations, S2)

Implementations read, for understanding only:

- Battle Cats Ultimate common library: https://github.com/battlecatsultimate/BCU_java_util_common at `8920447e73bea56289a2da5a2a9294e24ff08c67` (2026-06-10). Files: `pack/PackData.java` lines 221 to 270 (`loadUnits`), `util/unit/Unit.java` lines 87 to 138, `util/Data.java` line 1921 (`SUFX = f, c, s, u`).
- tbcml: https://github.com/fieryhenry/tbcml at `9bb62d99b2b1e0da113c5592685a47f720bf7a4d` (2025-08-18, last commit says the project moved to Codeberg). File: `src/tbcml/game_data/cat_base/cats.py` lines 446 to 545 (`UnitBuy`), 584 to 610 (`NyankoPictureBook`), 1318 to 1330 (`get_name_csv`).
- bcplanner: https://github.com/thasmin/bcplanner at `128e2b2acbafbc21ad4e4a1a2525bc399648d810` (2026-09-19). Files: `scripts/game-data/parsers.ts` lines 78 to 126, `scripts/game-data/README.md` lines 30 to 45, `src/components/CatCollectionDialog.tsx` line 16 (`rarityName`).
- GeckMan/Battle-Cats-Progress-Tracker at `62e35aa00057762c9c83e64e0ae1f16adb603bcc` (2026-10-15): `scripts/sync-bcdata.ts`. Read as a lead only: its rarity and form-count logic is partly heuristic (it auto-detects a column by value ranges, lines 3455 onward) and its comments contradict the other three implementations on where rarity lives.

Independence caveat: all four are community reverse-engineering efforts. They are by different authors, but they may have learned from each other. "Cross-checked" below means at least two of them agree; it does not mean an in-game check.

| Fact | BCU | tbcml | bcplanner | Status |
|---|---|---|---|---|
| Row index of unitbuy.csv is the unit ID (0-based) | yes (row per unit in order) | yes (`csv.index = cat_id`) | yes | cross-checked |
| unitbuy.csv column 13 is rarity | `u.rarity = strs[13]` | `rarity` col 13 | `rarity: row[13]` | cross-checked |
| unitbuy.csv column 50 is the base max level | `u.max = strs[50]` | `max_base_catseye` col 50 | `max_level = row[50] + row[51]` | cross-checked (column); the "with catseyes" meaning is tbcml only, single-source |
| unitbuy.csv column 49 is base max level without catseyes | not used | `max_base_no_catseye` col 49 | not used | single-source |
| unitbuy.csv column 51 is the max plus level | `u.maxp = strs[51]` | `max_plus` col 51 | as above | cross-checked |
| unitbuy.csv column 57 equal to -1 means not obtainable | not used | `is_obtainable` checks col 57 | not used | single-source |
| unitbuy.csv last two columns are egg form IDs | used as egg form IDs (`strs[length-2]`, `strs[length-1]`) | `egg_val` col 61, `egg_id` col 62 | not used | cross-checked (that they relate to eggs); exact meaning unverified |
| nyankoPictureBookData.csv column 2 is the number of forms | BCU counts form folders instead | `total_forms` col 2 | `parseUnitForms` uses row[2] | cross-checked |
| nyankoPictureBookData.csv column 0 means shown in the Cat Guide | not used | `is_displayed_in_cat_guide` col 0 | not used | single-source |
| Unit names: `Unit_Explanation{unit_id+1}_{lang}.csv`, one line per form, name is the first `|` field | not checked in this library | `get_name_csv` uses `cat_id+1` | README "Format: Name\|Desc..." | cross-checked |
| Rarity codes 0 to 5 map in order to Normal, Special, Rare, Super Rare, Uber (Rare), Legend (Rare) | `RARITY_TOT = 6` only | none found | `["Normal","Special","Rare","Super Rare","Uber","Legend"][rarity]` | single-source for the mapping (bcplanner); GeckMan states the same order but on another column |

### 3.3 Counts from the mirror (derived, computed in this run)

Computed with a scratch script (not in the repo) over the extracted files above, using the column meanings in 3.2. These are counts at frozen versions, not current counts.

| Count | EN 14.7.0 | JP 15.0.0 |
|---|---|---|
| unitbuy.csv rows (unit IDs 0..n-1) | 830 | 837 |
| nyankoPictureBookData.csv rows | 826 | 837 |
| Units with col 57 != -1 ("obtainable", single-source meaning) | 726 | 820 |
| Units with picture book col 0 = 1 ("shown in Cat Guide", single-source meaning) | 708 | 796 |
| Sum of form counts over Cat-Guide units | 1,817 | 2,010 |
| Cat-Guide units by form count (2 / 3 / 4) | 324 / 367 / 17 | 396 / 382 / 18 |
| Rarity code counts over all rows (0,1,2,3,4,5) | 10, 191, 190, 104, 315, 20 | 10, 196, 190, 104, 317, 20 |
| Rarity code counts over Cat-Guide units | 10, 131, 158, 100, 292, 17 | 10, 181, 183, 104, 301, 17 |
| Distinct col 50 values (base max) | 1, 20, 50, 60 | 1, 20, 50, 60 |
| Distinct col 51 values (max plus) | 0 to 90, 14 values | 0 to 90, 15 values |

Every Cat-Guide unit also has col 57 != -1 in both regions. Which set a checklist should list (all rows, obtainable, or Cat-Guide) is open (OPEN_QUESTIONS Q1).

### 3.4 Live BCData (Forgejo) lead

WebFetch of https://git.battlecatsmodding.org/fieryhenry/BCData on 2026-10-21 (summarizing tool, lead only): top-level `game_data/` and `lib/` plus `metadata.json`, no version folders at the top level, latest commit "update metadata" dated 2026-09-22, no licence file or statement. If true, the live layout differs from the mirror's `<version><region>/` layout. This matters for bc-dataset, not for this repo directly. Unverified.

Other version leads (third party, unverified): GeckMan's sync script comment says Forgejo was "on EN 15.4.x" when written; xirba13/battle-cats-gacha-explorer README says its unit list is "current as of game version 15.6.1" (EN). CLAUDE.md's hypothesis of global 15.6 and Japan 15.7 remains unverified.

### 3.5 Rarity names (game text, S1)

`14.7.0en/resLocal/localizable.tsv` at the pinned BCData commit contains two sets of rarity labels:

- lines 227 to 232: `rarity_name_1` to `rarity_name_6` = Normal, Special, Rare, Super Rare, Uber Rare, Legend Rare
- lines 521 to 526: `picBook_Rarity0` to `picBook_Rarity5` = Normal, Special, Rare, Super Rare, Uber Super Rare, Legendary

The two sets differ for codes 4 and 5. Which set the in-game Cat Guide shows, and whether `rarity_name_{code+1}` or `picBook_Rarity{code}` is the right key for unitbuy col 13, is not proven by any source read here. The ordering agrees with bcplanner's mapping. Status: label strings single-source (S1, EN only); code-to-label mapping single-source (bcplanner) with the key ordering consistent. Needs a human check against the in-game Cat Guide or the Miraheze wiki (HUMAN_VERIFICATION item in Stage 2). JP labels were not read.

### 3.6 Level caps

Columns 50 and 51 are cross-checked as base max and plus max (3.2). Not verified: whether these values are the caps a player can actually reach today (nothing read here says what else, if anything, gates them), what col 49 means beyond tbcml's field name, and why the ten rarity-0 rows have col 49 = -1. Spec rule: if level caps cannot be sourced, ship without level fields. Recommendation: keep optional level and plus-level inputs, validate them against cols 50 and 51 only as soft warnings, and label caps `single-source`/`cross-checked` per field. See DECISIONS D7.

### 3.7 godfat's owned-cats code

- Source: gitlab.com is blocked for shell and git in this sandbox (2026-10-19). WebFetch reached only the project landing page; the file tree did not load and the raw README was refused by robots rules (2026-10-21). No source file was read.
- No GitHub mirror of godfat/battle-cats-rolls was found (`git ls-remote https://github.com/godfat/battle-cats-rolls.git` asked for credentials, meaning no public repo at that path).
- The "radix-62 bitmask" claim remains a hypothesis. A third-party tool (battle-cats-gacha-explorer, below) uses its own URL code (`#o=`, format byte plus base64url), not godfat's, so it is not evidence about godfat's format.
- Result: format not verified from source. Spec's GO WITH CHANGES condition applies: omit the interop in v1 and say so.
- Licence lead: the GitLab page links a file labeled "Apache License 2.0" (summarizing tool, unverified).

## 4. Licence and terms evidence

| Upstream | Would depend on? | Evidence | Status |
|---|---|---|---|
| bc-dataset (sibling) | yes, primary | Not built yet. Will be Apache-2.0 per CLAUDE.md. | pending |
| BCData (GitHub mirror, Forgejo) | yes, fallback and via bc-dataset | No licence file at mirror commit ce139aa (S1). Forgejo: lead says none. Data is PONOS game data. | none found |
| PONOS terms of service | indirectly | Not fetched in this run (no PONOS URL is named in the spec, and none was tested). The suite policy (facts only, no art, no raw dumps) in CLAUDE.md section 3 is the mitigation. | not checked |
| Battle Cats Ultimate (BCU_java_util_common) | read only | No LICENSE file in the tree at 8920447 (S1); README is a single heading. | none found |
| tbcml | read only | LICENSE at 9bb62d9 is GNU GPL version 3 (S1). Do not copy code. | GPL-3.0 |
| BCSFE-Python | not used | LICENSE at 85fb94c is GNU GPL version 3 (S1). It is a save editor; only README and licence were read. | GPL-3.0 |
| godfat/battle-cats-rolls | not used in v1 | Lead: GitLab page links "Apache License 2.0". | unverified |
| thasmin/bcplanner | read only | No LICENSE file at 128e2b2. | none found |
| GeckMan/Battle-Cats-Progress-Tracker | read only | No LICENSE file at 62e35aa. | none found |
| xirba13/battle-cats-gacha-explorer | read only | LICENSE at 6f7f80c is the Unlicense text (public domain dedication). | Unlicense |
| Miraheze wiki | link target, human verification | Not reachable here. Licence not checked. | not checked |

Nothing found suggests the planned use (derived unit names, IDs, rarity codes, form counts and level caps, no art) is disallowed, but the absence of a BCData licence and unchecked PONOS terms are open (OPEN_QUESTIONS Q8).

## 5. Existing tools and RECON_SEEDS leads

### Leads relevant to bc-checklist

| Tool | What it does (read from source at the pinned commit) | Maintained? | Licence | Overlap |
|---|---|---|---|---|
| GeckMan/Battle-Cats-Progress-Tracker (62e35aa, 2026-10-15) | Hosted Next.js 16 app with PostgreSQL (Neon), NextAuth accounts, Vercel analytics and speed insights. Tracks units with form levels, story, Legend stages, meow medals, milestones; friends, chat and progress comparison. JSON export and import through authenticated API routes. Weekly BCData sync workflow from the Forgejo host. Its CLAUDE.md names a deployment domain (not fetched). Ships `public/battlecat.jpg`. | Yes: 535 commits since 2026-01-09, 33 since 2026-09-01. | none found | High on features, but it is account-based and server-hosted, not local-first or offline, single profile per account, and has no licence. |
| thasmin/bcplanner "CatPlanner" (128e2b2, 2026-09-19) | Gacha roll and Uber planner, cat dictionary, tier lists. Has a simple owned-cats toggle stored as one localStorage array (`src/utils.ts` line 114). Builds EN data from BCData. Hosts cat images in `public/catImages/`. Deployed via Cloudflare Pages workflow. "Track which cats you already have" is still on its README roadmap. | Moderate: 78 commits since 2025-11-16, last 2026-09-19. | none found | Low to moderate: ownership is a side feature, EN only, no forms, levels, profiles or export. |
| xirba13/battle-cats-gacha-explorer (6f7f80c, 2026-10-06) | Gacha path finder over godfat seed data with a Cat Guide owned toggle. Owned set lives in the URL hash as its own compact code. BCEN only. Python backend plus React frontend; the backend scrapes godfat pages. Ships about 723 unit icons. Unit list scraped from the Miraheze wiki. | Yes: 41 commits since 2026-05-29. | Unlicense | Moderate on the owned toggle; no forms, levels, wishlist, notes, profiles or file export; needs a server for its main feature. Found by this run's web search, not in RECON_SEEDS. |

None of the three is local-first, offline, multi-profile, region-aware and open-licensed with documented JSON and CSV export. The spec's second NO-GO condition is not triggered. Differentiators that remain: no account and no server; offline PWA; EN and JP profiles side by side; forms and levels; documented export schema that bc-counters consumes; no game art. GeckMan's tool is the closest and is actively maintained; Andrew may want to tell its maintainer about bc-checklist rather than compete (DECISIONS D9).

### Other RECON_SEEDS leads

| Lead | Result | Relevant to bc-checklist? |
|---|---|---|
| piggecutlet/battlecats-events, bctggbcxghbn-blip/game-event-calendar | not examined (bc-events leads) | no |
| nicholas-c-git/battle-cats-ml (fa2e64f, 2026-09-22) | Holds dated event TSVs (`events/2018....tsv`) and a gatya option file. Licence not checked. | no (bc-events / bc-dataset concern) |
| Battle-Cats GitHub organization | Could not enumerate: web pages 403, no API access, `Battle-Cats/Battle-Cats` not public. | unknown |
| twkim96/catsroll | exists (ls-remote ok); not examined, outside suite | no |
| fieryhenry/bcedd, tbcml, BCSFE-Python | tbcml and BCSFE GitHub repos exist and say to use Codeberg; Codeberg blocked. | tbcml read for column meanings only |
| godfat commit 3a1378f... | gitlab blocked | no (bc-events) |
| PJ-Caleon/Meow (found by web search) | Android attendance tracker for real campus cats. Unrelated. | no |
| fieryhenry/battlecats (decompilation) | not opened, per CLAUDE.md section 3 | n/a |

## 6. Name collision check

GitHub repository search (API and web page) is not available in this sandbox, so the required search by name and by description could not be run. Partial checks:

- `git ls-remote https://github.com/ASM-21/{bc-checklist,bc-tracker,bc-collection}.git` on 2026-10-21: all three asked for credentials, which means no public repo exists at those paths (a private one cannot be ruled out).
- WebSearch on 2026-10-21 for `github "bc-checklist" OR "bc-tracker" OR "bc-collection" battle cats` returned no repository with any of those names. RECON_SEEDS reports a similar empty web search on 2026-10-18.
- Not checked: repos of the same name under other owners, and repos whose description matches. Andrew should run https://github.com/search?q=bc-checklist&type=repositories (and the two alternates) before creating the repo (LAUNCH_CHECKLIST item in Stage 2).

Result: no collision found in the partial checks; the full search is still owed.

## 7. Recheck against bc-dataset inputs (2026-10-23)

Done at the end of M1, when docs/inputs/bc-dataset/ arrived (orchestrator commit aaeb0b5, a copy of bc-dataset at commit 17e53266ed28a26d561f740e82436f2a8b1d763b; bc-dataset Stage 2 complete, its audit not finished, no release published). Inputs read: ID_SCHEME.md, columns.yml, DATA_DICTIONARY.md, LATEST.json, PROVENANCE.json and the samples. The full `units`, `unit_forms` and `names` tables were read from the dev-only release zips that PROVENANCE.json lists (sha256 6bd40319... en, 1cc6ea00... jp, f153fdb6... kr, eb928d37... tw; the hashes matched), extracted to the session scratchpad and compared with the Stage 1 extracts from the BCData mirror (section 3.1) by a scratch script. Nothing from the zips was committed. Both sides come from the same upstream commit (ce139aa), so agreement below is a consistency check between two readings, not an independent cross-check (A3).

| Item | bc-dataset | Stage 1 reading | Result |
|---|---|---|---|
| Regions and versions | en 14.7.0, jp 15.0.0, kr 14.7.0, tw 14.7.0 | same folders | same; still the frozen mirror, so units added after these versions are missing |
| Unit rows | en 830, jp 837, kr 830, tw 830; unit_id 0 to n-1 with no gaps | en 830, jp 837 | same |
| unit_id scheme | `unitNNN.csv` number minus 1 (cross-checked in bc-dataset) | row index of unitbuy.csv | same IDs |
| form scheme | row k of `unitNNN.csv` is form k | line k of the name file is form k | consistent |
| Rarity code | `units.rarity_code`, unitbuy index 13 | col 13 | equal for every unit in en and jp |
| Rarity names | UNKNOWN (ID_SCHEME.md, "No source in reach gives English names"); not in any table | two English label sets in localizable.tsv (section 3.5) | difference: bc-dataset publishes no labels |
| Level caps | `units.max_level` (index 50), `units.max_plus_level` (index 51), both cross-checked in bc-dataset; index 49 not published | cols 50 and 51 | equal for every unit in en and jp |
| Form count | `units.form_count`, a derived rule (raw rows, unitbuy evolution fields, regional names), single-source | picture book col 2 | en: differs on 4 units, 1 of them in the Cat Guide (unit 714: 3 vs 2); jp: differs on 2 units, 1 in the Cat Guide (unit 202: 3 vs 2). Sum over Cat Guide units: en 1818 vs 1817, jp 2011 vs 2010 |
| Forms listed | unit_forms rows: en 2062, jp 2080, kr 2063, tw 2062; every unit's forms are 0 to form_count-1 | not computed | kr lists one more form than en at the same version |
| Form names | `names` rows with entity_type unit_form; empty, repeated, digit-only and placeholder names are dropped | first field of each line | en: 227 listed forms have no name, none of them in a Cat Guide unit; 114 units have no name even for form 0, all outside the Cat Guide. jp: 58 and 36, also all outside the Cat Guide |
| Cat Guide flag | not published | picture book col 0 (single-source, tbcml) | difference: not available from bc-dataset |
| Obtainable flag | not published | unitbuy col 57 (single-source) | not needed (D13) |
| Release identity | LATEST.json lists tags, but nothing is published; zip hashes change on every rebuild (retrieval time is embedded), table CSV hashes do not | n/a | vendor by bc-dataset commit plus per-table csv_sha256 |

Decisions taken from this recheck are D28 to D36 in docs/DECISIONS.md; open items are Q1 to Q4 and Q13 to Q16 in docs/OPEN_QUESTIONS.md.
