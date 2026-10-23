// Saving profiles in this browser, and nowhere else.
//
// Backends, tried in order: IndexedDB, then localStorage, then memory only
// (nothing survives a reload; the app says so). Every edit is a
// read-modify-write of one profile inside one backend operation, so two open
// tabs never overwrite each other's changes; the other tab is told through a
// BroadcastChannel (or the storage event) and reloads its copy.
//
// A failed write throws StorageProblem and leaves both the saved data and the
// in-memory copy as they were. Nothing here ever deletes a profile unless the
// player asked for it.

import { makeBackup } from "./model.js";
import { validateProfileFile } from "./validate.js";

export class StorageProblem extends Error {
  constructor(message) {
    super(message);
    this.name = "StorageProblem";
  }
}

const DB_NAME = "bc-checklist";
const LS_KEY = "bc-checklist:v1";
const DEFAULT_SETTINGS = Object.freeze({
  active_profile_id: null,
  last_backup_utc: null,
  edits_since_backup: 0,
});

function explain(err) {
  const name = err && err.name;
  if (name === "QuotaExceededError") {
    return "The browser says its storage for this site is full. Your change was not saved. Export a backup, then free space or delete a profile.";
  }
  return `The browser refused to save (${name || "error"}: ${err && err.message}). Your change was not saved; your earlier data is unchanged.`;
}

// --- memory ------------------------------------------------------------------

export function memoryBackend() {
  const profiles = new Map();
  let settings = { ...DEFAULT_SETTINGS };
  return {
    kind: "memory",
    durable: false,
    async load() {
      return { profiles: [...profiles.values()].map((p) => structuredClone(p)), settings: { ...settings } };
    },
    async updateProfile(id, fn) {
      const next = fn(profiles.has(id) ? structuredClone(profiles.get(id)) : null);
      if (next === null) profiles.delete(id);
      else profiles.set(id, structuredClone(next));
      return next;
    },
    async putSettings(s) {
      settings = { ...s };
    },
  };
}

// --- localStorage ------------------------------------------------------------

export function localBackend(storage, key = LS_KEY) {
  function read() {
    let raw;
    try {
      raw = storage.getItem(key);
    } catch (err) {
      throw new StorageProblem(explain(err));
    }
    if (raw === null) return { profiles: {}, settings: { ...DEFAULT_SETTINGS } };
    try {
      const data = JSON.parse(raw);
      return { profiles: data.profiles || {}, settings: { ...DEFAULT_SETTINGS, ...(data.settings || {}) } };
    } catch {
      throw new StorageProblem("The saved data in this browser cannot be read. Nothing was changed; it is kept as it is.");
    }
  }
  function write(data) {
    try {
      storage.setItem(key, JSON.stringify(data));
    } catch (err) {
      throw new StorageProblem(explain(err));
    }
  }
  return {
    kind: "localStorage",
    durable: true,
    async load() {
      const data = read();
      return { profiles: Object.values(data.profiles), settings: data.settings };
    },
    async updateProfile(id, fn) {
      const data = read();
      const next = fn(Object.hasOwn(data.profiles, id) ? data.profiles[id] : null);
      if (next === null) delete data.profiles[id];
      else data.profiles[id] = next;
      write(data);
      return next;
    },
    async putSettings(s) {
      const data = read();
      data.settings = { ...s };
      write(data);
    },
  };
}

// --- IndexedDB ---------------------------------------------------------------

