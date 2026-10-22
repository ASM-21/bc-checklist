"""Claim producers for bc-checklist (docs/MAINTAINING.md, "Claims and caveats").

Every value is read from a committed output or schema, never typed by hand.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMAS = ROOT / "schemas"
UNITS = ROOT / "site" / "data" / "units.json"
GOLDEN = ROOT / "tests" / "golden"


def _schema(name: str) -> dict:
    return json.loads((SCHEMAS / f"{name}.schema.json").read_text(encoding="utf-8"))


def _units() -> dict:
    return json.loads(UNITS.read_text(encoding="utf-8"))


def _version(name: str):
    return lambda: _schema(name)["properties"]["schema_version"]["default"]


def _profile_limit(defn: str, field: str):
    return lambda: str(_schema("profile")["$defs"][defn]["properties"][field]["maxLength"])


def region_count() -> str:
    return str(len(_units()["regions"]))


def unit_count() -> str:
    return str(sum(len(r["units"]) for r in _units()["regions"]))


def data_version() -> str:
    tag = _units()["dataset_tag"]
    return f"bc-dataset {tag}" if tag else "none yet"


def golden_case_count() -> str:
    return str(len(list(GOLDEN.glob("*.json"))))


CLAIMS = {
    "profile-schema-version": _version("profile"),
    "owned-schema-version": _version("owned"),
    "units-schema-version": _version("units"),
    "golden-schema-version": _version("golden_case"),
    "profile-name-max-length": _profile_limit("profile", "name"),
    "note-max-length": _profile_limit("unit_state", "note"),
    "units-region-count": region_count,
    "units-unit-count": unit_count,
    "units-data-version": data_version,
    "golden-case-count": golden_case_count,
}
