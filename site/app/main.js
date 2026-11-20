// The bc-checklist app: loads the unit list, shows and edits profiles.
// Logic lives in model.js (tested in Node); this file only draws and wires.
// Nothing here sends data anywhere: the only network request is for this
// site's own data/units.json.

import { REGIONS, NOTE_MAX_LENGTH, PROFILE_NAME_MAX_LENGTH } from "./contract.js";
import { readProfileFile } from "./migrate.js";
import * as M from "./model.js";
import { Store, StorageProblem, openBackend } from "./store.js";

export const APP_VERSION = "1.0.0";
const PAGE_SIZE = 50;
const BACKUP_REMINDER_EDITS = 25;
const FIELD_TEXT = {
  rarity_code: "Rarity code",
  rarity_label: "Rarity names",
  forms: "Which forms a unit has",
  form_name: "Form names",
  in_cat_guide: "Shown in the in-game Cat Guide",
  max_level: "Level cap",
  max_plus_level: "Plus-level cap",
};

const ui = {
  units: null,
  loadError: null,
  store: null,
  query: "",
  rarity: "",
  show: "all",
  hideNameless: false,
  page: 0,
  open: new Set(),
  message: null,
  persisted: null,
  updateReady: null,
};

// --- small DOM helper ---------------------------------------------------------

function h(tag, attrs = {}, ...children) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "dataset") Object.assign(el.dataset, v);
    else if (k === "class") el.className = v;
    else if (v === true) el.setAttribute(k, "");
    else el.setAttribute(k, String(v));
  }
  for (const c of children.flat()) {
    if (c === null || c === undefined || c === false) continue;
    el.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return el;
}

const now = () => new Date().toISOString();
const activeProfile = () => ui.store && ui.store.profile(ui.store.settings.active_profile_id);
const listFor = (profile) => (profile ? M.regionList(ui.units, profile.region) : null);

function say(text, kind = "info") {
  ui.message = { text, kind };
  render();
}

async function guarded(action) {
  try {
    await action();
  } catch (err) {
    if (err instanceof StorageProblem) say(err.message, "bad");
    else {
      say(`Something went wrong: ${err && err.message}. Your saved data was not changed.`, "bad");
      console.error(err);
    }
  }
}

async function editActive(fn) {
  const p = activeProfile();
  if (!p) return;
  await guarded(async () => {
    await ui.store.edit(p.profile_id, (current) => fn(current, now()));
    askPersistence();
    render();
  });
}

function askPersistence() {
  if (ui.persisted !== null || !navigator.storage || !navigator.storage.persist) return;
  navigator.storage.persist().then((ok) => {
    ui.persisted = ok;
  }, () => {
    ui.persisted = false;
  });
}

