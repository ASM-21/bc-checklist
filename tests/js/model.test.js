// site/app/model.js, partly on the real committed unit list (site/data/units.json).
import assert from "node:assert/strict";
import { test } from "node:test";

import * as M from "../../site/app/model.js";
import { readProfileFile } from "../../site/app/migrate.js";
import { validateProfileFile } from "../../site/app/validate.js";
import { readJson } from "./helpers.js";

const UNITS = readJson("site", "data", "units.json");
const EN = M.regionList(UNITS, "en");
const T0 = "2026-10-23T00:00:00.000Z";
const T1 = "2026-10-23T01:00:00.000Z";
const blank = () => M.newProfile({ id: "p-test", name: "Test", region: "en", now: T0 });
const unit = (id, list = EN) => list.units.find((u) => u.unit_id === id);
const valid = (profiles) => validateProfileFile(M.makeBackup(profiles, T1));

// Deterministic pseudo-random numbers, so failures are reproducible.
function rng(seed) {
  let x = seed >>> 0;
  return () => {
    x = (x * 1664525 + 1013904223) >>> 0;
    return x / 2 ** 32;
  };
}

test("ticking a form marks the unit owned; unticking owned clears forms", () => {
  let p = M.toggleForm(blank(), unit(0), 1, T1);
  assert.deepEqual(M.stateOf(p, 0).forms, [1]);
  assert.equal(M.stateOf(p, 0).owned, true);
  assert.equal(M.stateOf(p, 0).last_seen_name, M.unitName(unit(0)));
  p = M.toggleForm(p, unit(0), 0, T1);
  assert.deepEqual(M.stateOf(p, 0).forms, [0, 1]);
  p = M.updateUnit(p, unit(0), { owned: false }, T1);
  assert.equal(p.units.length, 0, "an entry back at defaults is dropped");
  assert.deepEqual(valid([p]), []);
});

test("edits never change the input profile", () => {
  const p = blank();
  const before = JSON.stringify(p);
  M.updateUnit(p, unit(3), { wishlist: true, note: "x" }, T1);
  assert.equal(JSON.stringify(p), before);
});

test("units stay sorted and valid after many random edits", () => {
  const r = rng(7);
  let p = blank();
  for (let i = 0; i < 400; i += 1) {
    const u = EN.units[Math.floor(r() * EN.units.length)];
    const pick = r();
    if (pick < 0.3) p = M.updateUnit(p, u, { owned: r() < 0.7 }, T1);
    else if (pick < 0.6 && u.forms.length) p = M.toggleForm(p, u, u.forms[Math.floor(r() * u.forms.length)].form, T1);
    else if (pick < 0.75) p = M.updateUnit(p, u, { level: 1 + Math.floor(r() * 80), plus_level: Math.floor(r() * 30) }, T1);
    else if (pick < 0.9) p = M.updateUnit(p, u, { wishlist: r() < 0.5 }, T1);
    else p = M.updateUnit(p, u, { note: r() < 0.5 ? "" : "n" }, T1);
  }
  assert.deepEqual(valid([p]), []);
});

test("completion equals an independent count on the real en list", () => {
  const r = rng(42);
  let p = blank();
  const ownedIds = new Set();
  for (const u of EN.units) {
    if (r() < 0.37) {
      ownedIds.add(u.unit_id);
      p = M.updateUnit(p, u, { owned: true, forms: u.forms.slice(0, 1).map((f) => f.form) }, T1);
    }
  }
  const c = M.completion(p, EN);
  // Independent count: plain loops over the list, no model helpers.
  let total = 0;
  let owned = 0;
  const per = {};
  for (const u of EN.units) {
    total += 1;
    per[u.rarity_code] ??= [0, 0];
    per[u.rarity_code][0] += 1;
    if (ownedIds.has(u.unit_id)) {
      owned += 1;
      per[u.rarity_code][1] += 1;
    }
  }
  assert.equal(c.set, "all");
  assert.equal(c.total, total);
  assert.equal(c.total, EN.units.length);
  assert.equal(c.owned, owned);
  assert.equal(c.missing, total - owned);
  for (const row of c.by_rarity) assert.deepEqual([row.total, row.owned], per[row.rarity_code]);
  assert.equal(c.by_rarity.reduce((s, x) => s + x.total, 0), total);
});

