// Validate a profile backup file (schemas/profile.schema.json) in the browser,
// with no third-party library. Returns a list of problems, each with a path
// such as $.profiles[0].units[2].level and a plain message. An empty list
// means the file is valid.
//
// Besides the schema rules, the app also requires: profile_id values are
// unique, units are sorted by unit_id with no repeats, and forms are sorted.
// The export always writes files this way, so a file that breaks these rules
// was edited by hand or made by another tool.

import {
  COMPLETION_SETS,
  GAME_VERSION_RE,
  LAST_SEEN_NAME_MAX_LENGTH,
  NOTE_MAX_LENGTH,
  PROFILE_FORMAT,
  PROFILE_ID_RE,
  PROFILE_NAME_MAX_LENGTH,
  REGIONS,
  SEMVER_V1_RE,
  UTC_RE,
  codePointLength,
} from "./contract.js";

const isObject = (v) => v !== null && typeof v === "object" && !Array.isArray(v);
const isInt = (v) => typeof v === "number" && Number.isInteger(v);

function checkKeys(obj, required, path, problems) {
  for (const key of required) {
    if (!Object.hasOwn(obj, key)) problems.push({ path, message: `missing field "${key}"` });
  }
  for (const key of Object.keys(obj)) {
    if (!required.includes(key)) {
      problems.push({
        path: `${path}.${key}`,
        message: `unknown field "${key}"; this file may come from a newer version of bc-checklist`,
      });
    }
  }
}

function checkString(value, path, problems, { min = 0, max = Infinity, re = null } = {}) {
  if (typeof value !== "string") {
    problems.push({ path, message: "must be text" });
    return;
  }
  const n = codePointLength(value);
  if (n < min) problems.push({ path, message: `must be at least ${min} character(s) long` });
  if (n > max) problems.push({ path, message: `must be at most ${max} characters long (it has ${n})` });
  if (re && !re.test(value)) problems.push({ path, message: "is not in the expected format" });
}

function checkEnum(value, allowed, path, problems) {
  if (!allowed.includes(value)) {
    problems.push({ path, message: `must be one of ${allowed.join(", ")}` });
  }
}

function checkBool(value, path, problems) {
  if (typeof value !== "boolean") problems.push({ path, message: "must be true or false" });
}

function checkIntOrNull(value, min, path, problems) {
  if (value === null) return;
  if (!isInt(value) || value < min) {
    problems.push({ path, message: `must be a whole number of ${min} or more, or null` });
  }
}

const UNIT_KEYS = [
  "unit_id", "owned", "forms", "level", "plus_level", "wishlist", "note", "archived",
  "last_seen_name",
];

function checkUnit(unit, path, problems) {
  if (!isObject(unit)) {
    problems.push({ path, message: "must be an object" });
    return;
  }
  checkKeys(unit, UNIT_KEYS, path, problems);
  if (Object.hasOwn(unit, "unit_id") && (!isInt(unit.unit_id) || unit.unit_id < 0)) {
    problems.push({ path: `${path}.unit_id`, message: "must be a whole number of 0 or more" });
  }
  for (const key of ["owned", "wishlist", "archived"]) {
    if (Object.hasOwn(unit, key)) checkBool(unit[key], `${path}.${key}`, problems);
  }
  if (Object.hasOwn(unit, "forms")) {
    const forms = unit.forms;
    if (!Array.isArray(forms)) {
      problems.push({ path: `${path}.forms`, message: "must be a list" });
    } else {
      forms.forEach((f, i) => {
        if (!isInt(f) || f < 0) {
          problems.push({ path: `${path}.forms[${i}]`, message: "must be a whole number of 0 or more" });
        }
      });
      if (new Set(forms).size !== forms.length) {
        problems.push({ path: `${path}.forms`, message: "lists the same form twice" });
      } else if (forms.some((f, i) => i > 0 && !(forms[i - 1] < f))) {
        problems.push({ path: `${path}.forms`, message: "must be sorted from lowest to highest" });
      }
      if (forms.length > 0 && Object.hasOwn(unit, "owned") && unit.owned !== true) {
        problems.push({ path: `${path}.owned`, message: "must be true when any form is ticked" });
      }
    }
  }
  if (Object.hasOwn(unit, "level")) checkIntOrNull(unit.level, 1, `${path}.level`, problems);
  if (Object.hasOwn(unit, "plus_level")) checkIntOrNull(unit.plus_level, 0, `${path}.plus_level`, problems);
  if (Object.hasOwn(unit, "note")) checkString(unit.note, `${path}.note`, problems, { max: NOTE_MAX_LENGTH });
  if (Object.hasOwn(unit, "last_seen_name") && unit.last_seen_name !== null) {
    checkString(unit.last_seen_name, `${path}.last_seen_name`, problems, { max: LAST_SEEN_NAME_MAX_LENGTH });
  }
}

