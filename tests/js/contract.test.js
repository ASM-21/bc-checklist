// The constants in site/app/contract.js must match the JSON Schemas.
import assert from "node:assert/strict";
import { test } from "node:test";

import * as C from "../../site/app/contract.js";
import { readJson } from "./helpers.js";

const profile = readJson("schemas", "profile.schema.json");
const owned = readJson("schemas", "owned.schema.json");
const units = readJson("schemas", "units.schema.json");
const pdefs = profile.$defs;

test("schema versions match the schemas' defaults", () => {
  assert.equal(C.PROFILE_SCHEMA_VERSION, profile.properties.schema_version.default);
  assert.equal(C.OWNED_SCHEMA_VERSION, owned.properties.schema_version.default);
  assert.equal(C.UNITS_SCHEMA_VERSION, units.properties.schema_version.default);
});

test("regions, completion sets and format marker match", () => {
  assert.deepEqual([...C.REGIONS], pdefs.profile.properties.region.enum);
  assert.deepEqual([...C.REGIONS], owned.properties.region.enum);
  assert.deepEqual([...C.COMPLETION_SETS], pdefs.profile.properties.completion_set.enum);
  assert.equal(C.PROFILE_FORMAT, profile.properties.format.const);
});

test("length limits match", () => {
  assert.equal(C.PROFILE_NAME_MAX_LENGTH, pdefs.profile.properties.name.maxLength);
  assert.equal(C.NOTE_MAX_LENGTH, pdefs.unit_state.properties.note.maxLength);
  assert.equal(C.LAST_SEEN_NAME_MAX_LENGTH, pdefs.unit_state.properties.last_seen_name.maxLength);
});

test("patterns match", () => {
  assert.equal(C.SEMVER_V1_RE.source, profile.properties.schema_version.pattern);
  assert.equal(C.UTC_RE.source, profile.properties.exported_utc.pattern);
  assert.equal(C.GAME_VERSION_RE.source, owned.properties.game_version.pattern);
  assert.equal(C.PROFILE_ID_RE.source, pdefs.profile.properties.profile_id.pattern);
});

test("codePointLength counts an emoji once", () => {
  assert.equal(C.codePointLength("a\u{1F431}b"), 3);
  assert.equal("a\u{1F431}b".length, 4);
});
