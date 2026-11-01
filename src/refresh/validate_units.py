"""Check site/data/units.json and its PROVENANCE.json before anything ships.

This is the sanity gate (CLAUDE.md A7) the refresh workflow runs on a new unit
list, and `make verify` runs on the committed one. Checks:

  1. units.json matches schemas/units.schema.json and is in canonical JSON form.
  2. Regions are unique and sorted; unit_id values are unique and sorted in each
     region; form indexes are unique and sorted in each unit; rarity codes in
     rarity_labels are unique and sorted.
  3. PROVENANCE.json matches schemas/provenance.schema.json, its output_sha256
     equals the SHA-256 of units.json, and its repo and tag equal those in
     units.json.

A rarity code used by a unit but missing from a non-empty rarity_labels list is
a warning, not a failure: the app then shows the code with no label. An empty
list is the normal state while bc-dataset publishes no rarity names, and gives
no warning.

Examples:
  python -m src.refresh.validate_units
  python -m src.refresh.validate_units site/data/units.json --provenance site/data/PROVENANCE.json

Exit codes: 0 ok, 1 a check failed (nothing should be published), 2 a file is
missing or is not JSON.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

from src.refresh.contracts import PROVENANCE_PATH, ROOT, UNITS_PATH, schema_errors
from tools.stable_json import dumps


class InputError(Exception):
    """A file is missing or unreadable."""


def _read_json(path: Path) -> tuple[Any, bytes]:
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise InputError(f"{path}: cannot be read ({exc.strerror})") from exc
    try:
        return json.loads(raw.decode("utf-8")), raw
    except (UnicodeDecodeError, ValueError) as exc:
        raise InputError(f"{path}: is not valid UTF-8 JSON ({exc})") from exc


def _strictly_sorted(values: list) -> bool:
    return all(a < b for a, b in zip(values, values[1:], strict=False))


def check_units(doc: Any) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for a parsed units.json document."""
    errors = [f"units.json {e}" for e in schema_errors("units", doc)]
    warnings: list[str] = []
    if errors:
        return errors, warnings
    regions = [r["region"] for r in doc["regions"]]
    if not _strictly_sorted(regions):
        errors.append(f"units.json: regions must be unique and sorted, found {regions}")
    for block in doc["regions"]:
        where = f"units.json region {block['region']}"
        for field, flag in block["independence_unproven"].items():
            if flag and block["field_status"][field] != "cross-checked":
                errors.append(f"{where}: independence_unproven is true for {field}, whose "
                              f"status is {block['field_status'][field]}")
        ids = [u["unit_id"] for u in block["units"]]
        if not _strictly_sorted(ids):
            errors.append(f"{where}: unit_id values must be unique and sorted")
        codes = [r["rarity_code"] for r in block["rarity_labels"]]
        if not _strictly_sorted(codes):
            errors.append(f"{where}: rarity_labels must have unique rarity codes, sorted")
        for unit in block["units"]:
            forms = [f["form"] for f in unit["forms"]]
            if not _strictly_sorted(forms):
                errors.append(f"{where} unit_id {unit['unit_id']}: form indexes must be "
                              "unique and sorted")
        missing = sorted({u["rarity_code"] for u in block["units"]
                          if u["rarity_code"] is not None}
                         - set(codes))
        if missing and codes:
            warnings.append(f"{where}: rarity codes with no label: {missing}")
    return errors, warnings


def check_provenance(prov: Any, units_doc: Any, units_bytes: bytes) -> list[str]:
    errors = [f"PROVENANCE.json {e}" for e in schema_errors("provenance", prov)]
    if errors:
        return errors
    digest = hashlib.sha256(units_bytes).hexdigest()
    if prov["output_sha256"] != digest:
        errors.append(f"PROVENANCE.json: output_sha256 is {prov['output_sha256']} but "
                      f"units.json hashes to {digest}")
    if isinstance(units_doc, dict):
        if prov["tag"] != units_doc.get("dataset_tag"):
            errors.append("PROVENANCE.json: tag differs from units.json dataset_tag")
        if prov["source_repo"] != units_doc.get("dataset_repo"):
            errors.append("PROVENANCE.json: source_repo differs from units.json dataset_repo")
        if prov["source_commit"] != units_doc.get("dataset_commit"):
            errors.append("PROVENANCE.json: source_commit differs from units.json "
                          "dataset_commit")
    names = [i["name"] for i in prov["inputs"]]
    if not _strictly_sorted(names):
        errors.append("PROVENANCE.json: inputs must have unique names, sorted")
    return errors


def run(units_path: Path, provenance_path: Path | None) -> tuple[list[str], list[str], str]:
    doc, raw = _read_json(units_path)
    errors, warnings = check_units(doc)
    if raw.decode("utf-8") != dumps(doc):
        errors.append("units.json: not in canonical JSON form; write it with "
                      "tools/stable_json.py")
    if provenance_path is not None:
        prov, _ = _read_json(provenance_path)
        errors += check_provenance(prov, doc, raw)
    if errors or not isinstance(doc, dict):
        return errors, warnings, ""
    n_units = sum(len(r["units"]) for r in doc["regions"])
    summary = f"{len(doc['regions'])} region(s), {n_units} unit(s)"
    return errors, warnings, summary


def _display(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m src.refresh.validate_units",
        description="Check the app's unit list and its PROVENANCE.json (schema, order, "
                    "hashes). Run it before publishing a new unit list.",
        epilog="Examples:\n"
               "  python -m src.refresh.validate_units\n"
               "  python -m src.refresh.validate_units site/data/units.json "
               "--provenance site/data/PROVENANCE.json\n\n"
               "Exit codes: 0 ok, 1 a check failed, 2 a file is missing or not JSON.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("units", nargs="?", type=Path, default=UNITS_PATH,
                        help="units.json to check (default: site/data/units.json)")
    parser.add_argument("--provenance", type=Path, default=None,
                        help="PROVENANCE.json to check (default: the one next to units.json)")
    parser.add_argument("--no-provenance", action="store_true",
                        help="skip the PROVENANCE.json checks")
    args = parser.parse_args(argv)
    prov = None
    if not args.no_provenance:
        prov = args.provenance or (args.units.parent / PROVENANCE_PATH.name)
    try:
        errors, warnings, summary = run(args.units, prov)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        print("What to do: check the path, or rebuild the file with the refresh script.",
              file=sys.stderr)
        return 2
    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
    if errors:
        for error in errors:
            print(f"FAIL {error}", file=sys.stderr)
        print(f"validate_units: {len(errors)} problem(s) in {_display(args.units)}. "
              "What to do: do not publish this list; fix the refresh script or the input.",
              file=sys.stderr)
        return 1
    print(f"validate_units: ok ({summary})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
