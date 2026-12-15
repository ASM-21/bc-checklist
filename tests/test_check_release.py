"""src/refresh/check_release.py offline: SYNTHETIC API answers, real fixture zips."""

from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from pathlib import Path

import pytest

from src.refresh import build_units, check_release
from src.refresh.contracts import ROOT
from tools.polite_http import PoliteClient
from tools.stable_json import dumps

FIX = ROOT / "fixtures" / "bc-dataset"
COMMIT = "17e53266ed28a26d561f740e82436f2a8b1d763b"


def make_zip(folder: Path, dest: Path) -> bytes:
    with zipfile.ZipFile(dest, "w") as archive:
        for path in sorted(folder.rglob("*")):
            if path.is_file() and path.name != "README.md":
                archive.write(path, path.relative_to(folder).as_posix())
    return dest.read_bytes()


def release(tag: str, *, draft=False, prerelease=False, digest=None, asset_name=None):
    asset = {"name": asset_name or f"bc-dataset-{tag}.zip",
             "browser_download_url": f"https://example.invalid/{tag}.zip"}
    if digest:
        asset["digest"] = f"sha256:{digest}"
    return {"tag_name": tag, "draft": draft, "prerelease": prerelease, "assets": [asset]}


@pytest.fixture
def env(tmp_path):
    out = tmp_path / "data"
    out.mkdir()
    units, prov = build_units.build([FIX / "en-15.6.1", FIX / "jp-15.7.2"],
                                    repo=build_units.DEFAULT_REPO, tags={}, commit=COMMIT,
                                    retrieved_utc="2026-10-22T21:45:53Z",
                                    field_map=build_units.load_field_map())
    (out / "units.json").write_text(dumps(units), encoding="utf-8")
    (out / "PROVENANCE.json").write_text(dumps(prov), encoding="utf-8")
    zips = {}
    for label in ("en-15.6.1", "jp-15.7.2"):
        zips[label] = make_zip(FIX / label, tmp_path / f"{label}.zip")
    return tmp_path, out, zips


def client(tmp_path: Path, releases: list, zips: dict[str, bytes]) -> PoliteClient:
    api = tmp_path / "SYNTHETIC_releases.json"
    api.write_text(json.dumps(releases), encoding="utf-8")
    fixtures = {check_release.API: api}
    for label in zips:
        fixtures[f"https://example.invalid/{label}.zip"] = tmp_path / f"{label}.zip"
    return PoliteClient(offline=True, fixtures=fixtures, cache_dir=tmp_path / "cache")


def test_newest_release_per_region_ignores_drafts_and_odd_tags():
    best = check_release.newest_releases([
        release("en-14.7.0"), release("en-15.6.0", draft=True), release("en-15.0.0"),
        release("jp-15.0.0", prerelease=True), release("v1.0.0"),
        release("kr-14.7.0", asset_name="other.zip"),
    ])
    assert {r: b["tag"] for r, b in best.items()} == {"en": "en-15.0.0"}


def test_waiting_while_a_region_has_no_release(env):
    tmp, out, zips = env
    before = (out / "units.json").read_bytes()
    result = check_release.run(client(tmp, [release("en-15.6.1")], zips), dry_run=False,
                               out=out, work=tmp / "work")
    assert result["decision"] == "waiting" and not result["changed"]
    assert (out / "units.json").read_bytes() == before


def test_builds_from_tagged_releases(env):
    tmp, out, zips = env
    rels = [release("en-15.6.1", digest=hashlib.sha256(zips["en-15.6.1"]).hexdigest()),
            release("jp-15.7.2")]
    result = check_release.run(client(tmp, rels, zips), dry_run=False, out=out,
                               work=tmp / "work")
    assert result["decision"] == "build" and result["changed"]
    units = json.loads((out / "units.json").read_text(encoding="utf-8"))
    assert units["dataset_tag"] == "en-15.6.1,jp-15.7.2" and units["dataset_commit"] is None
    # A second run finds nothing new.
    again = check_release.run(client(tmp, rels, zips), dry_run=False, out=out,
                              work=tmp / "work")
    assert again["decision"] == "up-to-date"


def test_digest_mismatch_stops_and_writes_nothing(env):
    tmp, out, zips = env
    before = (out / "units.json").read_bytes()
    rels = [release("en-15.6.1", digest="0" * 64), release("jp-15.7.2")]
    with pytest.raises(check_release.FetchProblem, match="hash to"):
        check_release.run(client(tmp, rels, zips), dry_run=False, out=out, work=tmp / "work")
    assert (out / "units.json").read_bytes() == before


def test_dry_run_downloads_nothing(env):
    tmp, out, zips = env
    rels = [release("en-15.6.1"), release("jp-15.7.2")]
    result = check_release.run(client(tmp, rels, zips), dry_run=True, out=out, work=tmp / "work")
    assert result["decision"] == "build" and not (tmp / "work").exists()


def test_main_reports_fetch_errors_with_a_failure_key(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("BC_OFFLINE", "1")
    monkeypatch.delenv("BC_HTTP_FIXTURES", raising=False)
    gh = tmp_path / "out.txt"
    out = tmp_path / "data"
    out.mkdir()
    shutil.copy(ROOT / "site" / "data" / "units.json", out / "units.json")
    code = check_release.main(["--github-output", str(gh), "--out", str(out)])
    assert code == 2
    assert "failure_key=refresh:fetch" in gh.read_text(encoding="utf-8")
    assert "changed=false" in gh.read_text(encoding="utf-8")
    err = capsys.readouterr().err
    assert "What to do" in err and "Traceback" not in err


def test_build_moves_the_inputs_with_the_list(env):
    """The samples, data dictionary and provenance in docs/inputs/bc-dataset/ are copied
    from the same zips, so tests/test_units_data.py checks the new list against its own
    releases (issue #4)."""
    tmp, out, zips = env
    inputs = tmp / "inputs"
    shutil.copytree(ROOT / "docs" / "inputs" / "bc-dataset", inputs)
    rels = [release("en-15.6.1"), release("jp-15.7.2")]
    result = check_release.run(client(tmp, rels, zips), dry_run=False, out=out,
                               work=tmp / "work", inputs=inputs)
    assert result["changed"]
    prov = json.loads((inputs / "PROVENANCE.json").read_text(encoding="utf-8"))
    assert prov["tag"] == {"en": "en-15.6.1", "jp": "jp-15.7.2"}
    assert prov["release_assets"]["en-15.6.1"]["sha256"] == \
        hashlib.sha256(zips["en-15.6.1"]).hexdigest()
    for name, digest in prov["files_sha256"].items():
        assert hashlib.sha256((inputs / name).read_bytes()).hexdigest() == digest, name
    for region, label in (("en", "en-15.6.1"), ("jp", "jp-15.7.2")):
        versions = (FIX / label / "csv" / "_versions.csv").read_bytes()
        assert (inputs / "samples" / region / "_versions.csv").read_bytes() == versions
        rows = (inputs / "samples" / region / "units.csv").read_text(encoding="utf-8")
        assert len(rows.splitlines()) <= check_release.inputs_copy.SAMPLE_ROWS + 1
    # Nothing new: a second run leaves the inputs as they are.
    before = (inputs / "PROVENANCE.json").read_bytes()
    check_release.run(client(tmp, rels, zips), dry_run=False, out=out, work=tmp / "work2",
                      inputs=inputs)
    assert (inputs / "PROVENANCE.json").read_bytes() == before
