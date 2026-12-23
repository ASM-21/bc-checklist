# bc-checklist

bc-checklist is a private, offline collection checklist for The Battle Cats (EN, JP, KR and TW): tick the cats and forms you own, note levels, keep a wishlist, and see what you are missing.
It runs in your browser as an installable web app. Nothing is uploaded, and there is no account.

<!-- caveat:stale-data -->**Data status:** the unit list is <!-- claim:units-data-version -->bc-dataset en-16.0.0,jp-16.1.0,kr-16.0.0,tw-16.0.0<!-- /claim -->, from game versions <!-- claim:units-region-versions -->en 16.0.0, jp 16.1.0, kr 16.0.0, tw 16.0.0<!-- /claim -->. These are the versions in bc-dataset's newest releases when the list was last rebuilt; cats the game adds later are missing until bc-dataset publishes a newer release and the weekly refresh picks it up.

> This tool never asks for your transfer code or confirmation code. Never enter them anywhere.

## Use it in 30 seconds

1. Open the app at https://asm-21.github.io/bc-checklist/.
2. Create a profile: give it a name and pick your game region.
3. Tick "Owned" or a form chip on each cat you have. Export a backup now and then.

![The unit list of an EN profile: search and filters at the top, then each cat with its Owned box, its rarity, a wishlist button and one chip per form.](docs/img/site-units.png)

To try it from a copy of this repo, serve the `site` folder and open the address it prints (this example stops the server after 3 seconds):

```console example exit=124 timeout=15
$ timeout 3 python -m http.server --directory site --bind 127.0.0.1 0
...
```

## Example output

The unit list in this repo, as `make claims` reads it from `site/data/units.json`:

| Region | Game version | Units | Forms | Units with no name in the data |
|---|---|---|---|---|
| EN | <!-- claim:en-version -->16.0.0<!-- /claim --> | <!-- claim:units-en-count -->886<!-- /claim --> | <!-- claim:forms-en-count -->2180<!-- /claim --> | <!-- claim:nameless-en-count -->123<!-- /claim --> |
| JP | <!-- claim:jp-version -->16.1.0<!-- /claim --> | <!-- claim:units-jp-count -->880<!-- /claim --> | <!-- claim:forms-jp-count -->2174<!-- /claim --> | <!-- claim:nameless-jp-count -->31<!-- /claim --> |
| KR | <!-- claim:kr-version -->16.0.0<!-- /claim --> | <!-- claim:units-kr-count -->887<!-- /claim --> | <!-- claim:forms-kr-count -->2182<!-- /claim --> | <!-- claim:nameless-kr-count -->108<!-- /claim --> |
| TW | <!-- claim:tw-version -->16.0.0<!-- /claim --> | <!-- claim:units-tw-count -->886<!-- /claim --> | <!-- claim:forms-tw-count -->2179<!-- /claim --> | <!-- claim:nameless-tw-count -->99<!-- /claim --> |

<!-- caveat:completion-counts-all -->Completion counts every unit in the region's list. The in-game Cat Guide shows fewer, because the data does not yet say which units the Cat Guide shows; units with no name are mostly entries outside the Cat Guide. The app says this on screen. When bc-dataset publishes that flag, the app switches to counting Cat Guide units without a code change.

A profile backup and an `owned.json` export look like the examples in [docs/DATA_MODEL.md](docs/DATA_MODEL.md).

## What it is not