test("the Cat Guide set is used only once the list has the flag", () => {
  const p = blank();
  assert.equal(p.completion_set, "cat_guide");
  assert.equal(M.catGuideAvailable(EN), false);
  assert.equal(M.completion(p, EN).total, EN.units.length);
  const withFlag = structuredClone(EN);
  withFlag.field_status.in_cat_guide = "single-source";
  withFlag.units.forEach((u, i) => { u.in_cat_guide = i % 2 === 0; });
  assert.equal(M.catGuideAvailable(withFlag), true);
  assert.equal(M.completion(p, withFlag).total, Math.ceil(EN.units.length / 2));
  assert.equal(M.completion({ ...p, completion_set: "all" }, withFlag).total, EN.units.length);
});

test("rarity shows a code until labels are published and shown", () => {
  assert.equal(M.rarityText(EN, 3), "Rarity 3");
  const labeled = structuredClone(EN);
  labeled.rarity_labels = [{ rarity_code: 3, label: "SYNTHETIC label" }];
  assert.equal(M.rarityText(labeled, 3), "Rarity 3", "unverified labels stay hidden");
  labeled.field_status.rarity_label = "single-source";
  assert.equal(M.rarityText(labeled, 3), "SYNTHETIC label");
});

test("a dataset update that renames one unit and removes another keeps saved data", () => {
  let p = blank();
  p = M.updateUnit(p, unit(0), { owned: true, forms: [0], note: "keep me" }, T1);
  p = M.updateUnit(p, unit(1), { owned: true, level: 10 }, T1);
  const next = structuredClone(EN);
  next.game_version = "99.0.0";
  next.units = next.units.filter((u) => u.unit_id !== 1);
  next.units[0].forms[0].name = "SYNTHETIC renamed";
  const { profile, archived } = M.reconcile(p, next, T1);
  assert.deepEqual(archived, [1]);
  assert.equal(M.stateOf(profile, 1).archived, true);
  assert.equal(M.stateOf(profile, 1).level, 10);
  assert.equal(M.stateOf(profile, 1).last_seen_name, M.unitName(unit(1)));
  assert.equal(M.stateOf(profile, 0).note, "keep me");
  assert.equal(M.stateOf(profile, 0).last_seen_name, "SYNTHETIC renamed");
  assert.equal(profile.data_game_version, "99.0.0");
  assert.deepEqual(valid([profile]), []);
  // The unit comes back in a later list: restored, data intact.
  const back = M.reconcile(profile, EN, T1);
  assert.deepEqual(back.restored, [1]);
  assert.equal(M.stateOf(back.profile, 1).archived, false);
  assert.equal(M.stateOf(back.profile, 1).level, 10);
  // Archived units do not count toward completion.
  assert.equal(M.completion(profile, next).owned, 1);
});

test("the same unit can have a different form list per region", () => {
  // Since bc-dataset reads form counts per region (its D-60), en and kr agree
  // on every shared unit in the 15.6.1 data; en and jp do not.
  const diff = UNITS.regions.filter((r) => r.region !== "en").some((other) => EN.units.some((u) => {
    const k = other.units.find((x) => x.unit_id === u.unit_id);
    return k && k.forms.length !== u.forms.length;
  }));
  assert.ok(diff, "the real en list and another region's list differ for at least one unit");
});

