"""Tests for src/refresh/build_units.py on the real cut-down fixtures."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import shutil
from pathlib import Path

import pytest

from src.refresh import build_units
from src.refresh.contracts import ROOT, schema_errors

FIX = ROOT / "fixtures" / "bc-dataset"
EN, JP = FIX / "en-15.6.1", FIX / "jp-15.7.2"
COMMIT = "17e53266ed28a26d561f740e82436f2a8b1d763b"
WHEN = "2026-10-22T21:45:53Z"


def run(sources, **kw):
    kw.setdefault("tags", {})
    kw.setdefault("commit", COMMIT)
    return build_units.build(sources, repo=build_units.DEFAULT_REPO, retrieved_utc=WHEN,
                             field_map=kw.pop("field_map", build_units.load_field_map()), **kw)


def copy(tmp_path: Path, src: Path) -> Path:
    dest = tmp_path / src.name
    shutil.copytree(src, dest)
    return dest


def edit_table(folder: Path, table: str, fn, add_column: str | None = None) -> None:
    """Change a fixture table and keep _versions consistent, as a real release would be."""
    path = folder / "csv" / f"{table}.csv"
    reader = csv.DictReader(io.StringIO(path.read_text(encoding="utf-8"), newline=""))
    header = list(reader.fieldnames or [])
    if add_column:
        header.append(add_column)
    rows = [r for r in (fn(dict(r)) for r in reader) if r is not None]
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=header, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    data = buf.getvalue().encode("utf-8")
    path.write_bytes(data)
    vpath = folder / "csv" / "_versions.csv"
    vreader = csv.DictReader(io.StringIO(vpath.read_text(encoding="utf-8"), newline=""))
    vheader, versions = list(vreader.fieldnames or []), list(vreader)
    for v in versions:
        if v["table"] == table:
            v["rows"], v["csv_sha256"] = str(len(rows)), hashlib.sha256(data).hexdigest()
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=vheader, lineterminator="\n")
    writer.writeheader()
    writer.writerows(versions)
    vpath.write_bytes(buf.getvalue().encode("utf-8"))


def test_builds_valid_output_from_real_fixtures():
    units, prov = run([JP, EN])
    assert schema_errors("units", units) == [] and schema_errors("provenance", prov) == []
    assert [b["region"] for b in units["regions"]] == ["en", "jp"]
    assert units["dataset_tag"] is None and units["dataset_commit"] == COMMIT
    en = units["regions"][0]
    assert len(en["units"]) == 30
    cat = en["units"][0]
    # Values straight from the fixture rows (bc-dataset units, unit_forms, names).
    assert cat["unit_id"] == 0 and cat["rarity_code"] == 0
    assert [f["name"] for f in cat["forms"]] == ["Cat", "Macho Cat", "Mohawk Cat"]
    assert prov["note"].endswith(build_units.DATA_CREDIT)
    tagged = run([EN], tags={"en": "en-15.6.1"}, commit=None)[1]
    assert tagged["note"].endswith(build_units.DATA_CREDIT)


def test_counts_match_the_fixture_tables():
    units, _ = run([EN])
    with (EN / "csv" / "unit_forms.csv").open(encoding="utf-8") as f:
        n_forms = sum(1 for _ in csv.DictReader(f))
    assert sum(len(u["forms"]) for u in units["regions"][0]["units"]) == n_forms


def test_statuses_come_from_the_registry_and_unmapped_fields_are_unverified():
    units, _ = run([EN])
    status = units["regions"][0]["field_status"]
    assert status["in_cat_guide"] == "unverified" and status["rarity_label"] == "unverified"
    # bc-dataset D-53: battlecatsinfo is not independent of BCU, so one source.
    assert status["rarity_code"] == "single-source" and status["forms"] == "single-source"
    assert status["max_level"] == status["max_plus_level"] == "single-source"
    assert not any(units["regions"][0]["independence_unproven"].values())
    assert all(u["in_cat_guide"] is None for u in units["regions"][0]["units"])
    assert units["regions"][0]["rarity_labels"] == []


def test_cross_checked_star_is_carried_when_the_registry_says_so(tmp_path):
    # Support kept for a later second source (D49): a registry row marked
    # cross-checked with independence_unproven true reaches units.json as is.
    en = copy(tmp_path, EN)

    def star(row):
        if (row["table"], row["name"]) == ("units", "rarity_code"):
            row.update(verification="cross-checked", independence_unproven="true",
                       verification_shown="cross-checked*")
        return row

    edit_table(en, "_columns", star)
    block = run([en])[0]["regions"][0]
    assert block["field_status"]["rarity_code"] == "cross-checked"
    assert block["independence_unproven"]["rarity_code"] is True


def test_cat_guide_flag_switches_on_through_the_field_map(tmp_path):
    # When bc-dataset publishes a flag column, only field_map.json changes.
    en = copy(tmp_path, EN)

    def add_flag(row):
        row["in_cat_guide"] = "true" if int(row["unit_id"]) % 2 == 0 else "false"
        return row

    edit_table(en, "units", add_flag, add_column="in_cat_guide")

    def add_registry(row):
        return row

    path = en / "csv" / "_columns.csv"
    text = path.read_text(encoding="utf-8").splitlines()
    header = text[0].split(",")
    extra = dict.fromkeys(header, "")
    extra.update({"table": "units", "name": "in_cat_guide", "verification": "single-source",
                  "status": "single-source", "dtype": "boolean",
                  "independence_unproven": "false", "verification_shown": "single-source"})
    edit_table(en, "_columns", lambda r: r)
    with path.open("a", encoding="utf-8", newline="") as f:
        csv.DictWriter(f, fieldnames=header, lineterminator="\n").writerow(extra)
    edit_table(en, "_columns", add_registry)  # refresh _versions after the append
    fmap = build_units.load_field_map()
    fmap["fields"]["in_cat_guide"] = {"table": "units", "column": "in_cat_guide"}
    units, _ = run([en], field_map=fmap)
    block = units["regions"][0]
    assert block["field_status"]["in_cat_guide"] == "single-source"
    assert [u["in_cat_guide"] for u in block["units"][:2]] == [True, False]


def test_hash_mismatch_fails(tmp_path):
    en = copy(tmp_path, EN)
    path = en / "csv" / "units.csv"
    path.write_bytes(path.read_bytes().replace(b",20,90,", b",21,90,", 1))
    with pytest.raises(build_units.GateError, match="hashes to"):
        run([en])


def test_form_without_unit_fails(tmp_path):
    en = copy(tmp_path, EN)
    edit_table(en, "units", lambda r: None if r["unit_id"] == "5" else r)
    with pytest.raises(build_units.GateError, match="has no units row"):
        run([en])


def test_form_count_mismatch_fails(tmp_path):
    en = copy(tmp_path, EN)
    edit_table(en, "unit_forms", lambda r: None if (r["unit_id"], r["form"]) == ("3", "2")
               else r)
    with pytest.raises(build_units.GateError, match="name for unit_id 3 form 2|form_count"):
        run([en])


def test_untagged_snapshot_needs_commit():
    with pytest.raises(build_units.GateError, match="needs --commit"):
        run([EN], commit=None)


def test_mixed_tags_fail():
    with pytest.raises(build_units.GateError, match="every region"):
        run([EN, JP], tags={"en": "en-15.6.1"})


def test_tags_are_joined_in_region_order():
    units, prov = run([JP, EN], tags={"en": "en-15.6.1", "jp": "jp-15.7.2"}, commit=None)
    assert units["dataset_tag"] == prov["tag"] == "en-15.6.1,jp-15.7.2"


def test_change_gate():
    old, _ = run([EN])
    new = json.loads(json.dumps(old))
    new["regions"][0]["units"] = new["regions"][0]["units"][:20]
    with pytest.raises(build_units.GateError, match="would disappear"):
        build_units.change_gate(old, new, 2.0, False)
    notes = build_units.change_gate(old, new, 2.0, True)
    assert "10 removed" in notes[0]
    down = json.loads(json.dumps(old))
    down["regions"][0]["game_version"] = "14.6.0"
    with pytest.raises(build_units.GateError, match="go down"):
        build_units.change_gate(old, down, 2.0, True)


def test_cli_dry_run_and_errors(tmp_path, capsys):
    args = ["--source", str(EN), "--commit", COMMIT, "--retrieved-utc", WHEN,
            "--out", str(tmp_path)]
    assert build_units.main(args + ["--dry-run"]) == 0
    assert not (tmp_path / "units.json").exists()
    assert build_units.main(args) == 0
    assert (tmp_path / "units.json").exists()
    assert build_units.main(args) == 0
    assert "unchanged" in capsys.readouterr().out
    assert build_units.main(["--source", str(tmp_path / "nope"), "--commit", COMMIT,
                             "--retrieved-utc", WHEN]) == 2
    err = capsys.readouterr().err
    assert "What to do" in err and "Traceback" not in err


def test_failed_gate_writes_nothing(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    (out / "units.json").write_text("{}", encoding="utf-8")
    bad = copy(tmp_path, EN)
    edit_table(bad, "units", lambda r: None if r["unit_id"] == "5" else r)
    code = build_units.main(["--source", str(bad), "--commit", COMMIT, "--retrieved-utc", WHEN,
                             "--out", str(out)])
    assert code == 1
    assert (out / "units.json").read_text(encoding="utf-8") == "{}"
    assert not (out / "PROVENANCE.json").exists()


def _edit_registry(folder, fn):
    edit_table(folder, "_columns", fn)


def test_registry_without_the_flag_reads_cross_checked_as_unproven(tmp_path):
    # A registry from before bc-dataset schema 1.2.0 has no independence_unproven (D46).
    en = copy(tmp_path, EN)

    def drop(row):
        row.pop("independence_unproven", None)
        row.pop("verification_shown", None)
        return row

    path = en / "csv" / "_columns.csv"
    header = path.read_text(encoding="utf-8").splitlines()[0].split(",")
    keep = [h for h in header if h not in ("independence_unproven", "verification_shown")]
    rows = list(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8"), newline="")))
    for row in rows:
        if (row["table"], row["name"]) == ("units", "rarity_code"):
            row["verification"] = "cross-checked"
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=keep, lineterminator="\n", extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    path.write_text(buf.getvalue(), encoding="utf-8")
    _edit_registry(en, drop)  # refresh _versions
    units, _ = run([en])
    block = units["regions"][0]
    assert block["field_status"]["rarity_code"] == "cross-checked"
    assert block["independence_unproven"]["rarity_code"] is True
    assert block["independence_unproven"]["forms"] is False


def test_flag_on_a_status_other_than_cross_checked_fails(tmp_path):
    en = copy(tmp_path, EN)

    def bad(row):
        if (row["table"], row["name"]) == ("units", "form_count"):
            row["independence_unproven"] = "true"
        return row

    _edit_registry(en, bad)
    with pytest.raises(build_units.GateError, match="independence_unproven but its status"):
        run([en])
