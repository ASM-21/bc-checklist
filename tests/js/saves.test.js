// Saved progress across a data change: a backup made on the older unit list
// (fixtures/saves/, made by tests/make_old_save.mjs against bc-dataset b584f08)
// loaded, imported and exported with the committed list (site/data/units.json).
// Nothing may break, and nothing may be dropped or hidden without a notice.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

import { readProfileFile } from "../../site/app/migrate.js";
import * as M from "../../site/app/model.js";
import { Store, memoryBackend } from "../../site/app/store.js";
import { validateProfileFile } from "../../site/app/validate.js";
import { ROOT, readJson } from "./helpers.js";

const UNITS = readJson("site", "data", "units.json");
const TEXT = readFileSync(join(ROOT, "fixtures", "saves", "backup-on-b584f08-list.json"), "utf8");
const OLD = JSON.parse(TEXT);
const T = "2026-11-19T00:00:00.000Z";
const listOf = (p) => M.regionList(UNITS, p.region);

// Expected changes, worked out with plain loops instead of the model's helpers.
function expected(saved, list) {
  const forms = new Map(list.units.map((u) => [u.unit_id, u.forms.map((f) => f.form)]));
  const archived = [];
  const unlisted = [];
  for (const s of saved.units) {
    if (!forms.has(s.unit_id)) {
      if (!s.archived) archived.push(s.unit_id);
      continue;
    }
    const gone = s.forms.filter((f) => !forms.get(s.unit_id).includes(f));
    if (gone.length) unlisted.push({ unit_id: s.unit_id, forms: gone });
  }
  return { archived, unlisted };
}

// Every saved value is kept; only `archived` and `last_seen_name` may change.
function assertKept(before, after, list) {
  assert.equal(after.units.length, before.units.length, `${before.region}: no entry dropped`);
  const byId = new Map(list.units.map((u) => [u.unit_id, u]));
  for (const old of before.units) {
    const now = after.units.find((s) => s.unit_id === old.unit_id);
    assert.ok(now, `${before.region} unit ${old.unit_id} kept`);
    for (const key of ["owned", "forms", "level", "plus_level", "wishlist", "note"]) {
      assert.deepEqual(now[key], old[key], `${before.region} unit ${old.unit_id} ${key}`);
    }
    const unit = byId.get(old.unit_id);
    assert.equal(now.archived, !unit, `${before.region} unit ${old.unit_id} archived only when gone`);
    assert.equal(now.last_seen_name, unit ? (M.unitName(unit) ?? old.last_seen_name) : old.last_seen_name);
  }
}

test("the old save is a valid backup of the same format", () => {
  const read = readProfileFile(TEXT);
  assert.equal(read.ok, true, JSON.stringify(read.problems));
  assert.deepEqual(read.applied, []);
  assert.ok(OLD.profiles.every((p) => p.data_game_version !== listOf(p).game_version), "saved on another data version");
});

test("importing the old save keeps every value and reports what changed", () => {
  const read = readProfileFile(TEXT);
  const merged = M.mergeProfiles([], read.doc.profiles);
  assert.equal(merged.profiles.length, OLD.profiles.length);
  for (const p of merged.profiles) {
    const list = listOf(p);
    const change = M.reconcile(p, list, T);
    const want = expected(p, list);
    assert.deepEqual(change.archived, want.archived, p.region);
    assert.deepEqual(change.unlisted, want.unlisted, p.region);
    assert.deepEqual(M.unlistedForms(change.profile, list), want.unlisted);
    assertKept(p, change.profile, list);
    assert.equal(change.profile.data_game_version, list.game_version);
    assert.deepEqual(validateProfileFile(M.makeBackup([change.profile], T)), []);
    const note = M.dataChangeNote(p.name, change);
    if (want.archived.length || want.unlisted.length) {
      assert.ok(note && note.includes(p.name), `${p.region}: a notice names the profile`);
      if (want.archived.length) assert.ok(note.includes(`${want.archived.length} unit(s) are no longer in the unit list`));
      for (const x of want.unlisted) assert.ok(note.includes(`#${x.unit_id}`), `${p.region}: notice names unit ${x.unit_id}`);
    }
  }
});

test("a store saved on the old list loads, reconciles and reloads with nothing lost", async () => {
  const backend = memoryBackend();
  const first = await new Store(backend).load();
  for (const p of OLD.profiles) await first.put(p);
  // What main.js does at start: load, then reconcile each profile with the list.
  const store = await new Store(backend).load();
  assert.equal(store.broken.length, 0);
  for (const p of [...store.profiles]) {
    await store.edit(p.profile_id, (cur) => M.reconcile(cur, listOf(cur), T).profile, { countsAsEdit: false });
  }
  const again = await new Store(backend).load();
  for (const old of OLD.profiles) {
    const now = again.profile(old.profile_id);
    assertKept(old, now, listOf(old));
    assert.deepEqual(M.reconcile(now, listOf(now), T).profile, now, "a second load changes nothing");
  }
});

