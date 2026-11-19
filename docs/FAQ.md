# FAQ

Short answers. For what a cat or a game feature is, see the [Battle Cats Wiki on Miraheze](https://battlecats.miraheze.org/).

## Does this connect to my game account?

No. It cannot see your save, your account or your progress. You tick what you own by hand. It never asks for a transfer code or confirmation code, and you should never enter them anywhere.

## Why are there no cat pictures or icons?

The game's art belongs to PONOS, and this project does not copy, host or link it. Rows show the name, the unit ID and form chips instead.

## How do I back up?

Press "Export backup (all profiles)". A JSON file is saved to your device. Keep it somewhere safe. If this browser's data is cleared, "Import a backup file" brings everything back. The app reminds you after many changes without a backup.

## How do I move between devices?

Export a backup on the old device, copy the file to the new one (cloud drive, email to yourself, cable), open the app there and choose "Import a backup file". A profile with the same ID is replaced after the app asks you; other profiles are added.

## Why does my completion count not match the Cat Guide?

The unit list does not yet say which units the in-game Cat Guide shows, so the app counts every unit in the list. That includes entries that are not collectable cats; many of them have no name in the data. Use "Hide units with no name in the data" to hide those from the list. When the data gains a Cat Guide flag, the app will count Cat Guide units.

## Why are rarities shown as numbers?

The data gives each unit a rarity code but no rarity names yet, so the app shows "Rarity 0" to "Rarity 5" rather than guessing names.

## Why are the newest cats missing?

The unit list comes from older game versions (shown in the app's footer and at the top of the README). Cats added after those versions are not in it until the data is updated.

## What happens to my ticks when the unit list is updated?

New units appear as not owned. If a unit disappears from the list, your saved data for it is kept and shown under "Archived", never deleted. If it comes back, it is restored. If a unit loses a form you ticked, the tick is kept and named on that unit; it is not counted and not in `owned.json` while the list lacks that form. The app tells you what changed the first time it loads the new list.

## Can I import my owned-cats code from Battle Cats Rolls?

Not in this version. The code's format could not be read from the project's source when this tool was planned, and this tool does not guess formats. It may come later if the format is checked.

## What is owned.json?

A small file listing which units and forms one profile owns, for the sibling tool bc-counters. A unit marked owned with no form ticked is left out, because its form is not known; the app tells you how many.

## Which regions are supported?

EN, JP, KR and TW, each with its own unit list and names in that region's language. Make one profile per account.

## I found a wrong value. What do I do?

Open a "Report a wrong value" issue on GitHub with the game version, the region, what the game or wiki shows, what this tool shows, and a screenshot or exact steps.