function download(name, text, type) {
  const url = URL.createObjectURL(new Blob([text], { type }));
  const a = h("a", { href: url, download: name });
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

const fileSafe = (s) => s.replace(/[^A-Za-z0-9._-]+/g, "-").replace(/^-+|-+$/g, "") || "profile";

// --- rendering ----------------------------------------------------------------

function render() {
  const app = document.getElementById("app");
  const focus = document.activeElement && document.activeElement.dataset ? document.activeElement.dataset.key : null;
  const sel = document.activeElement && "selectionStart" in document.activeElement ? document.activeElement.selectionStart : null;
  app.replaceChildren(...view());
  renderBanners();
  renderFooter();
  if (focus) {
    const el = app.querySelector(`[data-key="${CSS.escape(focus)}"]`);
    if (el) {
      el.focus();
      if (sel !== null && "setSelectionRange" in el && el.type !== "number") {
        try {
          el.setSelectionRange(sel, sel);
        } catch {
          // not a text input
        }
      }
    }
  }
}

function renderBanners() {
  const box = document.getElementById("banners");
  const items = [];
  if (ui.message) {
    items.push(h("div", { class: `banner ${ui.message.kind}`, role: ui.message.kind === "bad" ? "alert" : "status" },
      h("p", {}, ui.message.text),
      h("button", { type: "button", onclick: () => { ui.message = null; render(); } }, "Dismiss")));
  }
  if (ui.updateReady) {
    items.push(h("div", { class: "banner info" },
      h("p", {}, "A new version of the app is ready. Reload to use it. Your saved collection stays as it is."),
      h("button", { type: "button", class: "primary", onclick: ui.updateReady }, "Reload now")));
  }
  if (ui.store && !ui.store.backend.durable) {
    items.push(h("div", { class: "banner bad", role: "alert" },
      h("p", {}, "This browser does not let the app save anything (for example a private window, or blocked site data). Your changes last only until this page is closed. Export a backup before you leave.")));
  }
  if (ui.store && ui.store.broken.length) {
    items.push(h("div", { class: "banner bad" },
      h("p", {}, `${ui.store.broken.length} saved profile(s) could not be read and are kept untouched. Download a raw copy to keep them safe, or report it as a bug.`),
      h("button", { type: "button", onclick: () => download("bc-checklist-unreadable-profiles.json",
        JSON.stringify(ui.store.broken.map((b) => b.profile), null, 2), "application/json") }, "Download raw copy")));
  }
  if (ui.store && ui.store.profiles.length && ui.store.settings.edits_since_backup >= BACKUP_REMINDER_EDITS) {
    items.push(h("div", { class: "banner warn" },
      h("p", {}, `You have made ${ui.store.settings.edits_since_backup} changes since your last backup. If this browser's site data is cleared, they are gone. A backup file keeps them safe.`),
      h("button", { type: "button", class: "primary", onclick: exportBackup }, "Export a backup")));
  }
  box.replaceChildren(...items);
}

function renderFooter() {
  const el = document.getElementById("data-version");
  if (!ui.units) {
    el.textContent = `App version ${APP_VERSION}. No unit list loaded.`;
    return;
  }
  const versions = ui.units.regions.map((r) => `${r.region.toUpperCase()} ${r.game_version}`).join(", ");
  const source = ui.units.dataset_tag
    ? `bc-dataset release ${ui.units.dataset_tag}`
    : `unpublished bc-dataset snapshot ${String(ui.units.dataset_commit).slice(0, 7)}`;
  el.textContent = `Unit data: ${source}; game versions ${versions}. App version ${APP_VERSION}.`;
}

function view() {
  if (ui.loadError && !ui.store) return [h("p", { class: "banner bad", role: "alert" }, ui.loadError)];
  if (!ui.store) return [h("p", {}, "Loading.")];
  const profile = activeProfile();
  const out = [];
  if (ui.loadError) out.push(h("p", { class: "banner bad", role: "alert" }, ui.loadError));
  out.push(profileSection(profile));
  if (profile) {
    const list = listFor(profile);
    out.push(dataNotice(profile, list));
    if (list) {
      out.push(statsSection(profile, list));
      out.push(listSection(profile, list));
    }
    out.push(exportSection(profile, list));
    out.push(settingsSection(profile, list));
  } else {
    out.push(importSection());
  }
  return out;
}

// --- profiles -----------------------------------------------------------------

function regionOptions(selected) {
  const available = ui.units ? ui.units.regions.map((r) => r.region) : [];
  return REGIONS.map((r) => {
    const list = M.regionList(ui.units, r);
    const label = list ? `${r.toUpperCase()} (game data ${list.game_version})` : `${r.toUpperCase()} (no unit list)`;
    return h("option", { value: r, selected: r === selected, disabled: !available.includes(r) }, label);
  });
}

function newProfileForm(first) {
  const name = h("input", { type: "text", id: "new-name", maxlength: PROFILE_NAME_MAX_LENGTH, required: true, value: first ? "My EN account" : "", dataset: { key: "new-name" } });
  const region = h("select", { id: "new-region", dataset: { key: "new-region" } }, regionOptions("en"));
  const create = async () => {
    const n = name.value.trim();
    if (!n) {
      say("Give the profile a name, for example \"My JP account\".", "warn");
      return;
    }
    const p = M.newProfile({ id: M.newId((k) => crypto.getRandomValues(new Uint8Array(k))), name: n, region: region.value, now: now() });
    const { profile } = M.reconcile(p, M.regionList(ui.units, p.region), now());
    await guarded(async () => {
      await ui.store.put(profile);
      await ui.store.saveSettings({ active_profile_id: profile.profile_id });
      ui.page = 0;
      say(`Profile "${n}" created. Tick the cats you own.`);
    });
  };
  return h("div", { class: "row-wrap" },
    h("label", { class: "field" }, h("span", {}, "Profile name"), name),
    h("label", { class: "field" }, h("span", {}, "Game region"), region),
    h("button", { type: "button", class: "primary", onclick: create, dataset: { key: "create" } }, "Create profile"));
}

function profileSection(profile) {
  const profiles = ui.store.profiles;
  if (!profiles.length) {
    return h("section", { class: "card", "aria-labelledby": "h-start" },
      h("h2", { id: "h-start" }, "Start"),
      h("p", {}, "Make a profile for each game account you want to track, for example one for EN and one for JP. You can also import a backup file you exported before."),
      newProfileForm(true));
  }
  const label = (p) => `${p.name} (${p.region.toUpperCase()})`;
  // A long name is cut short in the closed picker on a phone; the title and
  // the options keep it whole.
  const select = h("select", {
    id: "profile-select",
    title: profile ? label(profile) : null,
    dataset: { key: "profile-select" },
    onchange: (e) => guarded(async () => {
      await ui.store.saveSettings({ active_profile_id: e.target.value });
      ui.page = 0;
      ui.open.clear();
      render();
    }),
  }, profiles.map((p) => h("option", { value: p.profile_id, selected: profile && p.profile_id === profile.profile_id }, label(p))));
  if (!profile) {
    queueMicrotask(() => guarded(async () => {
      await ui.store.saveSettings({ active_profile_id: profiles[0].profile_id });
      render();
    }));
  }
  const rename = () => {
    const n = (prompt("New name for this profile:", profile.name) || "").trim();
    if (!n) return;
    editActive((p, t) => ({ ...p, name: n.slice(0, PROFILE_NAME_MAX_LENGTH), updated_utc: t }));
  };
  const remove = () => {
    if (!confirm(`Delete the profile "${profile.name}" and everything saved in it? This cannot be undone. Export a backup first if you are not sure.`)) return;
    guarded(async () => {
      await ui.store.remove(profile.profile_id);
      const next = ui.store.profiles[0];
      await ui.store.saveSettings({ active_profile_id: next ? next.profile_id : null });
      say(`Profile "${profile.name}" deleted.`);
    });
  };
  return h("section", { class: "card", "aria-labelledby": "h-profile" },
    h("h2", { id: "h-profile" }, "Profile"),
    h("div", { class: "row-wrap" },
      h("label", { class: "field" }, h("span", {}, "Showing"), select),
      profile && h("button", { type: "button", onclick: rename }, "Rename"),
      profile && h("button", { type: "button", class: "danger", onclick: remove }, "Delete")),
    h("details", {}, h("summary", {}, "Add another profile"), newProfileForm(false)));
}

function dataNotice(profile, list) {
  if (!list) {
    return h("p", { class: "banner warn" }, `There is no unit list for region ${profile.region.toUpperCase()} in this version of the app. Your saved data for this profile is kept, and you can still export it.`);
  }
  const parts = [
    h("p", {}, `This list is from game version ${list.game_version} (${profile.region.toUpperCase()}). Cats added to the game after that version are not in it yet.`),
  ];
  if (!M.catGuideAvailable(list)) {
    parts.push(h("p", {}, `Completion counts every unit in this data list (${list.units.length} units). The in-game Cat Guide shows fewer, because the data has no "shown in the Cat Guide" flag yet, so some entries here are not real collectable cats.`));
  }
  const unlisted = M.unlistedForms(profile, list);
  if (unlisted.length) {
    const n = unlisted.reduce((sum, x) => sum + x.forms.length, 0);
    parts.push(h("p", {}, `${n} ticked form(s) on ${unlisted.length} unit(s) are not in this list, for example because a data update changed a unit's form count: ${unlisted.map((x) => `#${x.unit_id} (form ${x.forms.join(", ")})`).join("; ")}. They stay saved and are in backups and CSV exports, but are not counted and not in owned.json.`));
  }
  return h("div", { class: "notice" }, parts);
}

// --- stats --------------------------------------------------------------------

function statsSection(profile, list) {
  const c = M.completion(profile, list);
  const basis = c.set === "cat_guide" ? "units shown in the Cat Guide" : "every unit in the data list";
  const bar = h("div", { class: "bar", role: "img", "aria-label": `${M.percent(c.owned, c.total)} owned` }, h("span", {}));
  bar.firstChild.style.width = c.total ? `${(100 * c.owned) / c.total}%` : "0%";
  return h("section", { class: "card", "aria-labelledby": "h-stats" },
    h("h2", { id: "h-stats" }, "Completion"),
    h("p", { class: "stats-total" }, `${c.owned} of ${c.total} owned (${M.percent(c.owned, c.total)})`),
    bar,
    h("p", { class: "hint" }, `Counted over ${basis}. Forms ticked: ${c.forms_owned} of ${c.forms_total}. Missing: ${c.missing}.`),
    h("table", {},
      h("caption", { class: "sr" }, "Completion by rarity"),
      h("thead", {}, h("tr", {}, h("th", { scope: "col" }, "Rarity"), h("th", { scope: "col", class: "num" }, "Owned"), h("th", { scope: "col", class: "num" }, "Total"), h("th", { scope: "col", class: "num" }, "Share"))),
      h("tbody", {}, c.by_rarity.map((r) => h("tr", {},
        h("td", {}, h("span", { class: `rarity r-${r.rarity_code}` }, M.rarityText(list, r.rarity_code))),
        h("td", { class: "num" }, r.owned), h("td", { class: "num" }, r.total), h("td", { class: "num" }, M.percent(r.owned, r.total)))))),
    !M.isShown(list, "rarity_label") ? h("p", { class: "hint" }, "Rarities show as numbers because the data has no rarity names yet.") : null);
}

// --- the list -----------------------------------------------------------------

function filters(list) {
  const codes = [...new Set(list.units.map((u) => u.rarity_code))].filter((c) => c !== null).sort((a, b) => a - b);
  let timer = null;
  return h("div", { class: "row-wrap" },
    h("label", { class: "field" }, h("span", {}, "Search name or unit ID"),
      h("input", { type: "search", value: ui.query, dataset: { key: "q" }, oninput: (e) => {
        clearTimeout(timer);
        const v = e.target.value;
        timer = setTimeout(() => { ui.query = v; ui.page = 0; render(); }, 150);
      } })),
    h("label", { class: "field" }, h("span", {}, "Rarity"),
      h("select", { dataset: { key: "rarity" }, onchange: (e) => { ui.rarity = e.target.value; ui.page = 0; render(); } },
        h("option", { value: "", selected: ui.rarity === "" }, "All rarities"),
        codes.map((c) => h("option", { value: String(c), selected: ui.rarity === String(c) }, M.rarityText(list, c))))),
    h("label", { class: "field" }, h("span", {}, "Show"),
      h("select", { dataset: { key: "show" }, onchange: (e) => { ui.show = e.target.value; ui.page = 0; render(); } },
        [["all", "All units"], ["owned", "Owned"], ["missing", "Missing"], ["wishlist", "Wishlist"], ["archived", "Archived (no longer in the list)"]]
          .map(([v, t]) => h("option", { value: v, selected: ui.show === v }, t)))),
    h("label", {}, h("input", { type: "checkbox", checked: ui.hideNameless, dataset: { key: "nameless" }, onchange: (e) => { ui.hideNameless = e.target.checked; ui.page = 0; render(); } }), "Hide units with no name in the data"));
}

function unitRow(profile, list, unit, state) {
  const id = unit.unit_id;
  const name = M.displayName(unit);
  const owned = h("label", { class: "owned-box" },
    h("input", { type: "checkbox", checked: state.owned, dataset: { key: `own-${id}` },
      onchange: (e) => editActive((p, t) => M.updateUnit(p, unit, { owned: e.target.checked }, t)) }),
    h("span", { class: "sr" }, `Owned: ${name}`), h("span", { "aria-hidden": "true" }, "Owned"));
  const wish = h("button", { type: "button", class: "wish", "aria-pressed": String(state.wishlist), dataset: { key: `wish-${id}` },
    onclick: () => editActive((p, t) => M.updateUnit(p, unit, { wishlist: !state.wishlist }, t)) },
  state.wishlist ? "On wishlist" : "Add to wishlist");
  const chips = unit.forms.map((f) => h("button", {
    type: "button", class: "form-chip", "aria-pressed": String(state.forms.includes(f.form)), dataset: { key: `form-${id}-${f.form}` },
    "aria-label": `${M.formLabel(f)}, form ${f.form}`,
    onclick: () => editActive((p, t) => M.toggleForm(p, unit, f.form, t)),
  }, M.formLabel(f)));
  const listedForms = new Set(unit.forms.map((f) => f.form));
  const hiddenForms = state.forms.filter((f) => !listedForms.has(f));
  const warnings = M.levelWarnings(list, unit, state);
  const capText = (field, value) => (value !== null && M.isShown(list, field) ? `Cap in the data: ${value} (${M.statusLabel(list, field)}).` : "No cap in the data.");
  const num = (field, min, label, cap, capField) => h("label", { class: "field" }, h("span", {}, label),
    h("input", { type: "number", inputmode: "numeric", min, step: 1, value: state[field] ?? "", dataset: { key: `${field}-${id}` },
      onchange: (e) => {
        const raw = e.target.value.trim();
        const v = raw === "" ? null : Number(raw);
        if (v !== null && (!Number.isInteger(v) || v < min)) {
          say(`${label} must be a whole number of ${min} or more, or empty.`, "warn");
          e.target.value = state[field] ?? "";
          return;
        }
        editActive((p, t) => M.updateUnit(p, unit, { [field]: v }, t));
      } }),
    h("span", { class: "hint" }, capText(capField, cap)));
  const details = h("details", { open: ui.open.has(id), ontoggle: (e) => { if (e.target.open) ui.open.add(id); else ui.open.delete(id); } },
    h("summary", { dataset: { key: `det-${id}` } }, "Level and note"),
    h("div", { class: "row-wrap" },
      num("level", 1, "Level", unit.max_level, "max_level"),
      num("plus_level", 0, "Plus level", unit.max_plus_level, "max_plus_level")),
    warnings.map((w) => h("p", { class: "warnline" }, w)),
    h("label", { class: "field" }, h("span", {}, `Note (up to ${NOTE_MAX_LENGTH} characters)`),
      h("textarea", { maxlength: NOTE_MAX_LENGTH, dataset: { key: `note-${id}` }, onchange: (e) => editActive((p, t) => M.updateUnit(p, unit, { note: e.target.value.slice(0, NOTE_MAX_LENGTH) }, t)) }, state.note)));
  return h("li", { class: `unit${state.owned ? " owned" : ""}` },
    h("div", { class: "unit-head" },
      owned,
      h("span", { class: "unit-name" }, name, " ", h("span", { class: "unit-id" }, `#${id}`)),
      h("span", { class: `rarity r-${unit.rarity_code}` }, M.rarityText(list, unit.rarity_code)),
      wish),
    unit.forms.length ? h("div", { class: "forms", role: "group", "aria-label": `Forms of ${name}` }, chips) : h("p", { class: "hint" }, "No forms listed in the data."),
    hiddenForms.length ? h("p", { class: "hint" }, `Also saved: form ${hiddenForms.join(", ")}, which this list does not have. Kept in backups; not counted.`) : null,
    details);
}

function archivedRow(state) {
  const remove = () => {
    if (!confirm(`Remove the saved entry for unit #${state.unit_id}? It is no longer in the unit list.`)) return;
    editActive((p, t) => M.removeEntry(p, state.unit_id, t));
  };
  return h("li", { class: "unit" },
    h("div", { class: "unit-head" },
      h("span", { class: "unit-name" }, state.last_seen_name || `Unit ${state.unit_id}`, " ", h("span", { class: "unit-id" }, `#${state.unit_id}`)),
      h("button", { type: "button", class: "danger", onclick: remove, dataset: { key: `rm-${state.unit_id}` } }, "Remove entry")),
    h("p", { class: "hint" }, `Not in the current unit list. Saved: ${state.owned ? "owned" : "not owned"}${state.forms.length ? `, forms ${state.forms.join(", ")}` : ""}${state.level !== null ? `, level ${state.level}` : ""}${state.plus_level !== null ? ` +${state.plus_level}` : ""}${state.wishlist ? ", on wishlist" : ""}.`),
    state.note ? h("p", {}, `Note: ${state.note}`) : null);
}

function listSection(profile, list) {
  const rows = M.filterRows(profile, list, { query: ui.query, rarity: ui.rarity, show: ui.show, hideNameless: ui.hideNameless });
  const pages = Math.max(1, Math.ceil(rows.length / PAGE_SIZE));
  ui.page = Math.min(ui.page, pages - 1);
  const start = ui.page * PAGE_SIZE;
  const shown = rows.slice(start, start + PAGE_SIZE);
  const go = (d) => () => { ui.page += d; render(); document.getElementById("h-list").scrollIntoView(); };
  const pager = () => h("nav", { class: "pager", "aria-label": "Pages" },
    h("button", { type: "button", disabled: ui.page === 0, onclick: go(-1) }, "Previous"),
    h("span", {}, rows.length ? `${start + 1} to ${start + shown.length} of ${rows.length}` : "0 of 0"),
    h("button", { type: "button", disabled: ui.page >= pages - 1, onclick: go(1) }, "Next"));
  const listUnits = rows.filter((r) => r.unit).map((r) => r.unit);
  const bulk = ui.show === "archived" ? null : h("div", { class: "row-wrap" },
    h("button", { type: "button", disabled: !listUnits.length, onclick: () => {
      if (!confirm(`Mark all ${listUnits.length} units matching these filters as owned?`)) return;
      editActive((p, t) => M.bulkUpdate(p, listUnits, "own", t));
    } }, `Mark all ${listUnits.length} shown as owned`),
    h("button", { type: "button", class: "danger", disabled: !listUnits.length, onclick: () => {
      if (!confirm(`Clear owned, forms and levels for all ${listUnits.length} units matching these filters? Notes and wishlist stay.`)) return;
      editActive((p, t) => M.bulkUpdate(p, listUnits, "clear", t));
    } }, `Clear all ${listUnits.length} shown`));
  let body;
  if (!rows.length) {
    const hint = ui.show === "archived" ? "No archived entries. Units are archived here, not deleted, when a new unit list no longer has them."
      : ui.show === "wishlist" ? "Nothing on the wishlist yet. Use \"Add to wishlist\" on any unit."
        : ui.show === "owned" ? "Nothing ticked as owned yet. Tick \"Owned\" or a form chip on a unit."
          : "No unit matches. Clear the search or change the filters.";
    body = h("p", { class: "empty" }, hint);
  } else {
    body = h("ul", { class: "units" }, shown.map((r) => (r.unit ? unitRow(profile, list, r.unit, r.state) : archivedRow(r.state))));
  }
  return h("section", { "aria-labelledby": "h-list" },
    h("h2", { id: "h-list" }, "Units"),
    filters(list), bulk, pager(), body, rows.length > PAGE_SIZE ? pager() : null);
}

// --- backup, import and export ------------------------------------------------

function exportBackup() {
  guarded(async () => {
    const t = now();
    download(`bc-checklist-backup-${t.slice(0, 10)}.json`, `${JSON.stringify(M.makeBackup(ui.store.profiles, t), null, 2)}\n`, "application/json");
    await ui.store.saveSettings({ last_backup_utc: t, edits_since_backup: 0 });
    say(`Backup of ${ui.store.profiles.length} profile(s) saved to your downloads. Keep it somewhere safe; it is the only copy outside this browser.`);
  });
}

async function importFile(file) {
  let text;
  try {
    text = await file.text();
  } catch (err) {
    say(`The file could not be read (${err && err.message}). Nothing was imported.`, "bad");
    return;
  }
  const result = readProfileFile(text);
  if (!result.ok) {
    const lines = result.problems.slice(0, 15).map((p) => `${p.path}: ${p.message}`);
    const more = result.problems.length > 15 ? ` (and ${result.problems.length - 15} more)` : "";
    say(`${result.message}${lines.length ? ` Problems: ${lines.join("; ")}${more}.` : ""}`, "bad");
    return;
  }
  const merged = M.mergeProfiles(ui.store.profiles, result.doc.profiles);
  const parts = [`Import ${result.doc.profiles.length} profile(s)?`];
  if (merged.added.length) parts.push(`New: ${merged.added.join(", ")}.`);
  if (merged.replaced.length) parts.push(`These saved profiles will be replaced by the file's version: ${merged.replaced.join(", ")}.`);
  if (result.applied.length) parts.push(`The file was converted from an older format (${result.applied.join(", ")}).`);
  if (!confirm(parts.join(" "))) return;
  await guarded(async () => {
    const notes = [];
    for (const p of result.doc.profiles) {
      const change = M.reconcile(p, M.regionList(ui.units, p.region), now());
      await ui.store.put(change.profile);
      const note = M.dataChangeNote(p.name, change);
      if (note) notes.push(note);
    }
    if (!activeProfile()) await ui.store.saveSettings({ active_profile_id: result.doc.profiles[0].profile_id });
    say([`Imported ${result.doc.profiles.length} profile(s).`, ...notes].join(" "));
  });
}

function importControl() {
  // Hidden and out of the tab order: the visible button below opens it.
  const input = h("input", { type: "file", accept: ".json,application/json", class: "sr", id: "import-file", tabindex: "-1", "aria-hidden": "true",
    onchange: (e) => { const f = e.target.files[0]; e.target.value = ""; if (f) importFile(f); } });
  return h("div", {}, input,
    h("button", { type: "button", dataset: { key: "import" }, onclick: () => input.click() }, "Import a backup file"));
}

function importSection() {
  return h("section", { class: "card", "aria-labelledby": "h-import" },
    h("h2", { id: "h-import" }, "Import"),
    h("p", {}, "Moving from another device? Import the backup file you exported there."),
    importControl());
}

function exportSection(profile, list) {
  const last = ui.store.settings.last_backup_utc;
  const csv = () => download(`bc-checklist-${fileSafe(profile.name)}-${profile.region}.csv`, M.toCsv(profile, list), "text/csv");
  const owned = () => {
    const { doc, skipped, unlisted, archived } = M.toOwned(profile, list);
    download("owned.json", `${JSON.stringify(doc, null, 2)}\n`, "application/json");
    const notes = [];
    if (skipped) notes.push(`${skipped} unit(s) are marked owned with no form ticked, so they are not in it. Tick their forms to include them.`);
    if (unlisted) notes.push(`${unlisted} ticked form(s) are not in the current unit list, so they are not in it. They stay saved in your profile.`);
    if (archived) notes.push(`${archived} archived unit(s) marked owned are not in it, because the current unit list does not have them. They stay saved in your profile.`);
    say(notes.length ? `owned.json saved. ${notes.join(" ")}` : "owned.json saved. Load it in bc-counters.");
  };
  return h("section", { class: "card", "aria-labelledby": "h-export" },
    h("h2", { id: "h-export" }, "Backup and export"),
    h("p", { class: "hint" }, last ? `Last backup: ${last.slice(0, 10)}.` : "No backup exported yet. Your collection lives only in this browser until you export one."),
    h("div", { class: "row-wrap" },
      h("button", { type: "button", class: "primary", onclick: exportBackup }, "Export backup (all profiles)"),
      importControl(),
      h("button", { type: "button", onclick: csv }, "Export CSV (this profile)"),
      h("button", { type: "button", onclick: owned, disabled: !list }, "Export owned.json for bc-counters")),
    h("p", { class: "hint" }, "To move to another device: export a backup here, copy the file, and import it there. Files are saved to your device only; nothing is uploaded."));
}

// --- settings and data notes ----------------------------------------------------

function settingsSection(profile, list) {
  const storage = ui.store.backend;
  const persistText = !storage.durable ? "Not saved: this browser blocks storage for this site."
    : ui.persisted === true ? `Saved in ${storage.kind}; the browser has agreed to keep it.`
      : `Saved in ${storage.kind}. The browser may clear it if space runs low or you clear site data, so keep a backup.`;
  const setting = M.catGuideAvailable(list)
    ? h("label", { class: "field" }, h("span", {}, "Completion counts"),
      h("select", { dataset: { key: "set" }, onchange: (e) => editActive((p, t) => ({ ...p, completion_set: e.target.value, updated_utc: t })) },
        h("option", { value: "cat_guide", selected: profile.completion_set === "cat_guide" }, `Units shown in the Cat Guide (${M.statusLabel(list, "in_cat_guide")})`),
        h("option", { value: "all", selected: profile.completion_set === "all" }, "Every unit in the data list")))
    : null;
  return h("section", { class: "card", "aria-labelledby": "h-settings" },
    h("h2", { id: "h-settings" }, "Storage and data"),
    h("p", {}, persistText),
    setting,
    list ? h("details", {}, h("summary", {}, "How sure is each value?"),
      h("table", {},
        h("thead", {}, h("tr", {}, h("th", { scope: "col" }, "Value"), h("th", { scope: "col" }, "Status"), h("th", { scope: "col" }, "Meaning"))),
        h("tbody", {}, Object.entries(FIELD_TEXT).map(([field, label]) => h("tr", {},
          h("td", {}, label), h("td", {}, M.statusLabel(list, field)), h("td", {}, M.STATUS_TEXT[M.statusLabel(list, field)]))))),
      h("p", { class: "hint" }, "No value has been checked against the game by a person yet. If you see a wrong value, use \"Report a wrong value\" below.")) : null);
}

// --- start ----------------------------------------------------------------------

function registerServiceWorker() {
  if (!("serviceWorker" in navigator)) return;
  navigator.serviceWorker.register("sw.js").then((reg) => {
    const offer = (worker) => {
      ui.updateReady = () => {
        worker.postMessage({ type: "SKIP_WAITING" });
      };
      render();
    };
    if (reg.waiting && navigator.serviceWorker.controller) offer(reg.waiting);
    reg.addEventListener("updatefound", () => {
      const worker = reg.installing;
      worker.addEventListener("statechange", () => {
        if (worker.state === "installed" && navigator.serviceWorker.controller) offer(worker);
      });
    });
    let reloading = false;
    navigator.serviceWorker.addEventListener("controllerchange", () => {
      if (reloading || !ui.updateReady) return;
      reloading = true;
      location.reload();
    });
  }, () => {
    // Offline use is a bonus; the app still works online without it.
  });
}

async function loadUnits() {
  const resp = await fetch("data/units.json", { cache: "no-cache" });
  if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
  const doc = await resp.json();
  if (!/^1\./.test(doc.schema_version || "")) throw new Error(`unknown unit list format ${doc.schema_version}`);
  return doc;
}

async function start() {
  try {
    ui.units = await loadUnits();
  } catch (err) {
    ui.loadError = `The unit list could not be loaded (${err && err.message}). If you are offline, open the app once while online so it can work offline later. Your saved collection is not affected.`;
  }
  try {
    const backend = await openBackend({ indexedDB: globalThis.indexedDB, localStorage: (() => { try { return globalThis.localStorage; } catch { return null; } })() });
    const channel = "BroadcastChannel" in globalThis ? new BroadcastChannel("bc-checklist") : null;
    ui.store = new Store(backend, { channel, onChange: () => render() });
    await ui.store.load();
    if (!channel && backend.kind === "localStorage") {
      addEventListener("storage", () => ui.store.load().then(render, () => {}));
    }
  } catch (err) {
    ui.loadError = err instanceof StorageProblem ? err.message : `Saved data could not be opened (${err && err.message}). Nothing was changed.`;
    render();
    return;
  }
  // Bring every profile in line with the loaded list (archive or restore units).
  // One note per changed profile, so no profile's note hides another's.
  if (ui.units) {
    const notes = [];
    for (const p of [...ui.store.profiles]) {
      const change = M.reconcile(p, M.regionList(ui.units, p.region), now());
      if (change.profile !== p) {
        await guarded(() => ui.store.edit(p.profile_id, (cur) => M.reconcile(cur, M.regionList(ui.units, cur.region), now()).profile, { countsAsEdit: false }));
        const note = M.dataChangeNote(p.name, change);
        if (note) notes.push(note);
      }
    }
    if (notes.length && !ui.message) ui.message = { kind: "info", text: notes.join(" ") };
  }
  if (navigator.storage && navigator.storage.persisted) {
    navigator.storage.persisted().then((v) => { ui.persisted = v ? true : null; render(); }, () => {});
  }
  render();
  registerServiceWorker();
}

start();
