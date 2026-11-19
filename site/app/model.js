// Pure functions for profiles, the unit list and exports. No DOM, no storage:
// everything here is tested in Node (tests/js/model.test.js).
//
// A profile only stores units the player has touched (docs/DATA_MODEL.md).
// Every function returns new objects and never changes its inputs.

import {
  OWNED_SCHEMA_VERSION,
  PROFILE_FORMAT,
  PROFILE_SCHEMA_VERSION,
} from "./contract.js";

export const STATUS_TEXT = Object.freeze({
  "verified-in-game": "checked against the game by a person",
  "cross-checked": "two independent sources agree",
  "cross-checked*": "two sources agree, but they are not shown to be independent of each other",
  "single-source": "from one source only",
  unverified: "no source, so it is hidden",
});

const EMPTY_STATE = Object.freeze({
  owned: false,
  forms: [],
  level: null,
  plus_level: null,
  wishlist: false,
  note: "",
  archived: false,
  last_seen_name: null,
});

// --- the unit list ----------------------------------------------------------

export function regionList(unitsDoc, region) {
  return (unitsDoc?.regions || []).find((r) => r.region === region) || null;
}

export function unitName(unit) {
  const named = unit.forms.find((f) => f.name);
  return named ? named.name : null;
}

export function displayName(unit) {
  return unitName(unit) ?? `Unit ${unit.unit_id} (no name in the data)`;
}

export function formLabel(form) {
  return form.name ?? `Form ${form.form}`;
}

// The status as people see it: cross-checked* when the sources' independence
// is not shown (bc-dataset D-41). A list without the flag (unit list format
// 1.0.0) reads every cross-checked as cross-checked*, the cautious reading.
export function statusLabel(list, field) {
  const status = list.field_status[field];
  if (status !== "cross-checked") return status;
  const flags = list.independence_unproven;
  return !flags || flags[field] !== false ? "cross-checked*" : "cross-checked";
}

export function isShown(list, field) {
  return Boolean(list) && list.field_status[field] !== "unverified";
}

export function catGuideAvailable(list) {
  return isShown(list, "in_cat_guide") && list.units.some((u) => u.in_cat_guide !== null);
}

export function rarityText(list, code) {
  if (code === null || code === undefined) return "Rarity unknown";
  if (isShown(list, "rarity_label")) {
    const hit = list.rarity_labels.find((r) => r.rarity_code === code);
    if (hit) return hit.label;
  }
  return `Rarity ${code}`;
}

// --- profiles ---------------------------------------------------------------

export function newProfile({ id, name, region, now }) {
  return {
    profile_id: id,
    name,
    region,
    data_game_version: null,
    completion_set: "cat_guide",
    created_utc: now,
    updated_utc: now,
    units: [],
  };
}

export function stateOf(profile, unitId) {
  return profile.units.find((u) => u.unit_id === unitId) || { unit_id: unitId, ...EMPTY_STATE };
}

function isEmptyState(s) {
  return !s.owned && s.forms.length === 0 && s.level === null && s.plus_level === null &&
    !s.wishlist && s.note === "" && !s.archived;
}

function normalize(state) {
  const s = { ...state };
  s.forms = [...new Set(s.forms)].sort((a, b) => a - b);
  if (s.forms.length > 0) s.owned = true;
  return s;
}

function putState(profile, state, now) {
  const others = profile.units.filter((u) => u.unit_id !== state.unit_id);
  const units = isEmptyState(state) ? others : [...others, state];
  units.sort((a, b) => a.unit_id - b.unit_id);
  return { ...profile, units, updated_utc: now };
}

// patch may set owned, forms, level, plus_level, wishlist, note.
// Unticking owned also unticks every form, so the saved state stays valid.
export function updateUnit(profile, unit, patch, now) {
  const before = stateOf(profile, unit.unit_id);
  let next = { ...before, ...patch };
  if (patch.owned === false) next.forms = [];
  next = normalize(next);
  next.last_seen_name = unitName(unit) ?? before.last_seen_name;
  return putState(profile, next, now);
}

