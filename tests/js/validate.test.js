// site/app/validate.js must agree with schemas/profile.schema.json on every
// fixture (tests/test_contracts.py checks the same files with jsonschema),
// and must also refuse the fixtures in invariant/.
import assert from "node:assert/strict";
import { test } from "node:test";

import { validateProfileFile } from "../../site/app/validate.js";
import { fixtureFiles } from "./helpers.js";

for (const { name, text } of fixtureFiles("profile", "valid")) {
  test(`valid: ${name}`, () => {
    assert.deepEqual(validateProfileFile(JSON.parse(text)), []);
  });
}

for (const folder of ["invalid", "invariant"]) {
  for (const { name, text } of fixtureFiles("profile", folder)) {
    test(`${folder}: ${name}`, () => {
      const problems = validateProfileFile(JSON.parse(text));
      assert.ok(problems.length > 0, "expected at least one problem");
      for (const p of problems) {
        assert.match(p.path, /^\$/);
        assert.equal(typeof p.message, "string");
        assert.ok(p.message.length > 0);
      }
    });
  }
}

test("problems point at the broken field", () => {
  const doc = JSON.parse(fixtureFiles("profile", "invalid").find((f) => f.name === "SYNTHETIC_level_zero.json").text);
  assert.deepEqual(validateProfileFile(doc), [
    { path: "$.profiles[0].units[0].level", message: "must be a whole number of 1 or more, or null" },
  ]);
});

test("unknown fields are refused with a plain reason", () => {
  const doc = JSON.parse(fixtureFiles("profile", "invalid").find((f) => f.name === "SYNTHETIC_unknown_field.json").text);
  const problems = validateProfileFile(doc);
  assert.equal(problems.length, 1);
  assert.equal(problems[0].path, "$.profiles[0].units[0].SYNTHETIC_extra");
  assert.match(problems[0].message, /newer version/);
});

test("non-objects are refused", () => {
  for (const doc of [null, [], "text", 3]) {
    assert.deepEqual(validateProfileFile(doc), [{ path: "$", message: "the file must hold a JSON object" }]);
  }
});
