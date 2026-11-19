"""The static site: privacy rules, safety text, offline files, and JS outputs.

The JS outputs (backup and owned.json) are produced by running the app's own
model.js in Node and then checked against the published schemas here, so the
browser code and the schemas cannot drift apart.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from html.parser import HTMLParser

import pytest

from src import site_version
from src.refresh.contracts import ROOT, schema_errors
from tools.site_offline_check import load_allowlist, scan_site

SITE = ROOT / "site"
INDEX = (SITE / "index.html").read_text(encoding="utf-8")
JS = {p.relative_to(SITE).as_posix(): p.read_text(encoding="utf-8")
      for p in sorted(SITE.rglob("*.js"))}
WARNING = ("This tool never asks for your transfer code or confirmation code. "
           "Never enter them anywhere.")
NON_AFFILIATION = ("Unofficial fan project. Not affiliated with or endorsed by PONOS Corp. "
                   "The Battle Cats, its names and its game data are the property of PONOS.")


class _Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags: list[tuple[str, dict]] = []
        self.inline_script = False
        self._in_script = False

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        self._in_script = tag == "script"

    def handle_endtag(self, tag):
        self._in_script = False

    def handle_data(self, data):
        if self._in_script and data.strip():
            self.inline_script = True


TAGS = _Tags()
TAGS.feed(INDEX)


def csp() -> str:
    metas = [a for t, a in TAGS.tags if t == "meta"
             and a.get("http-equiv", "").lower() == "content-security-policy"]
    assert len(metas) == 1
    return metas[0]["content"]


def test_csp_blocks_other_origins():
    policy = {d.split()[0]: d.split()[1:] for d in csp().split(";") if d.strip()}
    assert policy["default-src"] == ["'none'"]
    for directive in ("script-src", "style-src", "img-src", "connect-src", "manifest-src",
                      "worker-src"):
        assert policy[directive] == ["'self'"], directive
    assert policy["object-src"] == ["'none'"] and policy["base-uri"] == ["'none'"]
    assert "unsafe" not in csp() and "http" not in csp()


def test_no_inline_script_or_style():
    assert not TAGS.inline_script
    assert all("style" not in a for _, a in TAGS.tags)
    assert all(not k.startswith("on") for _, a in TAGS.tags for k in a)
    assert "<style" not in INDEX


def test_no_external_loads_in_the_built_site():
    findings = scan_site(SITE, load_allowlist(ROOT / "tools" / "site_offline_allow.txt"), ROOT)
    assert findings == []


def test_page_basics_and_safety_text():
    html = [a for t, a in TAGS.tags if t == "html"][0]
    assert html["lang"] == "en"
    assert any(t == "meta" and a.get("name") == "viewport" for t, a in TAGS.tags)
    assert WARNING in INDEX
    assert NON_AFFILIATION in INDEX


def test_js_never_sends_data_or_builds_markup_from_text():
    for name, text in JS.items():
        assert "innerHTML" not in text and "outerHTML" not in text, name
        assert "eval(" not in text and "new Function" not in text, name
        assert "XMLHttpRequest" not in text and "sendBeacon" not in text, name
        assert "WebSocket" not in text, name
        for call in re.findall(r"fetch\(([^,)]*)", text):
            assert call.strip() in ('"data/units.json"', "req"), (name, call)


def test_js_imports_resolve():
    for name, text in JS.items():
        for target in re.findall(r'from "(\./[^"]+)"', text):
            assert (SITE / name).parent.joinpath(target).resolve().is_file(), (name, target)


def test_service_worker_is_current():
    assert site_version.problems() == []


def test_service_worker_install_bypasses_http_cache():
    # Stage 3 audit: GitHub Pages lets browsers keep files for a while, so a new
    # worker filling its cache from the HTTP cache could mix old and new modules.
    sw = (SITE / "sw.js").read_text(encoding="utf-8")
    install = sw[sw.index('addEventListener("install"'):sw.index('addEventListener("activate"')]
    assert 'cache: "reload"' in install
    assert "cache.addAll(FILES)" not in install


def test_hidden_file_input_is_out_of_the_tab_order():
    # Stage 3 audit: keyboard focus landed on the invisible, unlabeled file input.
    main = (SITE / "app" / "main.js").read_text(encoding="utf-8")
    line = next(x for x in main.splitlines() if 'id: "import-file"' in x)
    assert 'tabindex: "-1"' in line and '"aria-hidden": "true"' in line


def test_manifest():
    manifest = json.loads((SITE / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert manifest["start_url"] == "./" and manifest["scope"] == "./"
    for icon in manifest["icons"]:
        assert (SITE / icon["src"]).is_file()


NODE = shutil.which("node")
EXPORT_SCRIPT = """
import { readFileSync } from "node:fs";
import * as M from "./site/app/model.js";
const units = JSON.parse(readFileSync("site/data/units.json", "utf8"));
const out = {};
for (const region of ["en", "jp"]) {
  const list = M.regionList(units, region);
  const t0 = "2026-10-23T00:00:00.000Z";
  let p = M.newProfile({ id: `p-${region}`, name: `Check ${region}`, region, now: t0 });
  p = M.reconcile(p, list, "2026-10-23T00:00:00.000Z").profile;
  list.units.slice(0, 40).forEach((u, i) => {
    const forms = u.forms.map((f) => f.form).filter((_, k) => (i + k) % 2 === 0);
    p = M.updateUnit(p, u, { owned: i % 3 !== 0, forms: i % 5 === 0 ? [] : forms,
      level: i % 4 === 0 ? null : 1 + i, plus_level: i % 6 === 0 ? 0 : null,
      wishlist: i % 7 === 0, note: i % 9 === 0 ? "note" : "" }, "2026-10-23T00:00:00.000Z");
  });
  out[region] = { profile: p, owned: M.toOwned(p, list) };
}
out.backup = M.makeBackup([out.en.profile, out.jp.profile], "2026-10-23T00:00:00.000Z");
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def js_exports():
    if NODE is None:
        pytest.skip("node is not installed")
    proc = subprocess.run([NODE, "--input-type=module", "-e", EXPORT_SCRIPT], cwd=ROOT,
                          capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


def test_js_backup_matches_profile_schema(js_exports):
    assert schema_errors("profile", js_exports["backup"]) == []


@pytest.mark.parametrize("region", ["en", "jp"])
def test_js_owned_json_matches_owned_schema(js_exports, region):
    doc = js_exports[region]["owned"]["doc"]
    assert schema_errors("owned", doc) == []
    pairs = [(u["unit_id"], u["form"]) for u in doc["units"]]
    assert pairs == sorted(set(pairs)), "sorted, no repeated pair"
    units = json.loads((SITE / "data" / "units.json").read_text(encoding="utf-8"))
    block = next(b for b in units["regions"] if b["region"] == region)
    listed = {(u["unit_id"], f["form"]) for u in block["units"] for f in u["forms"]}
    assert set(pairs) <= listed, "only forms the unit list has"
    assert doc["game_version"] == block["game_version"]
    assert js_exports[region]["owned"]["skipped"] > 0


OLD_SAVE_SCRIPT = """
import { readFileSync } from "node:fs";
import * as M from "./site/app/model.js";
const units = JSON.parse(readFileSync("site/data/units.json", "utf8"));
const old = JSON.parse(readFileSync("fixtures/saves/backup-on-b584f08-list.json", "utf8"));
const t = "2026-11-19T00:00:00.000Z";
const list = (p) => M.regionList(units, p.region);
const profiles = old.profiles.map((p) => M.reconcile(p, list(p), t).profile);
const owned = Object.fromEntries(profiles.map((p) => [p.region, M.toOwned(p, list(p))]));
console.log(JSON.stringify({ backup: M.makeBackup(profiles, t), owned }));
"""


@pytest.fixture(scope="module")
def old_save_exports():
    if NODE is None:
        pytest.skip("node is not installed")
    proc = subprocess.run([NODE, "--input-type=module", "-e", OLD_SAVE_SCRIPT], cwd=ROOT,
                          capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


def test_old_save_exports_match_the_schemas(old_save_exports):
    # A save made on the b584f08 list, exported after the data change (tests/js/saves.test.js).
    assert schema_errors("profile", old_save_exports["backup"]) == []
    for region, result in old_save_exports["owned"].items():
        assert schema_errors("owned", result["doc"]) == [], region