export function toggleForm(profile, unit, form, now) {
  const s = stateOf(profile, unit.unit_id);
  const forms = s.forms.includes(form) ? s.forms.filter((f) => f !== form) : [...s.forms, form];
  return updateUnit(profile, unit, { forms }, now);
}

// Delete one saved entry, for example an archived unit the player no longer wants.
export function removeEntry(profile, unitId, now) {
  const units = profile.units.filter((u) => u.unit_id !== unitId);
  return units.length === profile.units.length ? profile : { ...profile, units, updated_utc: now };
}

// action "own": mark owned. action "clear": unowned, no forms, no levels;
// the wishlist flag and the note are kept.
export function bulkUpdate(profile, units, action, now) {
  let out = profile;
  for (const unit of units) {
    const patch = action === "own"
      ? { owned: true }
      : { owned: false, forms: [], level: null, plus_level: null };
    out = updateUnit(out, unit, patch, now);
  }
  return out.units === profile.units ? profile : { ...out, updated_utc: now };
}

// Ticked forms that the list does not have, on units it still lists (for
// example after a dataset update lowered a unit's form count). They stay
// saved; the app lists them so they never vanish from the screen unexplained.
// Archived units are left out: the Archived view shows their forms.
export function unlistedForms(profile, list) {
  if (!list) return [];
  const listed = new Map(list.units.map((u) => [u.unit_id, new Set(u.forms.map((f) => f.form))]));
  const out = [];
  for (const s of profile.units) {
    if (s.archived || !listed.has(s.unit_id)) continue;
    const forms = s.forms.filter((f) => !listed.get(s.unit_id).has(f));
    if (forms.length) out.push({ unit_id: s.unit_id, forms });
  }
  return out;
}

// One plain sentence about what a new unit list changed in a profile, or null
// when nothing needs saying. `unlisted` is the output of unlistedForms.
export function dataChangeNote(name, { archived = [], restored = [], unlisted = [] }) {
  const parts = [];
  if (archived.length) parts.push(`${archived.length} unit(s) are no longer in the unit list and were archived (kept, not deleted; choose "Archived" under Show to see them).`);
  if (restored.length) parts.push(`${restored.length} archived unit(s) are back in the list.`);
  if (unlisted.length) {
    const n = unlisted.reduce((sum, x) => sum + x.forms.length, 0);
    const ids = unlisted.map((x) => `#${x.unit_id}`).join(", ");
    parts.push(`${n} ticked form(s) on ${unlisted.length} unit(s) are not in this list (${ids}). They stay saved and are named on those units.`);
  }
  return parts.length ? `Profile "${name}": ${parts.join(" ")}` : null;
}

// Bring a profile in line with a newly loaded unit list. Units missing from
// the list are marked archived and kept; units that come back are restored.
// `unlisted` names ticked forms the list does not have (see unlistedForms).
export function reconcile(profile, list, now) {
  const result = reconcileUnits(profile, list, now);
  return { ...result, unlisted: unlistedForms(result.profile, list) };
}

function reconcileUnits(profile, list, now) {
  if (!list) return { profile, archived: [], restored: [] };
  const byId = new Map(list.units.map((u) => [u.unit_id, u]));
  const archived = [];
  const restored = [];
  let changed = profile.data_game_version !== list.game_version;
  const units = profile.units.map((s) => {
    const unit = byId.get(s.unit_id);
    if (!unit) {
      if (s.archived) return s;
      archived.push(s.unit_id);
      changed = true;
      return { ...s, archived: true };
    }
    const name = unitName(unit) ?? s.last_seen_name;
    if (s.archived) restored.push(s.unit_id);
    if (!s.archived && s.last_seen_name === name) return s;
    changed = true;
    return { ...s, archived: false, last_seen_name: name };
  });
  if (!changed) return { profile, archived, restored };
  return {
    profile: { ...profile, units, data_game_version: list.game_version, updated_utc: now },
    archived,
    restored,
  };
}

