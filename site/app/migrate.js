// Read a profile backup file: parse, migrate older schema versions, validate.
//
// Rules (docs/DATA_MODEL.md):
// - A file with a newer schema_version than this app knows is refused with a
//   plain message; the app never guesses what newer fields mean.
// - An older file is migrated step by step through MIGRATIONS. Each step is a
//   pure function that returns a new object; the input is never changed.
// - The result is validated after migration. Any problem refuses the import,
//   and the caller keeps the data it already has.

import { PROFILE_FORMAT, PROFILE_SCHEMA_VERSION } from "./contract.js";
import { validateProfileFile } from "./validate.js";

// Each entry: { from: "x.y.z", to: "x.y.z", up(doc) -> new doc }.
// Schema 1.0.0 is the first version, so there is nothing to migrate yet.
export const MIGRATIONS = Object.freeze([]);

export class ImportProblem extends Error {
  constructor(message, problems = []) {
    super(message);
    this.name = "ImportProblem";
    this.problems = problems;
  }
}

export function parseVersion(text) {
  if (typeof text !== "string" || !/^[0-9]+\.[0-9]+\.[0-9]+$/.test(text)) return null;
  return text.split(".").map(Number);
}

export function compareVersions(a, b) {
  const x = parseVersion(a);
  const y = parseVersion(b);
  if (!x || !y) throw new TypeError(`not a version: ${!x ? a : b}`);
  for (let i = 0; i < 3; i += 1) {
    if (x[i] !== y[i]) return x[i] < y[i] ? -1 : 1;
  }
  return 0;
}

// Returns { doc, applied } where applied lists the steps run, such as "0.9.0 -> 1.0.0".
// Throws ImportProblem when the file cannot be brought to the current version.
export function migrateProfileFile(doc, { migrations = MIGRATIONS, current = PROFILE_SCHEMA_VERSION } = {}) {
  if (doc === null || typeof doc !== "object" || Array.isArray(doc) || doc.format !== PROFILE_FORMAT) {
    throw new ImportProblem(
      "This file is not a bc-checklist backup. Choose a file made with Export backup. Your saved data was not changed.",
    );
  }
  const start = doc.schema_version;
  if (!parseVersion(start)) {
    throw new ImportProblem(`This backup has an unreadable schema_version (${JSON.stringify(start)}). Your saved data was not changed.`);
  }
  if (compareVersions(start, current) > 0) {
    throw new ImportProblem(
      `This backup was made by a newer version of bc-checklist (file format ${start}; this app reads up to ${current}). ` +
        "Reload the page to get the newest version, then import again. Your saved data was not changed.",
    );
  }
  let out = structuredClone(doc);
  const applied = [];
  while (out.schema_version !== current) {
    const step = migrations.find((m) => m.from === out.schema_version);
    if (!step) {
      throw new ImportProblem(
        `This backup uses file format ${out.schema_version}, which this app cannot convert. Your saved data was not changed.`,
      );
    }
    const next = step.up(structuredClone(out));
    if (!next || next.schema_version !== step.to || compareVersions(step.to, step.from) <= 0) {
      throw new Error(`migration ${step.from} -> ${step.to} is broken`);
    }
    applied.push(`${step.from} -> ${step.to}`);
    out = next;
  }
  return { doc: out, applied };
}

// Parse, migrate and validate the text of a backup file.
// Returns { ok: true, doc, applied } or { ok: false, message, problems }.
export function readProfileFile(text, options = {}) {
  let parsed;
  try {
    parsed = JSON.parse(text);
  } catch (err) {
    return {
      ok: false,
      message: `This file is not valid JSON (${err.message}). Your saved data was not changed.`,
      problems: [],
    };
  }
  let result;
  try {
    result = migrateProfileFile(parsed, options);
  } catch (err) {
    if (err instanceof ImportProblem) return { ok: false, message: err.message, problems: err.problems };
    throw err;
  }
  const problems = validateProfileFile(result.doc);
  if (problems.length > 0) {
    return {
      ok: false,
      message: `This backup has ${problems.length} problem(s), so nothing was imported. Your saved data was not changed.`,
      problems,
    };
  }
  return { ok: true, doc: result.doc, applied: result.applied };
}
