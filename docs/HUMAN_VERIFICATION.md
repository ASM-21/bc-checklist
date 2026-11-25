# Human verification

Checks only a person can do, ordered by impact (CLAUDE.md A8). Each takes under five minutes. You need a phone or computer with a browser, and for steps 3 to 6 the game or the [Battle Cats Wiki on Miraheze](https://battlecats.miraheze.org/).

The app address below is the planned GitHub Pages address, https://asm-21.github.io/bc-checklist/. Before the repo is public, a maintainer can serve it locally instead (README, "Use it in 30 seconds").

## How to record a result

Steps 1, 2 and 7 (the app on a phone): open an issue titled "Phone check: step N" with your phone model, browser and what happened. A maintainer notes it in docs/SELF_CHECK.md.

Steps 3 to 6 (game facts): add one file per observation in `tests/golden/`, in the format of `schemas/golden_case.schema.json` (docs/DATA_MODEL.md, "Golden cases"), or paste the same fields into a "Report a wrong value" issue and a maintainer makes the file. Example, for a unit's name and level cap seen in the EN game:

```json
{
  "case_id": "en-15.6.0-unit-25",
  "evidence": "Cat Guide entry for unit 25, screenshot in issue 12",
  "form": 0,
  "game_version": "15.6.0",
  "kind": "unit",
  "observed": {"max_level": 50, "name": "(the name exactly as shown)"},
  "observed_by": "your-github-name",
  "observed_date": "2026-10-23",
  "region": "en",
  "schema_version": "1.0.0",
  "source": "in-game",
  "unit_id": 25
}
```

Only include the values you actually looked at. The file name is the `case_id` plus `.json`. Then `python -m src.refresh.golden` reports each case as pass, fail or skipped. A case is compared only when its game version equals the unit list's (the app's footer shows it). Cases from today's game are kept as "skipped" until the list reaches that version; they still help, because they show what to expect. A wiki page revision from the list's version can be compared now.

## Steps

1. **Backup round trip on a phone (data safety).** Open the app, create a profile, tick three cats and one form, write a note on one. Press "Export backup". Then clear the site's data (browser settings, site settings for the app's address, "Clear data"). Reopen the app: it should be empty. Press "Import a backup file" and choose the file. Check that the three cats, the form and the note are back. Report pass or what was lost.

2. **Install and offline use on a phone.** Open the app once while online. Use "Install app" (Android Chrome) or Share then "Add to Home Screen" (iPhone Safari). Turn on airplane mode, open the app from the home screen, tick a cat, close and reopen it. It should open, show the list and keep the tick. Report pass or the first thing that failed, with the browser name.

3. **Spot-check 20 units against the game (names, rarity, forms).** In the app, choose a profile for your region, set "Show" to "All units", go to a random page and pick the first unit. Do this 20 times. For each, find the cat in the in-game Cat Guide (or its wiki page) and compare: the name of each form, the number of forms, and the rarity the game shows. The app shows rarity as a number; write down the game's rarity name next to the number, because rarity names are missing from the data (docs/OPEN_QUESTIONS.md Q2, Q14). Record each unit as a golden case with `name`, `form_count` and `rarity_label`.

4. **Units whose form count changed or differs by region.** In EN, find unit #714; in JP, find unit #202 (type the number in the app's search box). The data now lists 2 forms for each; an earlier list said 3 (Q15). In JP, find unit #471 (Heracrist): the data lists 3 forms in JP but 2 in EN, KR and TW, a case bc-dataset has left open. In the game or on the wiki, count the forms each has in your region. Record a golden case with `form_count`.

5. **Level caps of three units.** Pick three cats you own at their highest level. In the game, note the highest level and plus level each can reach. Compare with "Cap in the data" under "Level and note" in the app (Q4). Record golden cases with `max_level` and `max_plus_level`.

6. **The Cat Guide total.** If the game's Cat Guide or the wiki shows a total number of cats in the Cat Guide for your region and version, record it as a `cat_guide_count` case. The app cannot use it yet (the data has no Cat Guide flag, Q13), but it tells bc-dataset what to aim for. If no total is shown anywhere, skip this step.

7. **The update prompt.** After a maintainer publishes a new version of the site, open the app on a phone that already has it. Within a minute a banner "A new version of the app is ready" should appear. Press "Reload now" and check that your ticks are still there. If the new version changed the unit list, the app says so once, the first time it opens with the new list, which is often before you press "Reload now": a banner names, per profile, the units it archived and the ticked forms the list no longer has. It is not repeated later. After the reload, check that those forms are still named on their units ("Also saved: form ...") and that archived units are under "Show", "Archived". Report pass or fail.
