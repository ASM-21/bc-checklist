# Saves made on an older unit list

`backup-on-b584f08-list.json` is a profile backup made by the app's own code (site/app/model.js) against the unit list this repo committed at ce4c197, built from bc-dataset b584f08 (EN, KR and TW 14.7.0; JP 15.0.0). tests/js/saves.test.js and tests/test_site.py load, import and export it with the current list, to check that saved progress survives a data change.

What is real and what is not:

- Unit IDs, ticked form numbers and `last_seen_name` come from that older list. Names are facts the suite may hold (CLAUDE.md section 3); no art, no descriptions.
- Profile names and notes are SYNTHETIC. Levels, wishlist flags and which units are ticked are made up to cover the cases: units the new list leaves out (placeholders, bc-dataset D-61), units whose form count went down or up (D-60), and renamed forms.

Made by `node tests/make_old_save.mjs <units.json from ce4c197>`; the script's header has the exact commands. Do not remake it from a newer list: its point is that it was saved on the old one.
