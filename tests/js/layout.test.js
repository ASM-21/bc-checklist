// The site in headless Chromium at phone width (360 px): long profile names
// must not make the page scroll sideways, and the full name stays reachable.
// Needs Playwright with its Chromium; where it is not installed (for example
// in CI) the test is skipped with a note, never passed (docs/DECISIONS.md D56).
import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { readFile } from "node:fs/promises";
import { createServer } from "node:http";
import { createRequire } from "node:module";
import { extname, join, normalize } from "node:path";
import { test } from "node:test";

import { ROOT } from "./helpers.js";

let chromium = null;
try {
  ({ chromium } = createRequire(import.meta.url)("playwright"));
} catch {
  chromium = null;
}
// Playwright can be installed without its browser (it then asks for
// `npx playwright install`). Skip with a note in that case too, as D56 says.
let skipReason = false;
if (!chromium) skipReason = "Playwright is not installed here";
else {
  let exe = "";
  try {
    exe = chromium.executablePath();
  } catch {
    exe = "";
  }
  if (!exe || !existsSync(exe)) skipReason = "Playwright is installed but its Chromium is not (npx playwright install chromium)";
}

const SITE = join(ROOT, "site");
const TYPES = {
  ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css",
  ".json": "application/json", ".svg": "image/svg+xml", ".webmanifest": "application/manifest+json",
};

function serve() {
  const server = createServer(async (req, res) => {
    const path = normalize(decodeURIComponent(new URL(req.url, "http://x").pathname)).replace(/^([/\\])+/, "");
    const file = join(SITE, path === "" ? "index.html" : path);
    if (!file.startsWith(SITE)) {
      res.writeHead(403).end();
      return;
    }
    try {
      const body = await readFile(file);
      res.writeHead(200, { "content-type": TYPES[extname(file)] || "application/octet-stream" }).end(body);
    } catch {
      res.writeHead(404).end();
    }
  });
  return new Promise((ok) => server.listen(0, "127.0.0.1", () => ok(server)));
}

// Both at the 60-character limit: one with spaces, one with none.
const SPACED = "SYNTHETIC profile name long enough to fill a phone screen ok";
const UNBROKEN = `SYNTHETIC_${"x".repeat(50)}`;

test("long profile names do not make the page scroll sideways at 360 px", { skip: skipReason }, async () => {
  assert.equal(SPACED.length, 60);
  assert.equal(UNBROKEN.length, 60);
  const server = await serve();
  // Launch inside the try: if Chromium fails to start, the server must still
  // close, or its open socket keeps node --test running forever.
  let browser = null;
  try {
    browser = await chromium.launch();
    const page = await browser.newPage({ viewport: { width: 360, height: 740 }, hasTouch: true });
    await page.goto(`http://127.0.0.1:${server.address().port}/`);
    for (const name of [SPACED, UNBROKEN]) {
      if (name === UNBROKEN) await page.locator("summary", { hasText: "Add another profile" }).click();
      await page.locator("#new-name").fill(name);
      await page.getByRole("button", { name: "Create profile" }).click();
      await page.locator("#profile-select").waitFor();
      await page.waitForFunction((n) => document.querySelector("#profile-select").selectedOptions[0]?.textContent.includes(n), name);
    }
    const widths = await page.evaluate(() => ({ scroll: document.documentElement.scrollWidth, client: document.documentElement.clientWidth }));
    assert.ok(widths.scroll <= widths.client, `page is ${widths.scroll} px wide on a ${widths.client} px screen`);
    const picker = await page.evaluate(() => {
      const s = document.querySelector("#profile-select");
      return { right: s.getBoundingClientRect().right, title: s.title, options: [...s.options].map((o) => o.textContent) };
    });
    assert.ok(picker.right <= widths.client, `the profile picker ends at ${picker.right} px`);
    assert.ok(picker.title.includes(UNBROKEN), "the picker's title holds the active profile's full name");
    for (const name of [SPACED, UNBROKEN]) assert.ok(picker.options.some((t) => t.includes(name)), "every option holds the full name");
  } finally {
    await browser?.close();
    server.close();
  }
});
