"""Build site/data/units.json and PROVENANCE.json from bc-dataset release tables.

Each --source is one bc-dataset region release: the release zip, or a folder
with the same layout (PROVENANCE.json and csv/<table>.csv). The tables used
are units, unit_forms, names, _columns (the column registry slice, for
statuses) and _versions (row counts and CSV hashes). Which column feeds which
units.json field is set in src/refresh/field_map.json.

Gates (CLAUDE.md A7). Nothing is written unless every gate passes:
  - each table's SHA-256 and row count equal what _versions lists for it;
  - every row has the region and game version of its release;
  - unit_id is unique; every form belongs to a listed unit; every unit name
    belongs to a listed form; form_count equals the number of listed forms;
  - every mapped column exists;
  - against the current units.json: a region's game version never goes
    down, and at most --max-removed-pct of its units disappear (unless
    --allow-large-change);
  - the result passes the checks of src/refresh/validate_units.py.

Examples:
  python -m src.refresh.build_units --source bc-dataset-en-14.7.0.zip \\
      --source bc-dataset-jp-15.0.0.zip --commit 17e53266ed28a26d561f740e82436f2a8b1d763b \\
      --retrieved-utc 2026-10-22T21:45:53Z --dry-run
  python -m src.refresh.build_units --source release/en --tag en-15.6.0 \\
      --retrieved-utc 2026-11-01T00:00:00Z

Exit codes: 0 written (or unchanged, or dry run passed), 1 a gate failed and
nothing was written, 2 a source is missing or unreadable.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.refresh import validate_units
from src.refresh.contracts import (
    PROVENANCE_PATH,
    ROOT,
    UNITS_PATH,
    current_version,
    schema_errors,
)
from tools.stable_json import dumps, write_text_if_changed

FIELD_MAP_PATH = ROOT / "src" / "refresh" / "field_map.json"
TABLES = ("units", "unit_forms", "names", "_columns", "_versions")
STATUSES = ("verified-in-game", "cross-checked", "single-source", "unverified")
REGIONS = ("en", "jp", "kr", "tw")
DEFAULT_REPO = "https://github.com/ASM-21/bc-dataset"
# The credit fieryhenry asked for when he agreed to automated fetches and to
# published releases (bc-dataset D-57, docs/DECISIONS.md D54). It travels with
# the shipped unit list in PROVENANCE.json, and is in the site footer.
DATA_CREDIT = ("Credit: game data sourced from BCData "
               "(https://git.battlecatsmodding.org/fieryhenry/BCData) which is hosted "
               "by fieryhenry (https://codeberg.org/fieryhenry).")


class SourceError(Exception):
    """A source is missing or unreadable (exit 2)."""


class GateError(Exception):
    """A gate failed (exit 1)."""


@dataclass
class Release:
    """One region's bc-dataset release, read into memory."""

    label: str
    region: str
    game_version: str
    provenance: dict[str, Any]
    raw: dict[str, bytes]
    rows: dict[str, list[dict[str, str]]]


def _read_files(path: Path) -> dict[str, bytes]:
    wanted = ["PROVENANCE.json"] + [f"csv/{t}.csv" for t in TABLES]
    out: dict[str, bytes] = {}
    if path.is_dir():
        for name in wanted:
            file = path / name
            if file.is_file():
                out[name] = file.read_bytes()
    elif path.is_file() and zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            names = set(archive.namelist())
            for name in wanted:
                if name in names:
                    out[name] = archive.read(name)
    else:
        raise SourceError(f"{path}: not a bc-dataset release zip or folder")
    missing = [n for n in wanted if n not in out and n != "csv/_columns.csv"]
    if missing:
        raise SourceError(f"{path}: missing {', '.join(missing)}")
    return out


def _csv_rows(data: bytes, where: str) -> list[dict[str, str]]:
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SourceError(f"{where}: not UTF-8 ({exc})") from exc
    return list(csv.DictReader(io.StringIO(text, newline="")))


