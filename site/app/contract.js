// Constants shared by the app and its tests. They mirror the JSON Schemas in
// schemas/; tests/js/contract.test.js fails if the two drift apart.

export const REGIONS = Object.freeze(["en", "jp", "kr", "tw"]);
export const COMPLETION_SETS = Object.freeze(["cat_guide", "all"]);

export const PROFILE_FORMAT = "bc-checklist-profiles";
export const PROFILE_SCHEMA_VERSION = "1.0.0";
export const OWNED_SCHEMA_VERSION = "1.0.0";
export const UNITS_SCHEMA_VERSION = "1.1.0";

export const PROFILE_NAME_MAX_LENGTH = 60;
export const NOTE_MAX_LENGTH = 1000;
export const LAST_SEEN_NAME_MAX_LENGTH = 200;

export const SEMVER_V1_RE = /^1\.[0-9]+\.[0-9]+$/;
export const GAME_VERSION_RE = /^[0-9]+(\.[0-9]+)*$/;
export const UTC_RE = /^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{1,6})?Z$/;
export const PROFILE_ID_RE = /^[A-Za-z0-9_-]{1,64}$/;

// Length in Unicode code points, which is how JSON Schema counts maxLength.
// String.prototype.length counts UTF-16 units, so an emoji would count twice.
export function codePointLength(text) {
  let n = 0;
  for (const _ of text) n += 1;
  return n;
}
