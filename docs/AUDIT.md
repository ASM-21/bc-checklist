# Delta audit 2: ce4c197..HEAD (live data)

Run by a fresh Claude session that neither built this repo nor ran its earlier audits, on 2026-11-20 and 2026-11-25 (UTC), in a cloud sandbox behind an egress proxy. Scope: every commit after ce4c197 up to 578e6ff: bbb10e8 (orchestrator input copy), 07f536b, 6fb46f6, 5006179, d5d76bf, f806605 and 578e6ff. The builder's account in the next section ("Post-audit changes (after the delta audit)") was treated as claims, and docs/DECISIONS.md and docs/PROGRESS.md were read only after the code, data, browser and docs checks. Fixes: 54aabf4, c35bb1f, 8996506, a486c85, plus the commit that adds this section. Audit scripts (seeded sampler, re-derivation against the zips and the raw BCData copy, saves made by the ce4c197 code, Playwright runs) stayed in the session scratch folder, not committed, because the re-derivation reads raw game files.

## Summary

Verdict on the changes: **sound; keep them.** The unit list is exactly what the repo's own refresh pipeline makes from bc-dataset's dev-only zips (byte for byte, units.json and PROVENANCE.json), nothing is hand-edited, and 54 re-derived records match the zips' tables, and agree with the raw BCData copy except where the game changed after that copy's versions. Saved progress survives the data change in Node and in headless Chromium: loading, importing and exporting a backup made by the ce4c197 app on the ce4c197 list keeps every saved value in all four regions, archives the placeholder units, names every ticked form the new list lacks, and refuses each corrupted file without touching saved data. An installed copy picks up the new list, offers "Reload now", and keeps working offline before and after the update. The 360 px fix holds, and its test fails on the old CSS. The defects found were in docs (all fixed). **The ship verdict does not change: do not ship yet. B1 (tagged bc-dataset releases from current data) and B2 (phone checks) still stand.**

Counts by severity: blocker 0 new (B1 and B2 carried over, both open), major 0, minor 3 (3 fixed), nit 3 (1 fixed, 2 open).

Top risks:

