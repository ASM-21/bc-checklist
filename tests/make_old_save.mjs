// Write fixtures/saves/backup-on-b584f08-list.json (maintainers only).
//
// A backup made by the app's own model.js against an older unit list, to test
// that saved progress survives a data change (tests/js/saves.test.js). The
// unit IDs, ticked forms and last_seen_name come from that list; profile names
// and notes are SYNTHETIC. Run from the repo root with the list committed at
// ce4c197 (bc-dataset b584f08: EN, KR, TW 14.7.0; JP 15.0.0):
//
//   git show ce4c197:site/data/units.json > old-units.json
//   node tests/make_old_save.mjs old-units.json
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";

import * as M from "../site/app/model.js";

const T = "2026-11-05T22:40:00.000Z";
const OUT = "fixtures/saves/backup-on-b584f08-list.json";

// region -> [unit_id, patch]. Chosen to cover the changes in bc-dataset f48d1eb:
// placeholder units left out (D-61, D-66), form counts from the picture book
// (D-60) going down or up, and renamed forms.
const PLAN = {
  en: [
    [0, { forms: [0, 1, 2], level: 30, plus_level: 5 }],
    [76, { forms: [0, 1, 2, 3] }],
    [155, { owned: true, note: "SYNTHETIC note on a unit the new list leaves out" }],
    [324, { forms: [0, 1] }],
    [449, { forms: [0, 1], wishlist: true }],
    [673, { forms: [0, 1, 2] }],
    [714, { forms: [0, 1, 2], level: 50 }],
    [788, { wishlist: true, note: "SYNTHETIC wishlist note" }],
  ],
  jp: [
    [202, { forms: [0, 1, 2] }],
    [401, { forms: [0, 1, 2] }],
    [471, { forms: [0, 1, 2], level: 40 }],
    [497, { forms: [0] }],
    [745, { wishlist: true }],
  ],
  kr: [
    [635, { forms: [0, 1, 2] }],
    [788, { forms: [0, 1] }],
  ],
};

const old = JSON.parse(readFileSync(process.argv[2], "utf8"));
if (old.dataset_commit !== "b584f08f476cf88cb5b26d501b28ba4980432a63") {
  throw new Error("expected the unit list built from bc-dataset b584f08 (repo commit ce4c197)");
}
const profiles = Object.entries(PLAN).map(([region, items]) => {
  const list = M.regionList(old, region);
  let p = M.newProfile({ id: `p-old${region}`, name: `SYNTHETIC ${region.toUpperCase()} save on the old list`, region, now: T });
  p = M.reconcile(p, list, T).profile;
  for (const [id, patch] of items) {
    const unit = list.units.find((u) => u.unit_id === id);
    if (!unit) throw new Error(`${region} unit ${id} is not in the old list`);
    for (const f of patch.forms || []) {
      if (!unit.forms.some((x) => x.form === f)) throw new Error(`${region} unit ${id} has no form ${f} in the old list`);
    }
    p = M.updateUnit(p, unit, patch, T);
  }
  return p;
});
mkdirSync("fixtures/saves", { recursive: true });
writeFileSync(OUT, `${JSON.stringify(M.makeBackup(profiles, T), null, 2)}\n`);
console.log(`wrote ${OUT}`);