function request(req) {
  return new Promise((resolve, reject) => {
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

export async function idbBackend(idb) {
  const open = idb.open(DB_NAME, 1);
  open.onupgradeneeded = () => {
    const db = open.result;
    if (!db.objectStoreNames.contains("profiles")) db.createObjectStore("profiles", { keyPath: "profile_id" });
    if (!db.objectStoreNames.contains("meta")) db.createObjectStore("meta");
  };
  const db = await request(open);
  function tx(stores, mode, body) {
    return new Promise((resolve, reject) => {
      let result;
      let failure = null;
      let t;
      try {
        t = db.transaction(stores, mode);
      } catch (err) {
        reject(new StorageProblem(explain(err)));
        return;
      }
      t.oncomplete = () => resolve(result);
      t.onabort = () => reject(failure || new StorageProblem(explain(t.error)));
      t.onerror = () => {};
      const fail = (err) => {
        failure = err instanceof StorageProblem ? err : new StorageProblem(explain(err));
        try {
          t.abort();
        } catch {
          // already finished
        }
      };
      try {
        body(t, (value) => {
          result = value;
        }, fail);
      } catch (err) {
        fail(err);
      }
    });
  }
  return {
    kind: "IndexedDB",
    durable: true,
    async load() {
      return tx(["profiles", "meta"], "readonly", (t, done) => {
        const out = { profiles: [], settings: { ...DEFAULT_SETTINGS } };
        t.objectStore("profiles").getAll().onsuccess = (e) => {
          out.profiles = e.target.result;
        };
        t.objectStore("meta").get("settings").onsuccess = (e) => {
          if (e.target.result) out.settings = { ...DEFAULT_SETTINGS, ...e.target.result };
        };
        done(out);
      });
    },
    async updateProfile(id, fn) {
      return tx(["profiles"], "readwrite", (t, done, fail) => {
        const store = t.objectStore("profiles");
        store.get(id).onsuccess = (e) => {
          let next;
          try {
            next = fn(e.target.result ?? null);
          } catch (err) {
            fail(err);
            return;
          }
          if (next === null) store.delete(id);
          else store.put(next);
          done(next);
        };
      });
    },
    async putSettings(s) {
      return tx(["meta"], "readwrite", (t) => {
        t.objectStore("meta").put({ ...s }, "settings");
      });
    },
  };
}

// Pick the best backend that works here. env holds indexedDB and localStorage
// (passed in so tests can replace them).
export async function openBackend(env) {
  if (env.indexedDB) {
    try {
      return await idbBackend(env.indexedDB);
    } catch {
      // fall through: private windows and some browsers block IndexedDB
    }
  }
  try {
    const ls = env.localStorage;
    if (ls) {
      ls.setItem(`${LS_KEY}:probe`, "1");
      ls.removeItem(`${LS_KEY}:probe`);
      return localBackend(ls);
    }
  } catch {
    // fall through to memory
  }
  return memoryBackend();
}

// --- the store ---------------------------------------------------------------

export class Store {
  constructor(backend, { channel = null, onChange = () => {} } = {}) {
    this.backend = backend;
    this.channel = channel;
    this.onChange = onChange;
    this.profiles = [];
    this.broken = [];
    this.settings = { ...DEFAULT_SETTINGS };
    if (channel) {
      channel.onmessage = () => {
        this.load().then(() => this.onChange("other-tab"), () => {});
      };
    }
  }

  async load() {
    const { profiles, settings } = await this.backend.load();
    const good = [];
    const broken = [];
    for (const p of profiles) {
      const problems = validateProfileFile(makeBackup([p], "1970-01-01T00:00:00Z"));
      if (problems.length === 0) good.push(p);
      else broken.push({ profile: p, problems });
    }
    good.sort((a, b) => a.created_utc.localeCompare(b.created_utc) || a.profile_id.localeCompare(b.profile_id));
    this.profiles = good;
    this.broken = broken;
    this.settings = { ...DEFAULT_SETTINGS, ...settings };
    return this;
  }

  profile(id) {
    return this.profiles.find((p) => p.profile_id === id) || null;
  }

  _notify() {
    if (this.channel) {
      try {
        this.channel.postMessage({ type: "changed" });
      } catch {
        // a closed channel is not a reason to fail a save
      }
    }
  }

  _replaceLocal(id, next) {
    const rest = this.profiles.filter((p) => p.profile_id !== id);
    this.profiles = next === null ? rest : [...rest, next].sort(
      (a, b) => a.created_utc.localeCompare(b.created_utc) || a.profile_id.localeCompare(b.profile_id),
    );
  }

  // fn gets the latest saved copy of the profile and returns the new one.
  async edit(id, fn, { countsAsEdit = true } = {}) {
    const next = await this.backend.updateProfile(id, (current) => {
      if (current === null) throw new StorageProblem("This profile no longer exists. It may have been deleted in another tab.");
      return fn(current);
    });
    this._replaceLocal(id, next);
    if (countsAsEdit) {
      try {
        await this.saveSettings({ edits_since_backup: this.settings.edits_since_backup + 1 });
      } catch {
        // the edit itself is saved; the backup reminder counter is not essential
      }
    }
    this._notify();
    return next;
  }

  async put(profile) {
    const next = await this.backend.updateProfile(profile.profile_id, () => profile);
    this._replaceLocal(profile.profile_id, next);
    this._notify();
    return next;
  }

  async remove(id) {
    await this.backend.updateProfile(id, () => null);
    this._replaceLocal(id, null);
    this._notify();
  }

  async saveSettings(patch) {
    const next = { ...this.settings, ...patch };
    await this.backend.putSettings(next);
    this.settings = next;
  }
}
