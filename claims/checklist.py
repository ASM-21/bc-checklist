"""Claim producers for bc-checklist (docs/MAINTAINING.md, "Claims and caveats").

Every value is read from a committed output or schema, never typed by hand.
"""

import json
from pathlib import Path

import yaml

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
    units = _units()
    if units["dataset_tag"]:
        return f"bc-dataset {units['dataset_tag']}"
    if units["dataset_commit"]:
        return f"unpublished bc-dataset snapshot {units['dataset_commit'][:7]}"
    return "none yet"


def region_versions() -> str:
    return ", ".join(f"{b['region']} {b['game_version']}" for b in _units()["regions"])


def _region(code: str) -> dict:
    return next(b for b in _units()["regions"] if b["region"] == code)


def _unit_count(code: str):
    return lambda: str(len(_region(code)["units"]))


def _form_count(code: str):
    return lambda: str(sum(len(u["forms"]) for u in _region(code)["units"]))


def _version_of(code: str):
    return lambda: _region(code)["game_version"]


def _nameless(code: str):
    return lambda: str(sum(1 for u in _region(code)["units"]
                           if not any(f["name"] for f in u["forms"])))


def golden_case_count() -> str:
    return str(len(list(GOLDEN.glob("*.json"))))


REGISTRY = ROOT / "docs" / "inputs" / "bc-dataset" / "columns.yml"
# ACCURACY.md game-fact rows: units.json field_status keys, or (table, column)
# in bc-dataset's registry for facts the unit list does not carry a status for.
STATUS_ROWS = {
    "unit_id": ("units", "unit_id"),
    "form": ("unit_forms", "form"),
    "rarity_code": "rarity_code",
    "form_name": "form_name",
    "max_level": "max_level",
    "max_plus_level": "max_plus_level",
    "forms": "forms",
    "game_version": ("units", "game_version"),
    "rarity_label": "rarity_label",
    "in_cat_guide": "in_cat_guide",
}
SHOWN = ["verified-in-game", "cross-checked", "cross-checked*", "single-source", "unverified"]


def _shown(status: str, unproven: bool) -> str:
    return "cross-checked*" if status == "cross-checked" and unproven else status


def status_of(row: str) -> str:
    """The status as shown to people (cross-checked* when independence is not shown)."""
    key = STATUS_ROWS[row]
    if isinstance(key, tuple):
        registry = yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))
        col = next(c for c in registry["columns"] if (c["table"], c["name"]) == key)
        return _shown(col["verification"], bool(col.get("independence_unproven", True)))
    labels = set()
    for block in _units()["regions"]:
        flags = block.get("independence_unproven", {})
        labels.add(_shown(block["field_status"][key], flags.get(key, True)))
    if len(labels) != 1:
        raise ValueError(f"{key}: regions disagree on its status: {sorted(labels)}")
    return labels.pop()


def _status_claim(row: str):
    return lambda: status_of(row)


def _status_count(label: str):
    return lambda: str(sum(1 for row in STATUS_ROWS if status_of(row) == label))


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
    "units-region-versions": region_versions,
    "en-version": _version_of("en"),
    "jp-version": _version_of("jp"),
    "kr-version": _version_of("kr"),
    "tw-version": _version_of("tw"),
    "units-en-count": _unit_count("en"),
    "forms-en-count": _form_count("en"),
    "nameless-en-count": _nameless("en"),
    "units-jp-count": _unit_count("jp"),
    "forms-jp-count": _form_count("jp"),
    "nameless-jp-count": _nameless("jp"),
    "units-kr-count": _unit_count("kr"),
    "forms-kr-count": _form_count("kr"),
    "nameless-kr-count": _nameless("kr"),
    "units-tw-count": _unit_count("tw"),
    "forms-tw-count": _form_count("tw"),
    "nameless-tw-count": _nameless("tw"),
    "golden-case-count": golden_case_count,
    "status-unit_id": _status_claim("unit_id"),
    "status-form": _status_claim("form"),
    "status-rarity_code": _status_claim("rarity_code"),
    "status-form_name": _status_claim("form_name"),
    "status-max_level": _status_claim("max_level"),
    "status-max_plus_level": _status_claim("max_plus_level"),
    "status-forms": _status_claim("forms"),
    "status-game_version": _status_claim("game_version"),
    "status-rarity_label": _status_claim("rarity_label"),
    "status-in_cat_guide": _status_claim("in_cat_guide"),
    "accuracy-count-verified-in-game": _status_count("verified-in-game"),
    "accuracy-count-cross-checked": _status_count("cross-checked"),
    "accuracy-count-cross-checked-star": _status_count("cross-checked*"),
    "accuracy-count-single-source": _status_count("single-source"),
    "accuracy-count-unverified": _status_count("unverified"),
}