def load_release(path: Path) -> Release:
    raw = _read_files(path)
    try:
        prov = json.loads(raw["PROVENANCE.json"].decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise SourceError(f"{path}: PROVENANCE.json is not JSON ({exc})") from exc
    region, version = prov.get("region"), prov.get("game_version")
    if region not in REGIONS or not isinstance(version, str):
        raise SourceError(f"{path}: PROVENANCE.json has no valid region and game_version")
    rows = {t: _csv_rows(raw[f"csv/{t}.csv"], f"{path}:csv/{t}.csv")
            for t in TABLES if f"csv/{t}.csv" in raw}
    return Release(f"{region}-{version}", region, version, prov, raw, rows)


def _int(value: str, where: str) -> int:
    if not re.fullmatch(r"-?[0-9]+", value or ""):
        raise GateError(f"{where}: {value!r} is not a whole number")
    return int(value)


def _bool(value: str, where: str) -> bool | None:
    lowered = (value or "").strip().lower()
    if lowered in ("true", "1"):
        return True
    if lowered in ("false", "0"):
        return False
    if lowered == "":
        return None
    raise GateError(f"{where}: {value!r} is not true or false")


def check_hashes(rel: Release) -> list[dict[str, str]]:
    """Gate: each table's bytes and row count match _versions. Returns PROVENANCE inputs."""
    listed = {r["table"]: r for r in rel.rows["_versions"]}
    inputs = []
    for table in TABLES:
        name = f"csv/{table}.csv"
        if name not in rel.raw or table == "_versions":
            continue
        entry = listed.get(table)
        if entry is None:
            raise GateError(f"{rel.label}: _versions does not list table {table}")
        digest = hashlib.sha256(rel.raw[name]).hexdigest()
        if digest != entry["csv_sha256"]:
            raise GateError(f"{rel.label}: {name} hashes to {digest}, _versions says "
                            f"{entry['csv_sha256']}")
        if len(rel.rows[table]) != _int(entry["rows"], f"{rel.label} _versions {table}.rows"):
            raise GateError(f"{rel.label}: {name} has {len(rel.rows[table])} rows, _versions "
                            f"says {entry['rows']}")
        if entry["region"] != rel.region or entry["game_version"] != rel.game_version:
            raise GateError(f"{rel.label}: _versions row for {table} names "
                            f"{entry['region']} {entry['game_version']}")
        inputs.append({"name": f"{rel.label}/{table}.csv", "sha256": digest})
    return inputs


def _status(rel: Release, spec: dict[str, str] | None) -> tuple[str, bool]:
    """(verification label, independence_unproven) from bc-dataset's registry for a column.

    independence_unproven is true when the registry says so (bc-dataset D-41). A
    registry from before that field (schemas below 1.2.0) has no such column; then a
    cross-checked label is treated as unproven, the conservative reading (D46).
    """
    if spec is None:
        return "unverified", False
    for row in rel.rows.get("_columns", []):
        if row["table"] == spec["table"] and row["name"] == spec["column"]:
            label = row.get("verification", "")
            if label not in STATUSES:
                raise GateError(f"{rel.label}: registry gives {spec['table']}.{spec['column']} "
                                f"the unknown status {label!r}")
            flag = row.get("independence_unproven")
            if flag is None:
                return label, label == "cross-checked"
            if flag not in ("true", "false"):
                raise GateError(f"{rel.label}: registry gives {spec['table']}.{spec['column']} "
                                f"independence_unproven {flag!r}, expected true or false")
            if flag == "true" and label != "cross-checked":
                raise GateError(f"{rel.label}: {spec['table']}.{spec['column']} is marked "
                                f"independence_unproven but its status is {label}")
            return label, flag == "true"
    raise GateError(f"{rel.label}: the registry slice has no entry for "
                    f"{spec['table']}.{spec['column']}")


def _column(rel: Release, spec: dict[str, str]) -> list[dict[str, str]]:
    rows = rel.rows.get(spec["table"])
    if rows is None:
        raise GateError(f"{rel.label}: field_map names table {spec['table']}, which the "
                        "release does not have")
    for key in [spec["column"], spec.get("key_column")]:
        if key and rows and key not in rows[0]:
            raise GateError(f"{rel.label}: table {spec['table']} has no column {key}")
    return rows


def build_region(rel: Release, field_map: dict[str, Any]) -> dict[str, Any]:
    fields = field_map["fields"]
    for table in ("units", "unit_forms", "names"):
        for i, row in enumerate(rel.rows[table]):
            if row.get("region") != rel.region or row.get("game_version") != rel.game_version:
                raise GateError(f"{rel.label}: {table} row {i + 1} names {row.get('region')} "
                                f"{row.get('game_version')}")
    units: dict[int, dict[str, Any]] = {}
    form_count: dict[int, int] = {}
    for spec_name in ("rarity_code", "max_level", "max_plus_level", "in_cat_guide"):
        if fields[spec_name] is not None:
            _column(rel, fields[spec_name])
    for row in rel.rows["units"]:
        where = f"{rel.label} units unit_id {row.get('unit_id')}"
        uid = _int(row["unit_id"], where)
        if uid in units:
            raise GateError(f"{where}: unit_id listed twice")

        def value(name: str, parse, row=row, where=where):
            spec = fields[name]
            return None if spec is None else parse(row[spec["column"]], f"{where} {name}")

        units[uid] = {"unit_id": uid, "rarity_code": value("rarity_code", _int),
                      "max_level": value("max_level", _int),
                      "max_plus_level": value("max_plus_level", _int),
                      "in_cat_guide": value("in_cat_guide", _bool), "forms": []}
        form_count[uid] = _int(row["form_count"], f"{where} form_count")
    listed: set[tuple[int, int]] = set()
    for row in rel.rows["unit_forms"]:
        where = f"{rel.label} unit_forms"
        uid, form = _int(row["unit_id"], where), _int(row["form"], where)
        if uid not in units:
            raise GateError(f"{where}: unit_id {uid} form {form} has no units row")
        if (uid, form) in listed:
            raise GateError(f"{where}: unit_id {uid} form {form} listed twice")
        listed.add((uid, form))
        units[uid]["forms"].append({"form": form, "name": None})
    names: dict[tuple[int, int], str] = {}
    if fields["form_name"] is not None:
        spec = fields["form_name"]
        for row in _column(rel, spec):
            if row.get("entity_type") != "unit_form":
                continue
            where = f"{rel.label} names"
            key = (_int(row["unit_id"], where), _int(row["form"], where))
            if key not in listed:
                raise GateError(f"{rel.label}: name for unit_id {key[0]} form {key[1]}, which "
                                "unit_forms does not list")
            names[key] = row[spec["column"]]
    for uid, unit in units.items():
        unit["forms"].sort(key=lambda f: f["form"])
        for form in unit["forms"]:
            form["name"] = names.get((uid, form["form"]))
        if len(unit["forms"]) != form_count[uid]:
            raise GateError(f"{rel.label}: unit_id {uid} has form_count {form_count[uid]} but "
                            f"{len(unit['forms'])} listed forms")
    labels: list[dict[str, Any]] = []
    if fields["rarity_label"] is not None:
        spec = fields["rarity_label"]
        for row in _column(rel, spec):
            labels.append({"rarity_code": _int(row[spec["key_column"]], f"{rel.label} labels"),
                           "label": row[spec["column"]]})
        labels.sort(key=lambda r: r["rarity_code"])
    pairs = {name: _status(rel, fields[name]) for name in fields}
    pairs["forms"] = _status(rel, {"table": "units", "column": "form_count"})
    if fields["in_cat_guide"] is not None and all(u["in_cat_guide"] is None
                                                  for u in units.values()):
        pairs["in_cat_guide"] = ("unverified", False)
    status = {name: label for name, (label, _) in pairs.items()}
    unproven = {name: flag for name, (_, flag) in pairs.items()}
    return {"region": rel.region, "game_version": rel.game_version, "dataset_tag": None,
            "field_status": status, "independence_unproven": unproven,
            "rarity_labels": labels,
            "units": [units[uid] for uid in sorted(units)]}


def _version_tuple(text: str) -> tuple[int, ...]:
    return tuple(int(p) for p in text.split("."))


def change_gate(old: dict[str, Any] | None, new: dict[str, Any], max_removed_pct: float,
                allow_large: bool) -> list[str]:
    """Gate against the current output. Returns notes for the pull request."""
    notes: list[str] = []
    if not old:
        return notes
    before = {b["region"]: b for b in old.get("regions", [])}
    for block in new["regions"]:
        prev = before.get(block["region"])
        if prev is None:
            notes.append(f"{block['region']}: new region, {len(block['units'])} units")
            continue
        if _version_tuple(block["game_version"]) < _version_tuple(prev["game_version"]):
            raise GateError(f"{block['region']}: game version would go down from "
                            f"{prev['game_version']} to {block['game_version']}")
        old_ids = {u["unit_id"] for u in prev["units"]}
        new_ids = {u["unit_id"] for u in block["units"]}
        removed, added = old_ids - new_ids, new_ids - old_ids
        pct = 100.0 * len(removed) / max(1, len(old_ids))
        if pct > max_removed_pct and not allow_large:
            raise GateError(f"{block['region']}: {len(removed)} of {len(old_ids)} units "
                            f"({pct:.1f}%) would disappear; limit {max_removed_pct}%. Check the "
                            "release, then rerun with --allow-large-change if it is right.")
        notes.append(f"{block['region']}: {prev['game_version']} -> {block['game_version']}, "
                     f"{len(added)} unit(s) added, {len(removed)} removed (saved profiles keep "
                     "removed units as archived)")
    gone = set(before) - {b["region"] for b in new["regions"]}
    if gone and not allow_large:
        raise GateError(f"region(s) {sorted(gone)} would disappear from units.json")
    return notes


def build(sources: list[Path], *, repo: str, tags: dict[str, str], commit: str | None,
          retrieved_utc: str, field_map: dict[str, Any]) -> tuple[dict, dict]:
    releases = sorted((load_release(p) for p in sources), key=lambda r: r.region)
    regions = [r.region for r in releases]
    if len(set(regions)) != len(regions):
        raise GateError(f"two sources for the same region: {regions}")
    blocks, inputs = [], []
    for rel in releases:
        inputs += check_hashes(rel)
        block = build_region(rel, field_map)
        block["dataset_tag"] = tags.get(rel.region)
        blocks.append(block)
    tag_list = [b["dataset_tag"] for b in blocks]
    joined = ",".join(tag_list) if tag_list and all(tag_list) else None
    if any(tag_list) and joined is None:
        raise GateError("either every region comes from a tagged release, or none does")
    units = {"schema_version": current_version("units"), "dataset_repo": repo,
             "dataset_tag": joined, "dataset_commit": commit, "regions": blocks}
    if joined is None and commit is None:
        raise GateError("an untagged snapshot needs --commit so it can be traced (D34)")
    text = dumps(units)
    note = ("Built from tagged bc-dataset releases." if joined else
            "Built from an unpublished bc-dataset snapshot, identified by its commit. "
            "Replace it with a tagged release before launch.") + " " + DATA_CREDIT
    prov = {"schema_version": current_version("provenance"), "source_repo": repo,
            "tag": joined, "source_commit": commit, "retrieved_utc": retrieved_utc,
            "inputs": sorted(inputs, key=lambda i: i["name"]),
            "output_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(), "note": note}
    errors, _ = validate_units.check_units(units)
    errors += validate_units.check_provenance(prov, units, text.encode("utf-8"))
    if errors:
        raise GateError("; ".join(errors))
    return units, prov


def load_field_map(path: Path = FIELD_MAP_PATH) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    problems = schema_errors("field_map", data)
    if problems:
        raise SourceError(f"{path}: " + "; ".join(problems))
    return data


def _parse_tags(values: list[str]) -> dict[str, str]:
    tags = {}
    for value in values:
        match = re.fullmatch(r"(en|jp|kr|tw)-[0-9]+(\.[0-9]+)*", value)
        if not match:
            raise SourceError(f"--tag {value!r}: expected a bc-dataset tag such as en-15.6.0")
        tags[match.group(1)] = value
    return tags


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m src.refresh.build_units",
        description="Build the app's unit list from bc-dataset release tables, behind gates.",
        epilog="Examples:\n"
               "  python -m src.refresh.build_units --source bc-dataset-en-14.7.0.zip "
               "--commit <40-hex bc-dataset commit> --retrieved-utc 2026-10-22T21:45:53Z "
               "--dry-run\n"
               "  python -m src.refresh.build_units --source release/en --tag en-15.6.0 "
               "--retrieved-utc 2026-11-01T00:00:00Z\n\n"
               "Exit codes: 0 written, unchanged or dry run passed; 1 a gate failed, nothing "
               "written; 2 a source is missing or unreadable.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--source", type=Path, action="append", required=True,
                        help="a bc-dataset release zip or folder; repeat once per region")
    parser.add_argument("--tag", action="append", default=[],
                        help="release tag of a source, such as en-15.6.0; repeat per region")
    parser.add_argument("--commit", default=None, help="bc-dataset commit (40 hex characters)")
    parser.add_argument("--repo", default=DEFAULT_REPO, help="bc-dataset repository URL")
    parser.add_argument("--retrieved-utc", required=True,
                        help="when the release files were downloaded, ISO 8601 UTC with Z")
    parser.add_argument("--out", type=Path, default=UNITS_PATH.parent,
                        help="output folder (default: site/data)")
    parser.add_argument("--max-removed-pct", type=float, default=2.0,
                        help="largest share of a region's units allowed to disappear")
    parser.add_argument("--allow-large-change", action="store_true",
                        help="accept a change larger than the gates allow (check it first)")
    parser.add_argument("--dry-run", action="store_true", help="run every gate, write nothing")
    args = parser.parse_args(argv)
    try:
        tags = _parse_tags(args.tag)
        field_map = load_field_map()
        units, prov = build(args.source, repo=args.repo, tags=tags, commit=args.commit,
                            retrieved_utc=args.retrieved_utc, field_map=field_map)
        units_path = args.out / UNITS_PATH.name
        old = json.loads(units_path.read_text(encoding="utf-8")) if units_path.is_file() else None
        notes = change_gate(old, units, args.max_removed_pct, args.allow_large_change)
    except SourceError as exc:
        print(f"error: {exc}", file=sys.stderr)
        print("What to do: pass bc-dataset release zips or folders with PROVENANCE.json and "
              "csv/ tables.", file=sys.stderr)
        return 2
    except GateError as exc:
        print(f"FAIL gate: {exc}", file=sys.stderr)
        print("Nothing was written; the last good unit list is unchanged. What to do: check "
              "the release, or report it to bc-dataset.", file=sys.stderr)
        return 1
    for note in notes:
        print(f"change: {note}")
    summary = ", ".join(f"{b['region']} {b['game_version']}: {len(b['units'])} units"
                        for b in units["regions"])
    if args.dry_run:
        print(f"build_units: dry run passed ({summary})")
        return 0
    changed = write_text_if_changed(units_path, dumps(units))
    changed |= write_text_if_changed(args.out / PROVENANCE_PATH.name, dumps(prov))
    print(f"build_units: {'wrote' if changed else 'unchanged'} ({summary})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