// --- completion -------------------------------------------------------------

export function countedUnits(profile, list) {
  if (!list) return [];
  if (profile.completion_set === "cat_guide" && catGuideAvailable(list)) {
    return list.units.filter((u) => u.in_cat_guide === true);
  }
  return list.units;
}

export function effectiveSet(profile, list) {
  return profile.completion_set === "cat_guide" && catGuideAvailable(list) ? "cat_guide" : "all";
}

export function completion(profile, list) {
  const units = countedUnits(profile, list);
  const owned = new Map(profile.units.filter((s) => s.owned && !s.archived).map((s) => [s.unit_id, s]));
  const byCode = new Map();
  let ownedCount = 0;
  let formsTotal = 0;
  let formsOwned = 0;
  for (const u of units) {
    const s = owned.get(u.unit_id);
    const key = u.rarity_code;
    if (!byCode.has(key)) byCode.set(key, { rarity_code: key, total: 0, owned: 0 });
    const row = byCode.get(key);
    row.total += 1;
    formsTotal += u.forms.length;
    if (s) {
      ownedCount += 1;
      row.owned += 1;
      const listed = new Set(u.forms.map((f) => f.form));
      formsOwned += s.forms.filter((f) => listed.has(f)).length;
    }
  }
  const byRarity = [...byCode.values()].sort((a, b) => (a.rarity_code ?? -1) - (b.rarity_code ?? -1));
  return {
    set: effectiveSet(profile, list),
    total: units.length,
    owned: ownedCount,
    missing: units.length - ownedCount,
    forms_total: formsTotal,
    forms_owned: formsOwned,
    by_rarity: byRarity,
  };
}

export function percent(part, whole) {
  if (whole === 0) return "0%";
  return `${Math.floor((1000 * part) / whole) / 10}%`;
}

// --- filtering --------------------------------------------------------------

// show: all, owned, missing, wishlist, archived. Archived rows are profile
// entries whose unit is no longer in the list; they have no list unit.
export function filterRows(profile, list, { query = "", rarity = "", show = "all", hideNameless = false } = {}) {
  const q = query.trim().toLowerCase();
  if (show === "archived") {
    return profile.units
      .filter((s) => s.archived)
      .filter((s) => !q || String(s.unit_id) === q || (s.last_seen_name || "").toLowerCase().includes(q))
      .map((s) => ({ unit: null, state: s }));
  }
  const units = list ? list.units : [];
  const out = [];
  for (const unit of units) {
    const state = stateOf(profile, unit.unit_id);
    if (rarity !== "" && String(unit.rarity_code) !== String(rarity)) continue;
    if (hideNameless && unitName(unit) === null) continue;
    if (show === "owned" && !state.owned) continue;
    if (show === "missing" && state.owned) continue;
    if (show === "wishlist" && !state.wishlist) continue;
    if (q && /^[0-9]+$/.test(q)) {
      // A query of digits only is a unit ID.
      if (String(unit.unit_id) !== q) continue;
    } else if (q) {
      if (!unit.forms.some((f) => (f.name || "").toLowerCase().includes(q))) continue;
    }
    out.push({ unit, state });
  }
  return out;
}

export function levelWarnings(list, unit, state) {
  const out = [];
  if (!unit) return out;
  if (state.level !== null && unit.max_level !== null && isShown(list, "max_level") && state.level > unit.max_level) {
    out.push(`Level ${state.level} is above the cap in the data (${unit.max_level}). Saved anyway; the cap is ${statusLabel(list, "max_level")}.`);
  }
  if (state.plus_level !== null && unit.max_plus_level !== null && isShown(list, "max_plus_level") && state.plus_level > unit.max_plus_level) {
    out.push(`Plus level ${state.plus_level} is above the cap in the data (${unit.max_plus_level}). Saved anyway; the cap is ${statusLabel(list, "max_plus_level")}.`);
  }
  return out;
}

