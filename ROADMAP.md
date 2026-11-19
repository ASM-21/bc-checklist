# Roadmap

This roadmap is short on purpose. Scope grows only after the current version
is accurate and passes its audit. The v1 scope is in docs/SPEC.md section 4.

## Now

- A delta audit of the rebuild from live game data and the saved-progress
  fixes (docs/AUDIT.md, "Post-audit changes").
- Launch blockers in docs/LAUNCH_CHECKLIST.md: tagged bc-dataset releases
  instead of the snapshot, and phone checks.

## Next

- Count Cat Guide units and show rarity names, as soon as bc-dataset
  publishes them (docs/OPEN_QUESTIONS.md Q13, Q14). Only
  src/refresh/field_map.json changes.

## Later (v1.1 and v1.2, not now)

- Talents, treasures by chapter, stage clears.
- godfat's Battle Cats Rolls owned-cats code, only once its format is read
  from source at a pinned commit (it could not be in Stage 1).

## Not planned

- Game art of any kind, including icons. Save editing, account access, raw
  game files, hosting or paid services (CLAUDE.md section 3).