test("filters", () => {
  let p = blank();
  p = M.updateUnit(p, unit(0), { owned: true }, T1);
  p = M.updateUnit(p, unit(2), { wishlist: true }, T1);
  assert.equal(M.filterRows(p, EN, { show: "owned" }).length, 1);
  assert.equal(M.filterRows(p, EN, { show: "missing" }).length, EN.units.length - 1);
  assert.deepEqual(M.filterRows(p, EN, { show: "wishlist" }).map((r) => r.unit.unit_id), [2]);
  const macho = M.filterRows(p, EN, { query: "macho" });
  assert.ok(macho.some((r) => r.unit.unit_id === 0));
  assert.ok(macho.every((r) => r.unit.forms.some((f) => (f.name || "").toLowerCase().includes("macho"))));
  assert.deepEqual(M.filterRows(p, EN, { query: "0" }).map((r) => r.unit.unit_id), [0]);
  const r3 = M.filterRows(p, EN, { rarity: "3" });
  assert.ok(r3.length > 0 && r3.every((r) => r.unit.rarity_code === 3));
  const named = M.filterRows(p, EN, { hideNameless: true });
  assert.ok(named.every((r) => M.unitName(r.unit) !== null));
});

test("bulk own and clear", () => {
  const some = EN.units.filter((u) => u.rarity_code === 0);
  let p = M.updateUnit(blank(), some[0], { wishlist: true, note: "n" }, T1);
  p = M.bulkUpdate(p, some, "own", T1);
  assert.equal(M.completion(p, EN).owned, some.length);
  p = M.bulkUpdate(p, some, "clear", T1);
  assert.equal(M.completion(p, EN).owned, 0);
  assert.equal(M.stateOf(p, some[0].unit_id).note, "n", "clear keeps notes and wishlist");
  assert.equal(p.units.length, 1);
});

test("level warnings are soft and name the cap's status", () => {
  const u = unit(0);
  const s = { ...M.stateOf(blank(), 0), level: u.max_level + 1 };
  const w = M.levelWarnings(EN, u, s);
  assert.equal(w.length, 1);
  assert.match(w[0], /Saved anyway; the cap is single-source/);
});

test("owned.json: one entry per form, owned-without-form skipped, archived left out", () => {
  let p = blank();
  p = M.updateUnit(p, unit(0), { forms: [1, 0], level: 20, plus_level: 3 }, T1);
  p = M.updateUnit(p, unit(5), { owned: true }, T1);
  p = M.updateUnit(p, unit(9), { forms: [0] }, T1);
  p = { ...p, units: p.units.map((s) => (s.unit_id === 9 ? { ...s, archived: true } : s)) };
  const { doc, skipped } = M.toOwned(p, EN);
  assert.equal(skipped, 1);
  assert.deepEqual(doc.units, [
    { unit_id: 0, form: 0, level: 20, plus_level: 3 },
    { unit_id: 0, form: 1, level: 20, plus_level: 3 },
  ]);
  assert.equal(doc.region, "en");
  assert.equal(doc.game_version, EN.game_version);
});

test("owned.json leaves out ticked forms the list does not have (Stage 3 audit)", () => {
  // A dataset update can drop a form; the profile keeps it, but owned.json
  // names the list's game_version, so it must only hold forms of that list.
  let p = M.updateUnit(blank(), unit(0), { forms: [0, 1, 2] }, T1);
  const shrunk = structuredClone(EN);
  shrunk.units.find((u) => u.unit_id === 0).forms.pop();
  const { doc, skipped, unlisted } = M.toOwned(p, shrunk);
  assert.equal(skipped, 0);
  assert.equal(unlisted, 1);
  assert.deepEqual(doc.units, [{ unit_id: 0, form: 0 }, { unit_id: 0, form: 1 }]);
  assert.deepEqual(M.stateOf(p, 0).forms, [0, 1, 2]);
  // a unit missing from the list but not yet archived is left out too
  const without = { ...shrunk, units: shrunk.units.filter((u) => u.unit_id !== 0) };
  assert.equal(M.toOwned(p, without).doc.units.length, 0);
  assert.equal(M.toOwned(p, without).unlisted, 3);
  assert.equal(M.toOwned(p, EN).unlisted, 0);
});

