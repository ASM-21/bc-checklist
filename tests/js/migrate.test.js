// Import path: parse, migrate, validate. Uses SYNTHETIC fixtures and a
// SYNTHETIC migration chain; the real chain is empty at schema 1.0.0.
import assert from "node:assert/strict";
import { test } from "node:test";

import { PROFILE_SCHEMA_VERSION } from "../../site/app/contract.js";
import {
  ImportProblem,
  MIGRATIONS,
  compareVersions,
  migrateProfileFile,
  readProfileFile,
} from "../../site/app/migrate.js";
import { fixtureFiles } from "./helpers.js";

const full = fixtureFiles("profile", "valid").find((f) => f.name === "SYNTHETIC_full.json").text;

test("no real migrations exist yet at schema 1.0.0", () => {
  assert.equal(PROFILE_SCHEMA_VERSION, "1.0.0");
  assert.deepEqual([...MIGRATIONS], []);
});

test("compareVersions compares as integer tuples", () => {
  assert.equal(compareVersions("1.10.0", "1.9.0"), 1);
  assert.equal(compareVersions("1.0.0", "1.0.0"), 0);
  assert.equal(compareVersions("0.9.9", "1.0.0"), -1);
});

for (const { name, text } of fixtureFiles("profile", "valid")) {
  test(`current-version file reads back unchanged: ${name}`, () => {
    const result = readProfileFile(text);
    assert.equal(result.ok, true);
    assert.deepEqual(result.applied, []);
    assert.deepEqual(result.doc, JSON.parse(text));
  });
}

for (const { name, text } of [...fixtureFiles("profile", "invalid"), ...fixtureFiles("profile", "invariant")]) {
  test(`refused with a message: ${name}`, () => {
    const result = readProfileFile(text);
    assert.equal(result.ok, false);
    assert.match(result.message, /not changed/);
  });
}

test("newer schema versions are refused, not guessed", () => {
  for (const v of ["1.0.1", "1.1.0", "2.0.0"]) {
    const doc = JSON.parse(full);
    doc.schema_version = v;
    const result = readProfileFile(JSON.stringify(doc));
    assert.equal(result.ok, false);
    assert.match(result.message, /newer version of bc-checklist/);
  }
});

test("not JSON, wrong format and bad version are refused", () => {
  assert.match(readProfileFile("{nope").message, /not valid JSON/);
  assert.match(readProfileFile(JSON.stringify({ format: "x" })).message, /not a bc-checklist backup/);
  assert.match(readProfileFile("[]").message, /not a bc-checklist backup/);
  const doc = JSON.parse(full);
  doc.schema_version = "one";
  assert.match(readProfileFile(JSON.stringify(doc)).message, /unreadable schema_version/);
});

// SYNTHETIC history: 0.8.0 called the note field "memo"; 0.9.0 had no "archived".
const SYNTHETIC_CHAIN = [
  {
    from: "0.8.0",
    to: "0.9.0",
    up(doc) {
      for (const p of doc.profiles) {
        for (const u of p.units) {
          u.note = u.memo;
          delete u.memo;
        }
      }
      return { ...doc, schema_version: "0.9.0" };
    },
  },
  {
    from: "0.9.0",
    to: "1.0.0",
    up(doc) {
      for (const p of doc.profiles) for (const u of p.units) u.archived = false;
      return { ...doc, schema_version: "1.0.0" };
    },
  },
];

function toV080(doc) {
  const old = structuredClone(doc);
  old.schema_version = "0.8.0";
  for (const p of old.profiles) {
    for (const u of p.units) {
      u.memo = u.note;
      delete u.note;
      delete u.archived;
    }
  }
  return old;
}

test("SYNTHETIC chain migrates step by step and loses nothing", () => {
  const current = JSON.parse(full);
  for (const p of current.profiles) for (const u of p.units) u.archived = false;
  const old = toV080(current);
  const before = JSON.stringify(old);
  const result = readProfileFile(before, { migrations: SYNTHETIC_CHAIN });
  assert.equal(result.ok, true, JSON.stringify(result.problems));
  assert.deepEqual(result.applied, ["0.8.0 -> 0.9.0", "0.9.0 -> 1.0.0"]);
  assert.deepEqual(result.doc, current);
  assert.equal(JSON.stringify(old), before, "the input object must not change");
});

test("a gap in the chain is refused", () => {
  const old = toV080(JSON.parse(full));
  const result = readProfileFile(JSON.stringify(old), { migrations: SYNTHETIC_CHAIN.slice(1) });
  assert.equal(result.ok, false);
  assert.match(result.message, /cannot convert/);
});

test("a broken migration is a bug, not an import problem", () => {
  const old = toV080(JSON.parse(full));
  const broken = [{ from: "0.8.0", to: "1.0.0", up: (d) => ({ ...d }) }];
  assert.throws(() => migrateProfileFile(old, { migrations: broken }), /is broken/);
  assert.ok(!(new ImportProblem("x") instanceof TypeError));
});
