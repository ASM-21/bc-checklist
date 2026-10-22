// Shared helpers for the Node tests (run by `node --test` from the repo root).
import { readdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

export const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..", "..");

export function readJson(...parts) {
  return JSON.parse(readFileSync(join(ROOT, ...parts), "utf8"));
}

export function fixtureFiles(...parts) {
  const dir = join(ROOT, "fixtures", ...parts);
  const names = readdirSync(dir).filter((n) => n.endsWith(".json")).sort();
  if (names.length === 0) throw new Error(`no fixtures in ${dir}`);
  return names.map((name) => ({ name, text: readFileSync(join(dir, name), "utf8") }));
}