test("exports after the data change: backup round-trips, CSV and owned.json account for every tick", () => {
  const profiles = OLD.profiles.map((p) => M.reconcile(p, listOf(p), T).profile);
  const text = JSON.stringify(M.makeBackup(profiles, T), null, 2);
  const read = readProfileFile(text);
  assert.equal(read.ok, true);
  assert.deepEqual(read.doc.profiles, profiles);
  for (const p of profiles) {
    const list = listOf(p);
    const csv = M.toCsv(p, list).split("\r\n");
    for (const s of p.units) {
      const row = csv.find((line) => line.startsWith(`${s.unit_id},`) && line.endsWith(`,${s.archived}`));
      assert.ok(row, `${p.region} unit ${s.unit_id} has a CSV row`);
      assert.ok(row.includes(`,${s.forms.join(" ")},`), `${p.region} unit ${s.unit_id} CSV keeps every ticked form`);
    }
    const { doc, skipped, unlisted, archived } = M.toOwned(p, list);
    const listed = new Set(list.units.flatMap((u) => u.forms.map((f) => `${u.unit_id}:${f.form}`)));
    assert.ok(doc.units.every((e) => listed.has(`${e.unit_id}:${e.form}`)), "owned.json only names listed forms");
    const owned = p.units.filter((s) => s.owned);
    assert.equal(archived, owned.filter((s) => s.archived).length, "owned archived units are counted");
    const live = owned.filter((s) => !s.archived);
    assert.equal(skipped, live.filter((s) => s.forms.length === 0).length);
    assert.equal(doc.units.length + unlisted, live.reduce((n, s) => n + s.forms.length, 0), "every tick is in owned.json or counted");
  }
});

test("the notice is null when nothing changed and names each kind of change", () => {
  assert.equal(M.dataChangeNote("A", {}), null);
  assert.equal(M.dataChangeNote("A", { archived: [], restored: [], unlisted: [] }), null);
  const note = M.dataChangeNote("A", { archived: [1, 2], restored: [3], unlisted: [{ unit_id: 9, forms: [2, 3] }] });
  assert.match(note, /^Profile "A": 2 unit\(s\) are no longer in the unit list and were archived/);
  assert.match(note, /1 archived unit\(s\) are back in the list\./);
  assert.match(note, /2 ticked form\(s\) on 1 unit\(s\) are not in this list \(#9\)/);
});

// The cases this save was made for, on the list it was checked against.
// Skipped on any other data version, like a golden case (D23).
const VERSIONS = UNITS.regions.map((r) => `${r.region} ${r.game_version}`).join(", ");
const CHECKED_ON = "en 15.6.1, jp 15.7.2, kr 15.6.1, tw 15.6.1";
test("on bc-dataset f48d1eb: placeholders archived, lowered form counts named, raised ones open", { skip: VERSIONS !== CHECKED_ON && `checked on ${CHECKED_ON}; the list is ${VERSIONS}` }, () => {
  const got = Object.fromEntries(OLD.profiles.map((p) => [p.region, M.reconcile(p, listOf(p), T)]));
  assert.deepEqual(got.en.archived, [155, 788]);
  assert.deepEqual(got.jp.archived, [497, 745]);
  assert.deepEqual(got.kr.archived, []);
  assert.deepEqual(got.en.unlisted, [{ unit_id: 673, forms: [1, 2] }, { unit_id: 714, forms: [2] }]);
  assert.deepEqual(got.jp.unlisted, [{ unit_id: 202, forms: [2] }]);
  assert.deepEqual(got.kr.unlisted, [{ unit_id: 635, forms: [2] }]);
  // Renamed first form: last_seen_name follows the list.
  assert.equal(M.stateOf(got.en.profile, 449).last_seen_name, "Jeanne");
  // A unit that gained a form keeps its ticks; the new form starts unticked.
  const voli = listOf({ region: "jp" }).units.find((u) => u.unit_id === 401);
  assert.equal(voli.forms.length, 4);
  assert.deepEqual(M.stateOf(got.jp.profile, 401).forms, [0, 1, 2]);
  // kr keeps unit 788 (bc-dataset D-61: not a placeholder there).
  assert.equal(M.stateOf(got.kr.profile, 788).archived, false);
});