- Not a wiki. For what a cat does, read the [Battle Cats Wiki on Miraheze](https://battlecats.miraheze.org/).
- Not connected to your game. It cannot read or change your save, and it never touches your account.
- No game art: rows show names, unit IDs and form chips only.
- Not a gacha planner or damage calculator. Sibling tools in this suite: bc-dataset (the game data this app uses), bc-calc, bc-counters (reads this app's `owned.json`), bc-events and bc-changes, all under https://github.com/ASM-21.
- Other community tools that track collections: [GeckMan's Battle Cats Progress Tracker](https://github.com/GeckMan/Battle-Cats-Progress-Tracker) (hosted, with accounts), [bcplanner](https://github.com/thasmin/bcplanner) and [battle-cats-gacha-explorer](https://github.com/xirba13/battle-cats-gacha-explorer).

## How accurate it is

| Value | Status |
|---|---|
| Unit IDs | <!-- claim:status-unit_id -->single-source<!-- /claim --> |
| Form numbers | <!-- claim:status-form -->single-source<!-- /claim --> |
| Rarity codes | <!-- claim:status-rarity_code -->single-source<!-- /claim --> |
| Form names | <!-- claim:status-form_name -->single-source<!-- /claim --> |
| Level and plus-level caps (warnings only) | <!-- claim:status-max_level -->single-source<!-- /claim --> |
| Which forms a unit has | <!-- claim:status-forms -->single-source<!-- /claim --> |
| Rarity names (hidden; rarities show as numbers) | <!-- claim:status-rarity_label -->unverified<!-- /claim --> |
| Shown in the Cat Guide (hidden; completion counts every unit) | <!-- claim:status-in_cat_guide -->unverified<!-- /claim --> |

What the labels mean: `cross-checked` means two independent sources agree. `cross-checked*` means two sources agree, but they are not shown to be independent of each other. `single-source` means one source only. `unverified` means no source, so the value is hidden.

<!-- caveat:cross-checked-scope -->The labels come from bc-dataset's registry. Two community programs that read the game files, Battle Cats Ultimate and battlecatsinfo, agree on these values, but battlecatsinfo's main developer said most of its formulas were referenced from Battle Cats Ultimate early on, so that agreement counts as one source. Every value also comes from one copy of the game data (BCData). So nothing is `cross-checked` yet; a person checking a value in the game is the way up.

Nothing has been checked against the game by a person yet. Details, sources and the self-check: [docs/ACCURACY.md](docs/ACCURACY.md).

## Install and usage

The app needs no install: open it, and use your browser's "Install" or "Add to Home Screen" to keep it on your phone. It works offline after the first visit.

For maintainers: you need Python 3.12 or later, [uv](https://docs.astral.sh/uv/) and Node 22 or later. `make verify` runs every check. Each command has `--help` with examples:

```console example
$ python -m src.refresh.validate_units > /dev/null && echo "unit list ok"
unit list ok
$ python -m src.site_version --check > /dev/null && echo "service worker ok"
service worker ok
```

- `python -m src.refresh.build_units`: build the unit list from bc-dataset release zips, behind gates.
- `python -m src.refresh.check_release`: what the weekly refresh workflow runs.
- `python -m src.refresh.golden`: compare human observations with the unit list.

How the pieces fit: [docs/MAINTAINING.md](docs/MAINTAINING.md).

## Data dictionary

Every field of every file: [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md), generated from the JSON Schemas in `schemas/`. The formats in plain words: [docs/DATA_MODEL.md](docs/DATA_MODEL.md).

## FAQ

- **Does this connect to my account?** No. It never asks for a transfer code or confirmation code, and it sends nothing anywhere.
- **How do I back up, or move to another phone?** Use "Export backup", copy the file, and "Import a backup file" on the other device.
- **Why does my count not match the Cat Guide?** The data has no Cat Guide flag yet, so every listed unit counts.
- **Why are rarities numbers?** The data has no rarity names yet.
- **Why is a new cat missing?** The list is from the game versions in "Data status" above. A cat added after that appears when the list is refreshed from a newer bc-dataset release.
- **A form I ticked is no longer shown. Is it lost?** No. A data update can change how many forms a unit has. Your tick stays saved and is named on that unit; it is in backups and CSV exports, but not counted and not in `owned.json`.

More, including why there are no icons: [docs/FAQ.md](docs/FAQ.md). Privacy in plain words: [docs/PRIVACY.md](docs/PRIVACY.md).

## Report a wrong value or contribute

Use the "Report a wrong value" issue form: game version, region, what the game or wiki shows, what this tool shows, and a screenshot or exact steps. See [CONTRIBUTING.md](CONTRIBUTING.md); checks anyone can do are in [docs/HUMAN_VERIFICATION.md](docs/HUMAN_VERIFICATION.md).

## Credits, license and non-affiliation

- Unit data: bc-dataset (this suite); game data sourced from BCData (https://git.battlecatsmodding.org/fieryhenry/BCData) which is hosted by fieryhenry (https://codeberg.org/fieryhenry).
- Column meanings: bc-dataset takes them from [Battle Cats Ultimate](https://github.com/battlecatsultimate/BCU_java_util_common), compares its values with [battlecatsinfo](https://github.com/battlecatsinfo/battlecatsinfo.github.io) as a consistency check, and read the nyanko data crate for understanding; this repo's Stage 1 also read Battle Cats Ultimate and [tbcml](https://github.com/fieryhenry/tbcml). No code was copied. Licences: [NOTICE](NOTICE).

Code and docs are under the Apache License 2.0 ([LICENSE](LICENSE), [NOTICE](NOTICE)).

Unofficial fan project. Not affiliated with or endorsed by PONOS Corp. The Battle Cats, its names and its game data are the property of PONOS.
