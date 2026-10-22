# Accuracy

How far each output of this tool can be trusted (CLAUDE.md A3). This page is an interim version written at milestone M1, when the repo holds file formats and checks but no game data. It is rewritten in M4.

## Status table

| Item | Status | Basis | Source |
|---|---|---|---|
| Unit list (unit IDs, forms, form names) | not shipped: the committed list is empty | source | a bc-dataset release, once vendored |
| Rarity codes and rarity labels | not shipped | source | a bc-dataset release, once vendored |
| Cat Guide flag (sets the default completion count) | not shipped | source | a bc-dataset release, once vendored |
| Base and plus level caps (soft warnings only) | not shipped | source | a bc-dataset release, once vendored |
| Profile backup format, import check and migrations | tested with synthetic files; no game facts involved | derived | schemas/profile.schema.json, site/app/validate.js, site/app/migrate.js |
| owned.json format for bc-counters | defined here; no game facts involved | derived | schemas/owned.schema.json |

When a unit list is vendored, each region's list carries the status of each field as bc-dataset's column registry gives it (`field_status` in docs/DATA_MODEL.md), and this table will repeat those statuses. Stage 1 findings on the same fields, from other sources, are in docs/RECON.md section 3.

## What the statuses mean

- `verified-in-game`: matches a person's in-game observation stored in tests/golden/.
- `cross-checked`: two independent sources agree.
- `single-source`: one source only.
- `unverified`: plausible, no source. Unverified items ship disabled or hidden.
- Basis `source`: read directly from upstream. `derived`: computed from sources by fixed rules. `modeled`: a forecast or heuristic. This tool has nothing modeled.

## Unverified items

None ship. Not verified so far: which rarity label set players see, whether the level caps are the caps players can reach, and the current game version per region (docs/OPEN_QUESTIONS.md).

## Known limits

The committed unit list is empty until a bc-dataset release is vendored (see the caveat in docs/DATA_MODEL.md).