test("CSV quotes text and guards against spreadsheet formulas", () => {
  let p = M.updateUnit(blank(), unit(0), { note: '=HYPERLINK("x"), "hi"\nline' }, T1);
  p = M.updateUnit(p, unit(1), { note: "-5" }, T1);
  const csv = M.toCsv(p, EN);
  const lines = csv.split("\r\n");
  assert.equal(lines[0], "unit_id,name,rarity_code,in_data_list,owned,forms,level,plus_level,wishlist,note,archived");
  assert.equal(lines.length, 1 + EN.units.length + 1); // header, one row per unit, final empty string
  assert.ok(csv.includes(`"'=HYPERLINK(""x""), ""hi""\nline"`));
  assert.ok(csv.includes(",'-5,"));
});

test("export then import round-trips exactly", () => {
  const r = rng(3);
  let a = blank();
  let b = M.newProfile({ id: "p-jp", name: "JP \u{1F431}", region: "jp", now: T0 });
  const jp = M.regionList(UNITS, "jp");
  for (let i = 0; i < 200; i += 1) {
    const ue = EN.units[Math.floor(r() * EN.units.length)];
    const uj = jp.units[Math.floor(r() * jp.units.length)];
    a = M.updateUnit(a, ue, { owned: true, forms: ue.forms.map((f) => f.form).filter(() => r() < 0.5), level: r() < 0.5 ? null : 30 }, T1);
    b = M.updateUnit(b, uj, { wishlist: true, note: "\u{1F431}".repeat(Math.floor(r() * 5)) }, T1);
  }
  const backup = M.makeBackup([a, b], T1);
  const text = JSON.stringify(backup, null, 2);
  const read = readProfileFile(text);
  assert.equal(read.ok, true, JSON.stringify(read.problems));
  assert.deepEqual(read.doc, backup);
  assert.equal(JSON.stringify(read.doc, null, 2), text);
});

test("import merge replaces same-ID profiles and adds the rest", () => {
  const a = blank();
  const b = M.newProfile({ id: "p-b", name: "B", region: "jp", now: T0 });
  const a2 = { ...a, name: "A from file" };
  const c = M.newProfile({ id: "p-c", name: "C", region: "kr", now: T0 });
  const out = M.mergeProfiles([a, b], [a2, c]);
  assert.deepEqual(out.replaced, ["Test"]);
  assert.deepEqual(out.added, ["C"]);
  assert.deepEqual(out.profiles.map((p) => p.name), ["B", "A from file", "C"]);
});

test("ids and percent", () => {
  assert.equal(M.newId(() => new Uint8Array([1, 2, 255, 0, 16, 9])), "p-0102ff001009");
  assert.equal(M.percent(1, 3), "33.3%");
  assert.equal(M.percent(0, 0), "0%");
  assert.equal(M.percent(2, 2), "100%");
});

test("cross-checked shows an asterisk when independence is not shown", () => {
  // The real list is all single-source now (bc-dataset D-53); a SYNTHETIC
  // copy marked cross-checked tests the asterisk support kept for later.
  assert.equal(M.statusLabel(EN, "rarity_code"), "single-source");
  const starred = structuredClone(EN);
  starred.field_status.rarity_code = "cross-checked";
  starred.field_status.max_level = "cross-checked";
  starred.independence_unproven.rarity_code = true;
  starred.independence_unproven.max_level = true;
  assert.equal(M.statusLabel(starred, "rarity_code"), "cross-checked*");
  assert.equal(M.statusLabel(EN, "forms"), "single-source");
  assert.ok(M.STATUS_TEXT["cross-checked*"].includes("not shown to be independent"));
  const proven = structuredClone(starred);
  proven.independence_unproven.rarity_code = false;
  assert.equal(M.statusLabel(proven, "rarity_code"), "cross-checked");
  const old = structuredClone(starred);
  delete old.independence_unproven;
  assert.equal(M.statusLabel(old, "max_level"), "cross-checked*", "no flag: cautious reading");
  const u = unit(0);
  const w = M.levelWarnings(starred, u, { ...M.stateOf(blank(), 0), level: u.max_level + 1 });
  assert.match(w[0], /the cap is cross-checked\*\./);
});