const PROFILE_KEYS = [
  "profile_id", "name", "region", "data_game_version", "completion_set", "created_utc",
  "updated_utc", "units",
];

function checkProfile(profile, path, problems) {
  if (!isObject(profile)) {
    problems.push({ path, message: "must be an object" });
    return;
  }
  checkKeys(profile, PROFILE_KEYS, path, problems);
  const has = (k) => Object.hasOwn(profile, k);
  if (has("profile_id")) checkString(profile.profile_id, `${path}.profile_id`, problems, { re: PROFILE_ID_RE });
  if (has("name")) checkString(profile.name, `${path}.name`, problems, { min: 1, max: PROFILE_NAME_MAX_LENGTH });
  if (has("region")) checkEnum(profile.region, REGIONS, `${path}.region`, problems);
  if (has("completion_set")) checkEnum(profile.completion_set, COMPLETION_SETS, `${path}.completion_set`, problems);
  if (has("data_game_version") && profile.data_game_version !== null) {
    checkString(profile.data_game_version, `${path}.data_game_version`, problems, { re: GAME_VERSION_RE });
  }
  for (const key of ["created_utc", "updated_utc"]) {
    if (has(key)) checkString(profile[key], `${path}.${key}`, problems, { re: UTC_RE });
  }
  if (has("units")) {
    if (!Array.isArray(profile.units)) {
      problems.push({ path: `${path}.units`, message: "must be a list" });
      return;
    }
    profile.units.forEach((u, i) => checkUnit(u, `${path}.units[${i}]`, problems));
    const ids = profile.units.map((u) => (isObject(u) ? u.unit_id : undefined));
    if (ids.every(isInt) && ids.some((id, i) => i > 0 && !(ids[i - 1] < id))) {
      problems.push({ path: `${path}.units`, message: "must be sorted by unit_id with each unit listed once" });
    }
  }
}

export function validateProfileFile(doc) {
  const problems = [];
  if (!isObject(doc)) {
    return [{ path: "$", message: "the file must hold a JSON object" }];
  }
  checkKeys(doc, ["format", "schema_version", "exported_utc", "profiles"], "$", problems);
  if (Object.hasOwn(doc, "format") && doc.format !== PROFILE_FORMAT) {
    problems.push({ path: "$.format", message: `must be "${PROFILE_FORMAT}"` });
  }
  if (Object.hasOwn(doc, "schema_version")) {
    checkString(doc.schema_version, "$.schema_version", problems, { re: SEMVER_V1_RE });
  }
  if (Object.hasOwn(doc, "exported_utc")) {
    checkString(doc.exported_utc, "$.exported_utc", problems, { re: UTC_RE });
  }
  if (Object.hasOwn(doc, "profiles")) {
    if (!Array.isArray(doc.profiles)) {
      problems.push({ path: "$.profiles", message: "must be a list" });
    } else {
      if (doc.profiles.length === 0) {
        problems.push({ path: "$.profiles", message: "must hold at least one profile" });
      }
      doc.profiles.forEach((p, i) => checkProfile(p, `$.profiles[${i}]`, problems));
      const ids = doc.profiles.filter(isObject).map((p) => p.profile_id);
      if (new Set(ids).size !== ids.length) {
        problems.push({ path: "$.profiles", message: "two profiles have the same profile_id" });
      }
    }
  }
  return problems;
}
