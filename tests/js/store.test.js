// site/app/store.js with in-memory fakes of localStorage and BroadcastChannel.
// IndexedDB has no Node implementation here; it is checked in a browser
// (docs/HUMAN_VERIFICATION.md and the browser smoke check in docs/SELF_CHECK.md).
import assert from "node:assert/strict";
import { test } from "node:test";

import { newProfile, updateUnit } from "../../site/app/model.js";
import { Store, StorageProblem, localBackend, memoryBackend, openBackend } from "../../site/app/store.js";

const T = "2026-10-23T00:00:00.000Z";
const UNIT = { unit_id: 4, forms: [{ form: 0, name: "SYNTHETIC unit" }] };

function fakeStorage({ quota = Infinity } = {}) {
  const data = new Map();
  return {
    data,
    getItem: (k) => (data.has(k) ? data.get(k) : null),
    setItem(k, v) {
      if (String(v).length > quota) {
        const err = new Error("full");
        err.name = "QuotaExceededError";
        throw err;
      }
      data.set(k, String(v));
    },
    removeItem: (k) => data.delete(k),
  };
}

function fakeChannelPair() {
  const a = { postMessage: (m) => b.onmessage?.({ data: m }) };
  const b = { postMessage: (m) => a.onmessage?.({ data: m }) };
  return [a, b];
}

test("memory backend saves and edits", async () => {
  const s = await new Store(memoryBackend()).load();
  await s.put(newProfile({ id: "p-1", name: "A", region: "en", now: T }));
  await s.edit("p-1", (p) => updateUnit(p, UNIT, { owned: true }, T));
  const again = await new Store(s.backend).load();
  assert.equal(again.profiles[0].units[0].owned, true);
  assert.equal(again.settings.edits_since_backup, 1);
});

test("two tabs editing the same profile both keep their changes", async () => {
  const storage = fakeStorage();
  const [ca, cb] = fakeChannelPair();
  let bChanged = 0;
  const a = await new Store(localBackend(storage), { channel: ca }).load();
  const b = await new Store(localBackend(storage), { channel: cb, onChange: () => { bChanged += 1; } }).load();
  await a.put(newProfile({ id: "p-1", name: "A", region: "en", now: T }));
  await b.load();
  // b still holds an older copy in memory; its edit is applied to the saved copy.
  await a.edit("p-1", (p) => updateUnit(p, UNIT, { owned: true }, T));
  await b.edit("p-1", (p) => updateUnit(p, UNIT, { wishlist: true }, T));
  const saved = await new Store(localBackend(storage)).load();
  const s = saved.profiles[0].units[0];
  assert.equal(s.owned, true);
  assert.equal(s.wishlist, true);
  await new Promise((r) => setTimeout(r, 0));
  assert.ok(bChanged >= 1, "the other tab was told to reload");
});

test("a full storage refuses the edit and keeps old data in memory and on disk", async () => {
  const storage = fakeStorage();
  const s = await new Store(localBackend(storage)).load();
  await s.put(newProfile({ id: "p-1", name: "A", region: "en", now: T }));
  const before = storage.data.get("bc-checklist:v1");
  const full = await new Store(localBackend({ ...storage, setItem() {
    const err = new Error("full");
    err.name = "QuotaExceededError";
    throw err;
  } })).load();
  await assert.rejects(
    full.edit("p-1", (p) => updateUnit(p, UNIT, { note: "x".repeat(900) }, T)),
    (err) => err instanceof StorageProblem && /full/.test(err.message) && /not saved/.test(err.message),
  );
  assert.equal(full.profiles[0].units.length, 0, "in-memory copy unchanged");
  assert.equal(storage.data.get("bc-checklist:v1"), before, "saved copy unchanged");
});

test("unreadable saved data is reported and left alone", async () => {
  const storage = fakeStorage();
  storage.setItem("bc-checklist:v1", "{not json");
  await assert.rejects(new Store(localBackend(storage)).load(), StorageProblem);
  assert.equal(storage.getItem("bc-checklist:v1"), "{not json");
});

test("an invalid saved profile is kept aside, not dropped", async () => {
  const b = memoryBackend();
  await b.updateProfile("p-bad", () => ({ profile_id: "p-bad", name: "" }));
  await b.updateProfile("p-ok", () => newProfile({ id: "p-ok", name: "OK", region: "jp", now: T }));
  const s = await new Store(b).load();
  assert.deepEqual(s.profiles.map((p) => p.profile_id), ["p-ok"]);
  assert.equal(s.broken.length, 1);
  assert.equal(s.broken[0].profile.profile_id, "p-bad");
  const raw = await b.load();
  assert.equal(raw.profiles.length, 2, "nothing was deleted");
});

test("editing a profile deleted in another tab is refused", async () => {
  const storage = fakeStorage();
  const a = await new Store(localBackend(storage)).load();
  await a.put(newProfile({ id: "p-1", name: "A", region: "en", now: T }));
  const b = await new Store(localBackend(storage)).load();
  await a.remove("p-1");
  await assert.rejects(b.edit("p-1", (p) => p), /no longer exists/);
});

test("backend choice falls back from IndexedDB to localStorage to memory", async () => {
  const brokenIdb = { open() { throw new Error("blocked"); } };
  assert.equal((await openBackend({ indexedDB: brokenIdb, localStorage: fakeStorage() })).kind, "localStorage");
  const throwing = { setItem() { throw new Error("denied"); }, getItem() { return null; }, removeItem() {} };
  const mem = await openBackend({ indexedDB: undefined, localStorage: throwing });
  assert.equal(mem.kind, "memory");
  assert.equal(mem.durable, false);
});