// --- exports ----------------------------------------------------------------

export function makeBackup(profiles, now) {
  return {
    format: PROFILE_FORMAT,
    schema_version: PROFILE_SCHEMA_VERSION,
    exported_utc: now,
    profiles,
  };
}

// owned.json: one entry per owned (unit_id, form). Units marked owned with no
// form ticked are left out and counted in `skipped`. Archived units are left
// out too, since the current list does not have them, and owned ones are
// counted in `archived`. A ticked form that the list does not have (for
// example after a dataset update dropped it) is left out and counted in
// `unlisted`, so every entry exists in `game_version`'s list; the saved
// profile keeps it.
export function toOwned(profile, list) {
  const units = [];
  let skipped = 0;
  let unlisted = 0;
  let archived = 0;
  const listed = list ? new Map(list.units.map((u) => [u.unit_id, new Set(u.forms.map((f) => f.form))])) : null;
  for (const s of profile.units) {
    if (!s.owned) continue;
    if (s.archived) {
      archived += 1;
      continue;
    }
    if (s.forms.length === 0) {
      skipped += 1;
      continue;
    }
    for (const form of s.forms) {
      if (listed && !(listed.has(s.unit_id) && listed.get(s.unit_id).has(form))) {
        unlisted += 1;
        continue;
      }
      const entry = { unit_id: s.unit_id, form };
      if (s.level !== null) entry.level = s.level;
      if (s.plus_level !== null) entry.plus_level = s.plus_level;
      units.push(entry);
    }
  }
  units.sort((a, b) => a.unit_id - b.unit_id || a.form - b.form);
  const doc = {
    schema_version: OWNED_SCHEMA_VERSION,
    region: profile.region,
    game_version: list ? list.game_version : profile.data_game_version,
    units,
  };
  return { doc, skipped, unlisted, archived };
}

const CSV_HEADER = [
  "unit_id", "name", "rarity_code", "in_data_list", "owned", "forms", "level", "plus_level",
  "wishlist", "note", "archived",
];

function csvCell(value) {
  let text = value === null || value === undefined ? "" : String(value);
  // A spreadsheet would run a cell that starts with these as a formula.
  if (/^[=+\-@\t\r]/.test(text)) text = `'${text}`;
  return /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
}

// One row per unit in the list, plus archived entries at the end.
export function toCsv(profile, list) {
  const lines = [CSV_HEADER.join(",")];
  const row = (unitId, name, code, inList, s) => [
    unitId, name, code, inList, s.owned, s.forms.join(" "), s.level, s.plus_level,
    s.wishlist, s.note, s.archived,
  ].map(csvCell).join(",");
  for (const unit of list ? list.units : []) {
    lines.push(row(unit.unit_id, unitName(unit), unit.rarity_code, true, stateOf(profile, unit.unit_id)));
  }
  for (const s of profile.units.filter((x) => x.archived)) {
    lines.push(row(s.unit_id, s.last_seen_name, null, false, s));
  }
  return `${lines.join("\r\n")}\r\n`;
}

// Merge imported profiles into the current ones. A profile with the same
// profile_id is replaced; others are added. Nothing else is touched.
export function mergeProfiles(current, imported) {
  const ids = new Set(imported.map((p) => p.profile_id));
  const replaced = current.filter((p) => ids.has(p.profile_id)).map((p) => p.name);
  const kept = current.filter((p) => !ids.has(p.profile_id));
  const added = imported.filter((p) => !current.some((c) => c.profile_id === p.profile_id)).map((p) => p.name);
  return { profiles: [...kept, ...imported], replaced, added };
}

export function newId(randomBytes) {
  const bytes = randomBytes(6);
  return `p-${Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("")}`;
}