1. The list is already behind the game. The wiki dates version 15.7 internationally to 2026-10-27 and 16.0 in Japan to 2026-11-09 (suite orchestrator's reading of Game_Updates, revision 516670), so the 15.6.1 and 15.7.2 list lacks one minor version of cats in every region. B1's tagged releases must come from a fresh BCData fetch (minor e2, now in the launch checklist).
2. Completion still counts every listed unit (M3 from the first audit, open by design): EN counts 874 units, while the Cat Guide flag at EN 14.7.0 marks 708 of the 824 listed units that version has. A player who owns every Cat Guide cat sees roughly 85% to 87%.
3. Every game fact still rests on one origin and one reading (all `single-source`): the form list is bc-dataset's picture-book rule (D-60, D-66) and the left-out placeholder units are its D-61 default, which awaits Andrew upstream. Neither has been checked in game.

Needs a human: B1 (tagged releases, from a fresh fetch); B2 (docs/HUMAN_VERIFICATION.md steps 1, 2 and 7 on real phones); bc-dataset D-61 (placeholders left out) is Andrew's call in bc-dataset; the open items carried from the earlier audits (d9 issue 50 wording, Q12 name search, m7 checkbox size, step 4 form counts in game).

## E1. Fresh clone: make verify and make ship-check

| Clone of | `make verify` | `make ship-check` |
|---|---|---|
| 578e6ff (scope head) | pass: ruff clean; pytest 303 passed, 2 skipped (both bc-template only); node --test 85 pass, 0 skipped (the 360 px layout test ran: Playwright is installed here); schemas ok (6 schemas, 22 data files; warning that tests/golden has no cases); data dictionary current; claims ok (52 markers, 8 caveats); examples ok (5 commands); site offline check ok; social preview ok | pass ("ready to ship") |
| the commit that adds this section | see E10 | see E10 |

No failures.

## E2. Each change checked

| Commit | Claim | Checked | Test | Result |
|---|---|---|---|---|
| bbb10e8 | Orchestrator copy of bc-dataset f48d1eb inputs | All 141 files match the sha256 in docs/inputs/bc-dataset/PROVENANCE.json, none extra or missing; the four dev zips match their SHA256SUMS and the sha256 in PROVENANCE.json and LATEST.json | none needed (inputs) | holds |
| 07f536b | units.json and PROVENANCE.json rebuilt with build_units.py from the zips; fixtures remade; tests pointed at them | Ran `python -m src.refresh.build_units` on the four zips with the commit and retrieved_utc from PROVENANCE.json: both files are byte-identical to the committed ones. Again with ce4c197's units.json in the output folder: every gate passes; change notes en +46 / -2, jp +45 / -12 (1.4%, under the 2% gate), kr +46 / -1, tw +46 / -2. tests/make_real_fixtures.py on the en and jp zips gives the committed fixtures exactly. Test edits only follow the fixture rename, except D55 (below) | tests/test_build_units.py, tests/test_check_release.py, tests/test_units_data.py | holds |
| 07f536b, 5006179, f806605 | Service worker VERSION bumped | VERSION equals src/site_version.py's hash of site/ (test); the old installed copy updates in Chromium (E5) | tests/test_site.py (site_version) | holds |
| 6fb46f6 | Saved progress across a data change: hidden forms named, import notes, one note per profile, owned.json counts owned archived units | Code read; tests/make_old_save.mjs remakes fixtures/saves/ byte for byte with both the ce4c197 and the current model.js; 4 of the 6 tests in tests/js/saves.test.js fail with ce4c197's model.js, as D53 says; browser runs in E5 with my own saves made by the ce4c197 code | tests/js/saves.test.js, tests/test_site.py::test_old_save_exports_match_the_schemas | holds |
| 5006179 | BCData credit in footer, README, NOTICE, PROVENANCE.json; docs for the new data | Credit present in all four plus ACCURACY, in fieryhenry's words (E7); build_units.py writes it; docs checked in E8 | tests/test_units_data.py::test_data_credit_is_where_the_data_is_shown_or_shipped, tests/test_build_units.py | holds; one stale evidence pointer in ACCURACY (e1, fixed) |
| d5d76bf, 578e6ff | AUDIT.md and PROGRESS.md lists; D57 note on unit 673 | Commit ids and descriptions match the commits. Unit 673's name ネコチーター is in BCData's EN file in the GitHub copy at 14.4.0 (commit 76b2f1d) and 14.7.0; its picture book row gives cell 0 = 0 (not in the Cat Guide) and 1 form, with stats of 1 HP and 9999 range, so 1 form follows from the rule | none needed | holds |
| f806605 | Long profile names no longer widen the page at 360 px | With the CSS and main.js of 5006179, tests/js/layout.test.js fails ("page is 643 px wide on a 360 px screen"); with f806605 it passes. Browser runs in E6 | tests/js/layout.test.js | holds; CI skips it (n4) |

## E3. Records re-derived

Sources: the four dev-only zips (csv/units.csv, unit_forms.csv, names.csv) and the raw BCData GitHub copy at ce139aac2d644ecca895e90fc1151f8f1729ae74 (folders 14.7.0en, 14.7.0kr, 14.7.0tw, 15.0.0jp; partial clone by git into the session scratch folder, only the files for the sample). Rules reimplemented for this check from bc-dataset's ID_SCHEME.md, not from its code: unitbuy.csv row = unit_id, index 13 rarity, 50 level cap, 51 plus cap; forms = cell 2 of the unit's nyankoPictureBookData.csv row (unitbuy fallback when there is no row), never more than the stat file's rows; names = first field of each line of Unit_Explanation{N}_{lang}.csv, dropping empty, digit-only, NNN-k placeholder and repeated names; placeholder = each listed form's stat row equals the Cat's (unit001.csv) on the Cat's columns, and no name.

Sampling: Python `random.Random(20261120).sample` of 20 (region, unit_id) pairs over all four regions of site/data/units.json at 578e6ff; `random.Random(20261121).sample` of 5 pairs among units added since ce4c197's list (en 874 was also in the first draw); plus the named cases 76, 155, 324, 471, 714 and 788 in every region, jp 202 and jp 740 to 745. Seeds **20261120** and **20261121**. 54 records in all.

Result: **54 of 54 equal the zip tables** on rarity code, both caps, form count and every form name (and absent units are absent from both). 46 records exist in the raw copy: all 13 absent ones (155 in every region, 788 in en, jp and tw, jp 740 to 745) are placeholders there by the rule above (kr 788 is not: it has Stealth Cat's own stats and names, and the list keeps it); of the 33 listed ones, 28 equal the raw files on every field and 5 differ only where the game changed after 14.7.0 or 15.0.0: three plus caps raised (jp 635 20 to 25, kr 652 50 to 55, jp 202 25 to 30) and two EN renames (76 forms 2 and 3 gained "β", 324 form 1 "Zamboney Cat" to "Cleanerbot Cat"; both match the wiki per the orchestrator's 2026-11-11 spot check). The 8 units added after the raw copy (en 874, jp 848, 862, 876, 880, kr 873, tw 848, 873) are checked against the zips only. As before, this checks the list against its upstream, not against the game; the live BCData files behind the zips were not reachable here.

| Draw | Region | unit_id | List (rarity; level + plus cap; forms; names) | Zip tables | Raw BCData copy | Result |
|---|---|---|---|---|---|---|
| random | en | 435 | 4; 60+70; 2; Li'l Valkyrie; Wind Dancer Valkyrie | equal | equal on every field | match |
| random | en | 518 | 2; 50+0; 2; Akuma Giraffe; Akuma Lion | equal | equal on every field | match |
| random | en | 549 | 4; 60+70; 2; The 6th Angel; 6th Angel Cat | equal | equal on every field | match |
| random | en | 570 | 4; 60+70; 3; Skull Rider Vars; Nightmare King Vars; Halloween Knight Vars | equal | equal on every field | match |
| random | en | 874 | 4; 60+70; 2; (no name); (no name) | equal | not in the copy (added later) | match (tables) |
| random | jp | 17 | 1; 50+0; 3; ネコリンリン; ネコワイルド; イチリンリン | equal | equal on every field | match |
| random | jp | 329 | 2; 50+0; 3; ネコエッグ; ネコエッグ２; ネコエッグ３ | equal | equal on every field | match |
| random | jp | 391 | 3; 50+70; 3; 橘みずき; 橘みずきCC; 野球マン２号CC | equal | equal on every field | match |
| random | jp | 481 | 5; 50+9; 2; 超越科学者ヘヴン博士; 時空科学者アビス博士 | equal | equal on every field | match |
| random | jp | 635 | 1; 50+25; 2; 100万ドルのネコ; 1億ドルのネコ | equal | plus cap 20 at the older version | match (version change) |
| random | jp | 714 | 4; 60+70; 2; 波打ち際の冒険家カンナ; 大海原のダイバーカンナ | equal | equal on every field | match |
| random | jp | 848 | 2; 50+0; 2; ネコ炭治郎; ネコ炭治郎CC | equal | not in the copy (added later) | match (tables) |
| random | jp | 876 | 4; 60+0; 1; (no name) | equal | not in the copy (added later) | match (tables) |
| random | kr | 72 | 4; 60+70; 3; 백호; 분노의 백호; 진노의 백호 | equal | equal on every field | match |
| random | kr | 169 | 4; 60+70; 3; 쿠비루가; 쿠비란파사란; E・쿠비란파사란 | equal | equal on every field | match |
| random | kr | 383 | 1; 50+0; 3; 수수께끼의 가면 우라라; 고양이 가면 우라라; 고양이 가면신 우라라 | equal | equal on every field | match |
| random | kr | 652 | 1; 1+55; 2; 고양이 칠판지우개; 고양이 칠판대장 | equal | plus cap 50 at the older version | match (version change) |
| random | tw | 295 | 2; 50+80; 2; 小焰貓; 魔法少女小焰貓 | equal | equal on every field | match |
| random | tw | 326 | 4; 60+70; 2; 莫比烏斯; 奇蹟調和莫比烏斯 | equal | equal on every field | match |
| random | tw | 873 | 4; 60+70; 2; 搖滾俏喵; 搖滾明星俏喵 | equal | not in the copy (added later) | match (tables) |
| added | jp | 862 | 4; 60+70; 2; 婚礼・服部半蔵; 新郎・服部半蔵 | equal | not in the copy (added later) | match (tables) |
| added | jp | 880 | 4; 60+70; 2; 志々雄真実; 志々雄真実CC | equal | not in the copy (added later) | match (tables) |
| added | kr | 873 | 4; 60+70; 2; 록 꼬꼬미; 록 스타 꼬꼬미 | equal | not in the copy (added later) | match (tables) |
| added | tw | 848 | 2; 50+0; 2; 炭治郎貓; 炭治郎貓CC | equal | not in the copy (added later) | match (tables) |
| named | en | 76 | 4; 60+70; 4; Thundia; Thundia, type β; Divine Thundia β; Ultimate Thundia β | equal | older name form 2 "Divine Thundia", form 3 "Ultimate Thundia" | match (version change) |
| named | jp | 76 | 4; 60+70; 4; 雷神のサンディア; 雷神のサンディアβ; 迅雷神のサンディアβ; アルティメットサンディアβ | equal | equal on every field | match |
| named | kr | 76 | 4; 60+70; 4; 번개의 신・산디아; 번개의 신・산디아β; 천둥의 신・산디아β; 얼티밋・산디아β | equal | equal on every field | match |
| named | tw | 76 | 4; 60+70; 4; 雷神珊迪亞; 雷神珊迪亞β; 迅雷神珊迪亞β; 究極珊迪亞β | equal | equal on every field | match |
| named | en | 155 | absent | absent too | placeholder (2 listed forms equal the Cat's, no name) | match |
| named | jp | 155 | absent | absent too | placeholder (2 listed forms equal the Cat's, no name) | match |
| named | kr | 155 | absent | absent too | placeholder (2 listed forms equal the Cat's, no name) | match |
| named | tw | 155 | absent | absent too | placeholder (2 listed forms equal the Cat's, no name) | match |
| named | en | 324 | 2; 50+0; 3; Curling Cat; Cleanerbot Cat; Green Shell Cat | equal | older name form 1 "Zamboney Cat" | match (version change) |
| named | jp | 324 | 2; 50+0; 3; ネコストーン; ネコクリーナー; ネコカメカー | equal | equal on every field | match |
| named | kr | 324 | 2; 50+0; 3; 고양이 스톤; 고양이 클리너; 고양이 거북 카 | equal | equal on every field | match |
| named | tw | 324 | 2; 50+0; 3; 冰壺貓; 地板清潔機器貓; 貓咪烏龜車 | equal | equal on every field | match |
| named | en | 471 | 4; 60+70; 2; Heracrist; Perfect Heracrist | equal | equal on every field | match |
| named | jp | 471 | 4; 60+70; 3; ヘラクライスト; 完璧ヘラクライスト; ブラックライスト | equal | equal on every field | match |
| named | kr | 471 | 4; 60+70; 2; 헤라클라이스트; 퍼펙트 헤라클라이스트 | equal | equal on every field | match |
| named | tw | 471 | 4; 60+70; 2; 耶穌大力士; 完美耶穌大力士 | equal | equal on every field | match |
| named | en | 714 | 4; 60+70; 2; Coastal Explorer Kanna; Deep-Diver Kanna | equal | equal on every field | match |
| named | kr | 714 | 4; 60+70; 2; 비치 다이빙 모험가 칸나; 테크니컬 다이버 칸나 | equal | equal on every field | match |
| named | tw | 714 | 4; 60+70; 2; 岸邊冒險家佳奈; 大海潛水家佳奈 | equal | equal on every field | match |
| named | en | 788 | absent | absent too | placeholder (2 listed forms equal the Cat's, no name) | match |
| named | jp | 788 | absent | absent too | placeholder (2 listed forms equal the Cat's, no name) | match |
| named | kr | 788 | 1; 50+0; 2; 상자 고양이; 깜짝상자 고양이 | equal | equal on every field | match |
| named | tw | 788 | absent | absent too | placeholder (2 listed forms equal the Cat's, no name) | match |
| named | jp | 202 | 1; 50+30; 2; ネコ小籠包; ネコ大籠包 | equal | plus cap 25 at the older version | match (version change) |
| named | jp | 740 | absent | absent too | placeholder (2 listed forms equal the Cat's, no name) | match |
| named | jp | 741 | absent | absent too | placeholder (2 listed forms equal the Cat's, no name) | match |
| named | jp | 742 | absent | absent too | placeholder (2 listed forms equal the Cat's, no name) | match |
| named | jp | 743 | absent | absent too | placeholder (2 listed forms equal the Cat's, no name) | match |
| named | jp | 744 | absent | absent too | placeholder (2 listed forms equal the Cat's, no name) | match |
| named | jp | 745 | absent | absent too | placeholder (2 listed forms equal the Cat's, no name) | match |

Whole list: since build_units.py on the zips gives the committed units.json byte for byte (E2), every record of the list equals the zip tables, not only the sample.

## E4. Headline claims and the choices they rest on

Every number in the README is inside a claim marker (`tools/claims.py --lint-numbers` finds only "30" in a heading, "3" seconds in the server example and "2.0" in the licence name). Counts recomputed from site/data/units.json and from the ce4c197 list agree with the README table and with the builder's before and after table.

| Claim (README, ACCURACY) | Choice it rests on | Varied to | Result | Survives? |
|---|---|---|---|---|
| Units: EN 874, JP 870, KR 875, TW 874 | bc-dataset leaves out placeholder IDs (D-61, D-66) | keep them | EN 876, JP 882, KR 876, TW 876 | survives as "units in the data list"; the README says completion counts the list, and ACCURACY "Known limits" names the placeholder rule |
| same | count every listed unit | Cat Guide flag (picture book cell 0 = 1), only readable here at EN, KR, TW 14.7.0 and JP 15.0.0 | EN 708 of the 824 listed units that version has (50 later units unknown, 38 of them named); JP 796 of 825; KR 728 of 825; TW 730 of 824 | does not survive as "cats you can collect"; disclosed by caveat completion-counts-all and on screen (M3, open by design) |
| Forms: EN 2155, JP 2153, KR 2157, TW 2154 | form rule = picture book count capped by stat rows (D-60, D-66) | the earlier name-based rule (D-18) on the same units | EN 2160 (+5: 479, 567, 673, 714), JP 2156 (+3: 202, 673), KR 2163 (+6), TW 2160 (+6) | does not survive a change of rule; disclosed by caveat form-list-derived. The wiki agrees with the new rule for en 714 and jp 202 (orchestrator's reading) |
| Units with no name: EN 119, JP 30, KR 104, TW 95 | a unit counts only if every form is unnamed | a unit with any unnamed form | EN 119, JP 31, KR 104, TW 97 (unnamed forms: 229, 39, 197, 170) | survives as stated ("no name in the data") |
| Completion percentage | owned over every listed unit, floored to one decimal (`percent`) | Cat Guide denominator; rounding | a full Cat Guide collection in EN shows about 85.3% to 86.7% (746 to 758 of 874); floor means 873 of 874 shows 99.8%, never 100% early | survives as defined on screen ("Counted over every unit in the data list"); not the game's number |
| Game versions EN, KR, TW 15.6.1, JP 15.7.2 | newest BCData folders at Forgejo commit 8644713 | the game's current version | wiki: 15.7 international since 2026-10-27, 16.0 Japan since 2026-11-09 | survives as worded ("the newest versions in BCData when bc-dataset last fetched it"); Q7 and the launch checklist now say the list is behind (e2) |
| Statuses: 8 single-source, 2 unverified, 0 cross-checked | bc-dataset's registry, copied by design (D21, D32) | the zips' `_columns.csv` and docs/inputs/bc-dataset/columns.yml | equal for every mapped field in every region; the registry's 20 `cross-checked*` columns are stat and spawn columns this app does not use | survives. The labels would change only if bc-dataset counted the orchestrator's 20-unit wiki sample (rarity 20 of 20, forms 20 of 20) as a second source for these columns, which is bc-dataset's call |
| Each field's label in the app ("How sure is each value?") | `field_status` per region | checked in Chromium | 7 rows, five `single-source`, two `unverified`, each with its one-line meaning | survives |

## E5. Saved progress across the data change (headless Chromium, 360x740, touch)

Saves: a backup made by the ce4c197 model.js on the ce4c197 list (a scratch script, not the repo's fixture), with four profiles: EN (59-character name, notes on 5 units: 155 owned and 788 wishlisted, which the new list drops; 714, 673, 479 and 567 with forms the new list lacks; 449 gaining a form; 0 with level 50 +10; 76 and 324 renamed), JP (notes on 4 units: 202 losing form 2; 497 and 740 dropped, 740 with a level; 745 wishlisted; 401 gaining a form; 471 at 3 forms), KR (635, 648 losing a form; 788 kept), TW (77, 622 losing a form; 155 dropped). The same address served the site as committed at ce4c197, then at 578e6ff; the comparison covers owned, forms, level, plus_level, wishlist and note of every saved unit.

- A, no service worker: imported on the old site (every value kept), then the new site loaded. One banner held one sentence per changed profile (EN: 2 archived, 5 forms on #479, #567, #673, #714; JP: 3 archived, #202; KR: #635, #648; TW: 1 archived, #77, #622). A second load showed nothing again. Each unit names its hidden forms ("Also saved: form 2, which this list does not have"); the profile notice lists them; "Archived" shows 155 and 788 with their notes. The exported backup kept every value; archived flags en 155, 788; jp 497, 740, 745; tw 155; data versions updated. owned.json (EN 19 entries, JP 8) validates against schemas/owned.schema.json and names only listed forms; its message counts 5 hidden forms and 1 owned archived unit, which with the 19 entries accounts for every tick. The CSV keeps every row, hidden forms and notes included.
- Corrupted imports on the new site, each refused with a plain message and the saved data unchanged (exports before and after equal): truncated JSON, a level of "fifty", region "xx", plain text, no profiles, format 9.0.0. A file with a byte-order mark and a NUL in a note is a valid backup and was imported.
- B, the old backup imported straight into the new site: the import message carries the same per-profile notes; the export kept every value.
- C, installed copy (service worker, `cache-control: max-age=600` as on GitHub Pages): the old app installed and controlling, backup imported, then the new site published. First load: the old cached code runs with the new list (data is network first), archives correctly and shows only the last profile's old-style note (TW); then "Reload now" appeared, the new worker took over (one cache left, bc-checklist-bf8ce3ff6ac7b2e2), and the new code shows the hidden forms. Every value kept. With the server down, a reload still showed the new list and the saved data.
- D, offline before the update: the installed old copy, server down, kept working with the old list (footer b584f08) and exported every value; online again, it updated as in C.
- No request went to another origin in any run.

## E6. The site at 360 px and 1280 px

17 profiles (the four above plus 13 with 58 to 60-character names, spaced and unbroken, one with 1,000-character unbroken notes). At both widths, no horizontal scroll and no element past the right edge (45 checks): start, after import with the long banner, the unbroken-name profile, the archived view and a unit's details with the 1,000-character notes, the three longest unit names in each region with their details open (for example kr #582 "하츠네 미쿠CC MAGICAL MIRAI 2020 오사카", jp #583 "初音ミクCC マジカルミライ2020東京"), the status table and the add-profile form. Keyboard at 360 px: 60 Tab stops from page load, each visible with a 3 px outline, none on the hidden file input; Enter on a form chip toggles it and keeps focus. Offline after the first load: the reload shows the list, the 17 profiles and the footer. 0 requests to other origins, no console errors.

## E7. Legal and content sweep of ce4c197..HEAD

| Check | Result |
|---|---|
| Raw game files, dumps | none. site/data/units.json (1.5 MB) holds names and numbers derived by bc-dataset; fixtures/bc-dataset are 30-unit cuts of the zip tables; fixtures/saves is a backup with SYNTHETIC names and notes; docs/inputs samples are bc-dataset's 20-row samples. The re-derivation's raw files stayed in the scratch folder |
| Assets | no binary file in the diff; no image, audio or font |
| Descriptions or story text | none; longest shipped string is a 31-character unit name |
| Secrets | none (token, key and private-key patterns over the diff; ship-check passes) |
| Personal data | none beyond the identity block (name, GitHub, ORCID in CITATION.cff); no employer; profile names and notes in fixtures are SYNTHETIC |
| Commit addresses | author and committer `Andrew Morrissey <77601626+ASM-21@users.noreply.github.com>` on all 47 commits, including this audit's five |
| Non-affiliation text | verbatim in README, NOTICE, the site footer and docs/TAKEDOWN.md |
| docs/TAKEDOWN.md | present, plain, names issues and the GitHub profile |
| fieryhenry's credit | his words ("game data sourced from BCData ... which is hosted by fieryhenry ...", both addresses) where the data is shown (the site footer, static HTML, so it shows without JavaScript; README; ACCURACY) and where it is shipped (site/data/PROVENANCE.json next to units.json, written by build_units.py so a refresh keeps it; NOTICE). His suggestion used link text; the repo writes the address in brackets after each name, which he allowed ("or something to that effect") |
| NOTICE | lists live BCData at 8644713 (no licence, credit asked), bc-dataset f48d1eb, the wiki and BCSFE-Python as bc-dataset uses them; no new upstream read by this repo |

## E8. Decisions, statuses and open items (read after the checks above)

Every change after ce4c197 has a decision with a basis: D52 (rebuild), D53 (saved progress), D54 (credit), D55 (region test), D56 (360 px), D57 (unit 673); bbb10e8 is an input copy. Their facts hold: renamed forms on kept units en 43, kr 22, tw 12, jp 0; kept units with fewer forms en 4, jp 2, kr 5, tw 5; plus caps raised on 23 units per region, none lowered; no rarity code or level cap changed; en and kr list the same form count for every shared unit, en and jp do not; 4 of 6 saves tests fail on the old model.js; the credit test checks all four places. D55 widens one test from en-and-kr to en-and-any-region because en and kr now agree; it still checks the spec's edge case on real data, so it is not weakened. Every status in docs/ACCURACY.md has evidence in the zip registry, docs/inputs and units.json; one evidence pointer was wrong (e1, fixed). docs/PROGRESS.md still starts with `Status: STAGE 3 COMPLETE`. B1 and B2 are open with exact steps in docs/LAUNCH_CHECKLIST.md (blocker 1, now asking for a fresh fetch) and docs/HUMAN_VERIFICATION.md (steps 1, 2, 7).

## E9. Findings

### Blockers (carried, open)

- **B1.** The list is an unpublished snapshot (`tag` null, `source_commit` f48d1eb) and already one minor version behind the game (e2). Needs bc-dataset tagged releases built from a fresh BCData fetch, then the refresh workflow's pull request (docs/LAUNCH_CHECKLIST.md blocker 1, docs/FIRST_RUN_CHECKLIST.md item 0).
- **B2.** Nothing has run on a real phone. Needs docs/HUMAN_VERIFICATION.md steps 1, 2 and 7 on one Android and one iPhone browser.

### Minor, fixed

**e1. ACCURACY cited the wrong browser check. Fixed in 54aabf4.** The rule row "A dataset update keeps saved data ... ticked forms ... named on screen, and the app says what changed" (added in 5006179) gave "browser check in SELF_CHECK.md" as evidence; that check is from 2026-10-23 and predates both features. Reproduce: `git log --format='%h %ad' --date=short -- docs/SELF_CHECK.md` lists only c119fcd (2026-10-23), before 6fb46f6. Now it points to E5 here. Docs only.

**e2. The docs did not say the list is behind the game. Fixed in c35bb1f.** Q7 said the versions were "not compared with the game here", and launch blocker 1 asked only for tagged releases. The orchestrator's wiki reading (captures/2026-11-09-wiki-checks.md, Game_Updates revision 516670) dates 15.7 internationally to 2026-10-27 and 16.0 in Japan to 2026-11-09, so releases tagged from the f48d1eb tables would launch a list missing a version of cats. Q7 now records it; blocker 1 asks for releases built from a fresh BCData fetch. Docs only; the wiki reading is the orchestrator's, not an in-game check.

**e3. Human step 7 would report a false failure. Fixed in 8996506.** It said to press "Reload now" and then look for a notice naming archived units. In run C the archive note appears once, on the first load with the new list (run by the installed code, before "Reload now"), and not after the reload. Reproduce: run C above, or reason from main.js `start()`: a profile already reconciled to the new list's version gets no new note. The step now says where and when to look. Docs only.

### Nits

- **n4. The 360 px test is skipped in CI. Fixed in docs in a486c85.** tests/js/layout.test.js needs Playwright, which CI does not install (D56), so CI never checks the phone layout and the first run shows `skipped 1`. FIRST_RUN_CHECKLIST item 1 now says so and names the two ways to check it. The test itself is honest (skips with a note, never passes).
- **n5. Installed copies of the ce4c197 code show one note on the first load. Open.** In run C the old cached code shows only the last profile's note, and after "Reload now" the new code has nothing to say about the other profiles' archived units (they are already reconciled). No data is lost; "Archived" lists them. This affects only copies installed before 6fb46f6, and none is public (the site is not published), so after launch every installed copy runs the fixed code. Not fixable in the new code without recording unseen changes, which is a feature.
- **n6. A few ACCURACY and HUMAN_VERIFICATION examples are not claim markers. Open.** For example "Heracrist (471) has 2 forms in en, kr and tw and 3 in jp" (true at 578e6ff, E3). README is clean; these are examples a refresh could make stale. Same kind as n1 from the first delta audit.

Not findings, noted: Playwright's `serviceWorkers: "block"` makes `register()` resolve to nothing, and main.js then logs "Cannot read properties of undefined (reading 'waiting')"; real browsers resolve a registration or reject, so the app is fine. The importer refuses a 61-character profile name (my first save had one); the app's own create field and Rename both cap names at 60, so the app cannot write such a backup.

## E10. Fixes

| Commit | Finding | Test |
|---|---|---|
| 54aabf4 | e1 | docs only; `make claims` still passes |
| c35bb1f | e2 | docs only |
| 8996506 | e3 | docs only |
| a486c85 | n4 | docs only |
| the commit that adds this section | this section; ACCURACY, ROADMAP, LAUNCH_CHECKLIST blocker 2 and PROGRESS no longer call the rebuild unaudited | docs only |

No fix changed a number, a status, the data or the scope. Final run, from a fresh clone of the commit that adds this section: `make verify` and `make ship-check` both pass (pytest 303 passed, 2 skipped; node --test 85 pass; claims ok, 52 markers, 8 caveats).

## E11. Still open

- B1 and B2 (E9), outside this repo.
- n5 and n6 above.
- Carried from the earlier audits, unchanged: M3 (completion counts every listed unit until bc-dataset publishes a Cat Guide flag, Q13); m7 (small checkboxes, check on a phone); d8 (ship-check `inputs` exemption by folder name); d9 (confirm battlecatsinfo issue 50's wording); d10 (unit ID, form and game version status cells come from docs/inputs, which a refresh does not update; today they match, because bbb10e8 recopied the inputs); n1 to n3. m4 (form counts of en 714 and jp 202) is settled in the data by bc-dataset's new rule, which the wiki supports per the orchestrator's reading; it still needs the in-game look in HUMAN_VERIFICATION step 4.
- Upstream: bc-dataset's own delta audit of its D-54 to D-68 has not run (Q16); if it changes the tables, the inputs are recopied and the list rebuilt. bc-dataset D-61 (placeholders left out) is a default that awaits Andrew there.

## E12. For a human or a browser

1. Andrew: B1, with releases built from a fresh BCData fetch (docs/LAUNCH_CHECKLIST.md blocker 1).
2. A person with phones: docs/HUMAN_VERIFICATION.md steps 1, 2 and 7 (B2), and step 4 for en 714, jp 202 and jp 471.
3. Andrew, in bc-dataset: accept or change D-61 (placeholder units left out). If they are published with a flag instead, saved entries for them return from "Archived" on their own.
4. Andrew: d9 (open battlecatsinfo issue 50 and confirm the quoted wording) and Q12 (GitHub name search), as before.
5. Any machine with Playwright: `make verify` after a change to site/app.css or the page layout, since CI skips tests/js/layout.test.js (n4).

# Post-audit changes (after the delta audit)

Made after the delta audit below, whose last audited commit is ce4c197 (the commit that added that audit's section). None of these has been audited. Open blockers B1 and B2 stay open: B1 needs tagged bc-dataset releases (the data is now current, but still an unpublished snapshot), and B2 is Andrew's phone check.

| Commit | By | Change | Decision |
|---|---|---|---|
| bbb10e8 | orchestrator | docs/inputs/bc-dataset copied from bc-dataset f48d1eb: live game data, EN, KR and TW 15.6.1 and JP 15.7.2 (before: 14.7.0, and JP 15.0.0) | none (inputs) |
| 07f536b | builder | site/data/units.json and PROVENANCE.json rebuilt with build_units.py from the dev-only zips; service worker VERSION bumped; real fixtures remade (fixtures/bc-dataset/en-15.6.1, jp-15.7.2) and tests pointed at them; claim markers rewritten by `make claims` | D52, D55 |
| 6fb46f6 | builder | Saved progress across a data change: ticked forms the list lacks are named on the unit and in the data notice; import and load say what changed for every profile; owned.json counts owned archived units it leaves out; a backup made on the old list (fixtures/saves/) with tests | D53 |
| 5006179 | builder | BCData credit in the app footer, README, NOTICE and the PROVENANCE.json note (written by build_units.py); docs updated for the new data version, form rule and placeholder rule | D54 |
| d5d76bf | builder | This list, and the matching list and resume prompt in docs/PROGRESS.md | none |
| f806605 | builder | Fixed the profile picker that widened the page at 360 px (found below): `.field` and `.row-wrap` children may shrink; the picker's title and options keep the full name; tests/js/layout.test.js in headless Chromium, failing on the old CSS, skipped where Playwright is not installed | D56 |
| the commit that adds these two rows | builder | docs/ACCURACY.md: names are shown as each region's game files hold them, unit 673 as the example; these rows and docs/PROGRESS.md | D57 |

Counts before (bc-dataset b584f08) and after (f48d1eb), from site/data/units.json:

| Region | Game version | Units | Forms | Units with no name |
|---|---|---|---|---|
| en | 14.7.0 to 15.6.1 | 830 to 874 | 2062 to 2155 | 114 to 119 |
| jp | 15.0.0 to 15.7.2 | 837 to 870 | 2080 to 2153 | 36 to 30 |
| kr | 14.7.0 to 15.6.1 | 830 to 875 | 2063 to 2157 | 99 to 104 |
| tw | 14.7.0 to 15.6.1 | 830 to 874 | 2062 to 2154 | 90 to 95 |

Upstream changes checked in the rebuilt list (D52): placeholder IDs left out, 155 everywhere, 788 in en, tw and jp (kr keeps it), jp 497 to 500 and 740 to 745; en 714 and jp 202 at 2 forms; Heracrist 471 at 2 forms in en, kr and tw and 3 in jp; en 76 form 2 "Divine Thundia β" and en 324 form 1 "Cleanerbot Cat"; 45 or 46 new units per region; plus-level caps raised on 23 units per region, none lowered; no rarity code or level cap changed; every status still `single-source`.

Builder checks (not an audit): `make verify` and `make ship-check` pass from a fresh clone of 5006179 (pytest 303 passed, 2 skipped; node --test 84 pass; claims ok, 52 markers, 8 caveats). A browser check (Playwright, Chromium, 360x740) imported the old-list backup (fixtures/saves/) into the site as committed at ce4c197, then served this site at the same address: (A) load with no service worker: one note per changed profile, nothing repeated on the next load, forms the list lacks named on the unit; (B) import into the new site: the same notes; (C) installed copy: the old cached code runs once with the new list, then "Reload now" swaps the cache and the new code shows the notice; offline reload works. In every run the exported backup kept every saved value, and no request went to another origin. The scripts read only repo files and stayed in the session scratch folder.

Found by the builder's checks (for the delta audit):

- **Profile picker wider than a phone. Fixed in f806605 (D56).** The profile select grew to its longest option; with the fixture's 38-character profile names it is 371 px wide on a 360 px screen, so the page scrolls sideways. Same on the site at ce4c197; names may be 60 characters. Not caused by this change. The fix lets the picker's field shrink (`min-width: 0`); tests/js/layout.test.js checks 360 px with two 60-character names.
- **Old installed copies, first load.** Until the player presses "Reload now", the cached old app code runs with the new list (data is fetched network first). It archives units correctly but shows only the last profile's note and nothing about forms; the new code then shows the forms in its notice. No data is lost.
- **Odd upstream name, not new. Explained (D57).** Unit 673 has one form in every region, named ネコチーター (Japanese) in the en, kr and tw data as well; the old list had the same name with 3 forms. The suite orchestrator found the name in the EN game file itself (BCData 14.4.0en resLocal/Unit_Explanation674_en.csv), so the data is right as it is; docs/ACCURACY.md says names are shown as each region's files hold them.
- d10 from the delta audit: the registry-based status cells now match the list, because bbb10e8 recopied the inputs with the data. The design gap stays.

# Delta audit: post-audit changes

Run by a fresh Claude session that neither built nor first audited this repo, on 2026-11-05 and 2026-11-06 (UTC), in a cloud sandbox behind an egress proxy. Scope: every commit from 3c6c89e (end of the Stage 3 audit) to b14d04c: 740a246, 3d68b08, 0159a45, 6f5cfb3, 38ca455, e3acc9b, 0cda068, 8103de4, 2fece4b, a7871da, b14d04c. The builder's claims about them were treated as unverified; docs/DECISIONS.md and docs/PROGRESS.md were read only after the code, data and docs checks. Fixes: 4512e51, 1b68d2c, 01c8e90, plus the commit that adds this section (the commit after 01c8e90).

## Summary

Verdict on the changes: **sound; keep them.** Each change does what its commit says. The unit list rebuilt from bc-dataset b584f08 matches the raw BCData files on every sampled record and bc-dataset's tables on every record, its unit records are identical to the audited 17e5326 build, and its status and independence flags equal bc-dataset's registry. The app shows the new statuses with their one-line meanings, and `cross-checked*` still renders correctly when data carries it. The defects were in tests and in docs the changes left stale; all clear ones are fixed. **The ship verdict does not change: do not ship yet. B1 (a tagged bc-dataset release from current data) and B2 (phone checks) still stand.**

Counts by severity: blocker 0 new (B1 and B2 carried over, both open), major 0, minor 10 (7 fixed, 3 open), nit 3 (open).

Top risks:

1. The statuses now rest on a third party's statement. D49 (every game fact `single-source`) follows battlecatsinfo's answer on its issue 50, which this sandbox could not open (minor d9). The change only lowers statuses, so a wrong reading would make the app too cautious, not too confident.
2. Three ACCURACY and README status cells (unit ID, form number, game version) come from the docs/inputs copy of bc-dataset's registry, not from the list the refresh workflow builds. After a refresh they can lag until the inputs are recopied (minor d10).
3. The ship-check size exemption from D50 covers any folder named `inputs`, not only docs/inputs (minor d8).

Needs a human: confirm the issue 50 statement (d9); B1 and B2 as before; Q12 name search (docs/LAUNCH_CHECKLIST.md).

## D1. Fresh clone: make verify and make ship-check

| Clone of | `make verify` | `make ship-check` |
|---|---|---|
| b14d04c (scope head) | pass: ruff clean; pytest 300 passed, 2 skipped (bc-template only); node --test 78 pass; schemas ok (6 schemas, 21 data files; warning that tests/golden has no cases); data dictionary current; claims ok (52 markers, 8 caveats); examples ok (5 commands); site offline check ok; social preview ok | pass |
| 01c8e90 (after the fixes) | pass: pytest 301 passed, 2 skipped; node --test 78 pass; claims ok (52 markers, 8 caveats) | pass |

An earlier pass on e3acc9b (before 0cda068 to b14d04c arrived) also passed both. No failures.

## D2. Each change checked

| Commit | Claim | Checked | Test | Result |
|---|---|---|---|---|
| 740a246, 0cda068 | Orchestrator copies of bc-dataset inputs (04eb5bc, then b584f08) | All 141 files in docs/inputs/bc-dataset match the sha256 in its PROVENANCE.json; dev zips match their listed sha256 | none needed (inputs) | holds. Not in the "Post-audit changes" list (nit n2) |
| 3d68b08 | units.json 1.1.0 carries `independence_unproven`; app shows `cross-checked*`; rebuilt from 04eb5bc with the same unit records | Builder reads the flag, treats a registry without it as unproven, refuses a flag on a non-cross-checked status; `statusLabel` reads a missing object or key as `cross-checked*`; unit records at 04eb5bc equal the 3c6c89e build in all four regions | tests/test_build_units.py (3 tests), tests/js/model.test.js, tests/test_units_data.py | holds. The gate's new rule in validate_units had no test and the registry test skipped form_name (d1, fixed) |
| 0159a45 | Status cells and counts in ACCURACY and README come from `make claims`; cross-checked* explained | claims/checklist.py reads units.json (one label for all regions or an error) and the registry for unit_id, form and game_version; counts recomputed by hand: 0 / 0 / 0 / 8 / 2 at b14d04c, right | `make claims` | holds; registry-sourced cells can lag a refresh (d10) |
| 6f5cfb3 | D47 records the plus_level decision | DECISIONS D47, STAGE2_REPORT item 5; owned.json schema unchanged (plus_level optional) | existing owned.json tests | holds |
| 38ca455 | NOTICE lists battlecatsinfo and the nyanko crate via bc-dataset | Pins equal bc-dataset's registry (4baf8c1b, 9597acbc); "no longer counts nyanko" matches registry `verification_rule` and bc-dataset RECON (D-29) | none needed | holds; README credits did not follow (d6, fixed) |
| 8103de4 | battlecatsinfo is not a second source; rebuilt from b584f08; every status single-source | Registry at b584f08 has no `cross-checked` column and every `independence_unproven` false; `verification_rule.independent_sources` is only `bcu`; units.json field_status and flags equal the zip registry and docs/inputs copy for all mapped fields in all regions; unit records equal the 3c6c89e build | tests/test_build_units.py (cross-checked* still carried when a registry says so), tests/js/model.test.js (asterisk on a SYNTHETIC copy) | holds; basis not readable here (d9) |
| a7871da | ship-check allows folders named `inputs` (D50) | Only file over 256 KB under docs/inputs is columns.yml (314 KB), a column registry, not game data; exemption is by folder name | none | holds; broader than needed (d8) |
| 2fece4b, b14d04c, e3acc9b | AUDIT.md list entries | Commit ids and descriptions match the commits | none needed | holds |

### Records re-derived from raw sources

Raw source: BCData GitHub copy at ce139aac2d644ecca895e90fc1151f8f1729ae74, partial clone in the session scratch folder (nothing committed). Rules as in section 3 below: unitbuy.csv row = unit_id (index 13 rarity, 50 level cap, 51 plus cap); names from `Unit_Explanation{unit_id+1}_{en,ja,ko,tw}.csv` first field; forms by bc-dataset's rule in its ID_SCHEME.md, reimplemented independently for this check.

Sampling: Python `random.Random(20261105).sample` of 12 (region, unit_id) pairs over all regions of site/data/units.json, plus `random.Random(20261105).sample` of 3 jp unit_ids because the first draw had none. Seed **20261105**. Run against site/data/units.json at b14d04c.

| Region | unit_id | rarity raw / json | max level | plus level | forms raw / json | Names in json | Result |
|---|---|---|---|---|---|---|---|
| en | 402 | 2 / 2 | 50 / 50 | 0 / 0 | 3 / 3 | Shinji & Cat; Plug Suit Shinji; Plug Suit Shinji Black | match |
| en | 527 | 2 / 2 | 50 / 50 | 0 / 0 | 3 / 3 | Slime Cat; Jellycat; Jelly Dumpling Cat | match |
| en | 618 | 4 / 4 | 60 / 60 | 70 / 70 | 3 / 3 | Shiro Amakusa; Wargod Amakusa; Immortal Amakusa | match |
| en | 695 | 2 / 2 | 50 / 50 | 0 / 0 | 2 / 2 | Killer Tank Cat; True Killer Tank Cat | match |
| jp | 131 | 3 / 3 | 50 / 50 | 70 / 70 | 2 / 2 | 2 of 2 equal | match |
| jp | 697 | 2 / 2 | 50 / 50 | 0 / 0 | 3 / 3 | 3 of 3 equal | match |
| jp | 819 | 2 / 2 | 50 / 50 | 0 / 0 | 2 / 2 | 2 of 2 equal | match |
| kr | 13 | 1 / 1 | 50 / 50 | 0 / 0 | 3 / 3 | 3 of 3 equal | match |
| kr | 68 | 3 / 3 | 50 / 50 | 70 / 70 | 3 / 3 | 3 of 3 equal | match |
| kr | 809 | 2 / 2 | 50 / 50 | 80 / 80 | 2 / 2 | 2 of 2 equal | match |
| tw | 21 | 1 / 1 | 50 / 50 | 0 / 0 | 3 / 3 | 3 of 3 equal | match |
| tw | 96 | 3 / 3 | 50 / 50 | 0 / 0 | 3 / 3 | 3 of 3 equal | match |
| tw | 294 | 2 / 2 | 50 / 50 | 80 / 80 | 2 / 2 | 2 of 2 equal | match |
| tw | 732 | 5 / 5 | 50 / 50 | 0 / 0 | 1 / 1 | no name (null) | match |
| tw | 780 | 2 / 2 | 50 / 50 | 0 / 0 | 2 / 2 | 2 of 2 equal | match |

15 of 15 match on every field, including the form count. Whole-list check against the b584f08 zip tables (units, unit_forms, names with entity_type `unit_form`): 0 mismatches in 830 / 837 / 830 / 830 units. As before, this checks the list against its upstream, not against the game.

### Independence map against bc-dataset's registry

For rarity_code, max_level, max_plus_level, form_name (`names.name`) and forms (`units.form_count`), `field_status` and `independence_unproven` in every region equal both the zips' `_columns.csv` and docs/inputs/bc-dataset/columns.yml (schema 1.1.0, 150 columns each, 0 disagreements). Every value is `single-source` with the flag false; the registry has no `cross-checked` column at all. in_cat_guide and rarity_label stay unmapped and `unverified`.

### The app (Playwright, /opt/pw-browsers Chromium, 360x740, touch, served by `python -m http.server`)

- No horizontal scroll at start, with the list, with the status table open and with a unit's details open (scrollWidth 360 = clientWidth).
- "How sure is each value?" lists 7 values, each with its status and meaning: five `single-source` ("from one source only") and two `unverified`. Cap lines read "Cap in the data: 20 (single-source)." and the over-cap warning names `single-source`.
- `cross-checked*` cannot appear with the real data (nothing is cross-checked). On a copy of the site whose units.json marks rarity code and level cap `cross-checked` with the flag true and the plus cap with the flag false, the table shows `cross-checked*` with "two sources agree, but they are not shown to be independent of each other", `cross-checked` with "two independent sources agree", and the cap line and warning carry the asterisk.
- Keyboard: from page load, Tab reaches the skip link, name, region and "Create profile"; Enter creates the profile; Enter on a form chip toggles it and keeps focus. 40 further Tab stops all show a 3 px outline; none lands on the hidden file input.
- Network: 18 requests, 0 to another origin; no console errors.
- Export, clear IndexedDB and localStorage, import, export again: the profiles are identical. The browser's owned.json export passes schemas/owned.schema.json.
- Offline: after the service worker took control, an offline reload showed the saved collection and the footer "unpublished bc-dataset snapshot b584f08".

## D3. Docs

- README numbers: `tools/claims.py --lint-numbers` finds only "30" (heading), "3" (seconds in the example) and "2.0" (licence name), as in the first audit. Every count and status is in a claim marker.
- Stale statements found and fixed: listed under d3 to d7.
- docs/LAUNCH_CHECKLIST.md now matches the repo: blocker 1 names snapshot b584f08, item 2 records that the M2 label question is settled (D46, D49) and points here; blocker 3 (phones) unchanged; Q12 still open.
- User-facing text: docs/ACCURACY.md named who decided; now it says why in players' terms and points to docs/DECISIONS.md (d2). DATA_MODEL.md has two older "Andrew's decision of 2026-10-22" mentions from Stage 2, outside this delta; left as they are.

## D4. Decisions and statuses

Every post-audit change has a recorded decision with a basis: D46 (cross-checked*), D47 (plus_level), D48 (04eb5bc rebuild), D49 (relabel after issue 50), D50 (ship-check), plus D51 added by this audit (d7). Each status in docs/ACCURACY.md has evidence in bc-dataset's registry (sources per column, `verification_rule.independent_sources` = bcu only, battlecatsinfo listed as a consistency check) and in units.json. docs/PROGRESS.md still starts with `Status: STAGE 3 COMPLETE`.

## D5. Findings

### Minor, fixed

**d1. Two parts of 3d68b08 had no test. Fixed in 4512e51.** validate_units' new rule (a flag on a status other than cross-checked is an error) was untested, and tests/test_units_data.py compared flags with the registry for four fields but not form_name. Reproduce on b14d04c: replace that rule's condition with `False`; the whole suite still passes. Tests: tests/test_contracts.py::test_independence_flag_on_a_status_other_than_cross_checked_is_an_error (fails with the rule removed, checked), and form_name added to tests/test_units_data.py::test_independence_flags_equal_the_inputs_registry.

**d2. docs/ACCURACY.md named who decided. Fixed in 1b68d2c.** The `cross-checked-star` caveat said "Andrew's rule of 2026-10-31" (from 3d68b08, kept in 8103de4). Now: "A program that learned from another is not a second source", with a link to DECISIONS D46 and D49.

**d3. Launch and first-run steps named the old snapshot. Fixed in 01c8e90.** docs/LAUNCH_CHECKLIST.md blocker 1 and docs/FIRST_RUN_CHECKLIST.md item 0 named commit 17e5326; LAUNCH_CHECKLIST item 2 still said "Andrew to decide on the cross-checked label". Reproduce: `grep -n 17e5326 docs/LAUNCH_CHECKLIST.md docs/FIRST_RUN_CHECKLIST.md` on b14d04c.

**d4. CHANGELOG had no entry for the post-audit changes. Fixed in 01c8e90.** units.json schema 1.1.0, the relabel and the rebuilds were missing, and "Added" named snapshot 17e5326 as current. A "Changed (after the Stage 3 audit)" block now lists them.

**d5. OPEN_QUESTIONS and PROGRESS predated D46 to D50. Fixed in 01c8e90.** Q3 said form names are cross-checked and Q4 that the caps are cross-checked; Q13 named only 17e5326; Q16 said bc-dataset's audit was unfinished; PROGRESS listed "decide on the cross-checked label" as a launch blocker.

**d6. README credits left out battlecatsinfo. Fixed in 1b68d2c.** The README caveat names battlecatsinfo as the program whose agreement counts as one source, but the credits named only BCU and the nyanko crate (which bc-dataset no longer counts, per NOTICE). Credits now say BCU is the source, battlecatsinfo a consistency check, nyanko read for understanding.

**d7. Two status changes had no recorded basis. Fixed in 01c8e90 (D51).** D48 and D49 list the units.json fields that changed, but not ACCURACY's registry-sourced rows: unit ID went cross-checked, cross-checked*, single-source; form number went cross-checked to single-source at 04eb5bc. Reproduce: compare `git show 3c6c89e:docs/ACCURACY.md` with HEAD and search DECISIONS for either change.

### Minor, open

**d8. The D50 exemption is wider than its reason.** tools/ship_check.py matches `allowed_data_dirs` by folder name anywhere in a path, so a large file in any folder named `inputs` (for example a future site/inputs/) would pass the size check. Today the only such folder is docs/inputs. Not fixed: narrowing it means path-based matching in the template's tool, a change to a shared interface (CLAUDE.md section 7), not a clear defect fix. Low risk; ship-check's other checks (media, secrets, external URLs) still apply there.

**d9. The basis for D49 could not be read here.** https://github.com/battlecatsinfo/battlecatsinfo.github.io/issues/50 is quoted in NOTICE, README, ACCURACY and DECISIONS, but this sandbox reaches github.com only through git, and a WebFetch of the page was not permitted. Needs a human: open the issue and confirm that battlecatsinfo's main developer said most formulas were referenced from Battle Cats Ultimate early on. If the wording differs, fix the paraphrase; the statuses only went down, so the app errs on the cautious side either way.

**d10. Three status cells can lag a data refresh.** claims/checklist.py takes unit ID, form number and game version statuses from docs/inputs/bc-dataset/columns.yml, which the refresh workflow does not update; the other cells come from units.json, which it does. After a refresh from a release whose registry differs, `make claims` would still pass with the old cells. Not fixed: choosing which registry is authoritative for docs is a design change. Recopy docs/inputs with each refresh (docs/FIRST_RUN_CHECKLIST.md item 0 is where a person would notice).

### Nits, open

- n1. Schema and DATA_DICTIONARY examples for `field_status` still show form_name `cross-checked` and `independence_unproven` true for rarity_code. They are examples, not data.
- n2. The "Post-audit changes" list in the first audit section omits the two input copies 740a246 and 0cda068 (orchestrator commits). Covered in D2 above; the earlier text is left unchanged.
- n3. The README status row "Level and plus-level caps" shows only the max_level claim; if the two caps ever had different statuses, the row would hide it. Today both are single-source.

Not findings, noted: in one offline run a tick made a few milliseconds before a reload was not saved (the IndexedDB write was still in flight); with 500 ms between tick and reload it was saved every time. Delta audit scripts (seeded sampler, raw re-derivation, Playwright checks, synthetic `cross-checked*` copy) were kept in the session scratch folder, not committed, because they read upstream game files.

## D6. Fixes

| Commit | Finding | Test |
|---|---|---|
| 4512e51 | d1 | tests/test_contracts.py::test_independence_flag_on_a_status_other_than_cross_checked_is_an_error; form_name in tests/test_units_data.py::test_independence_flags_equal_the_inputs_registry |
| 1b68d2c | d2, d6 | docs only; caveat markers and claims still checked by `make claims` |
| 01c8e90 | d3, d4, d5, d7 | docs only |

No fix changed a number, a status or the scope.

## D7. Still open

- B1 and B2 from the first audit: tagged bc-dataset releases from current data, and phone checks. Both outside this repo.
- d8, d9, d10 and the nits above, for the reasons given.
- From the first audit and unchanged: M3 (completion counts every listed unit until bc-dataset publishes a Cat Guide flag), m4 (form counts of en 714 and jp 202), m7 (small checkboxes on phones), Q12 (name search).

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
