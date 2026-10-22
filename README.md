# bc-checklist

A private, offline Battle Cats collection checklist for EN and JP players: tick the cats and forms you own, note levels, keep a wishlist and see what is missing. It runs in your browser and uploads nothing.

> This tool never asks for your transfer code or confirmation code. Never enter them anywhere.

## Status: in development, not usable yet

This repo is being built in stages (docs/PROGRESS.md). What exists today:

- The file formats: the profile backup, `owned.json` for bc-counters, and the unit list. They are described in [docs/DATA_MODEL.md](docs/DATA_MODEL.md) and field by field in [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md).
- The import check and migration code the app will use, with tests.
- The checks that guard the unit list and the human observations it will be compared with.

What does not exist yet: the app itself, and any real unit list. The unit list will come only from a tagged release of the sibling repo bc-dataset. Until then the committed list is empty on purpose, so nothing here shows a wrong or out-of-date list.

## What it is not

It is not a wiki, a save editor or an account tool. For what a cat does, use the [Battle Cats Wiki on Miraheze](https://battlecats.miraheze.org/). It never touches your game account and never shows game art.

## How accurate it is

There is no game data in the repo yet, so there is nothing to rate. [docs/ACCURACY.md](docs/ACCURACY.md) explains how each value will be labeled.

## Check it yourself

You need Python 3.12 or later, [uv](https://docs.astral.sh/uv/) and Node 22 or later.

```sh
make verify
```

## Report a wrong value or contribute

Use the "Report a wrong value" issue form. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License and non-affiliation

Code and docs are under the Apache License 2.0 ([LICENSE](LICENSE), [NOTICE](NOTICE)).

Unofficial fan project. Not affiliated with or endorsed by PONOS Corp. The Battle Cats, its names and its game data are the property of PONOS.
