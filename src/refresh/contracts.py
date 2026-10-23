"""Load this repo's JSON Schemas and validate documents against them.

The schemas in schemas/ are the contracts (docs/DATA_MODEL.md). Each schema's
`schema_version` property carries the current version as its `default`.
"""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent.parent
SCHEMA_DIR = ROOT / "schemas"
SITE_DATA = ROOT / "site" / "data"
UNITS_PATH = SITE_DATA / "units.json"
PROVENANCE_PATH = SITE_DATA / "PROVENANCE.json"

SCHEMAS = {
    "units": "units.schema.json",
    "provenance": "provenance.schema.json",
    "profile": "profile.schema.json",
    "owned": "owned.schema.json",
    "golden_case": "golden_case.schema.json",
    "field_map": "field_map.schema.json",
}


@cache
def load_schema(name: str) -> dict[str, Any]:
    return json.loads((SCHEMA_DIR / SCHEMAS[name]).read_text(encoding="utf-8"))


def current_version(name: str) -> str:
    """The current schema version, stored as the default of `schema_version`."""
    return load_schema(name)["properties"]["schema_version"]["default"]


def _where(parts) -> str:
    out = "$"
    for part in parts:
        out += f"[{part}]" if isinstance(part, int) else f".{part}"
    return out


def schema_errors(name: str, doc: Any) -> list[str]:
    """Return readable schema errors ("at $.path: message"), empty when valid."""
    validator = Draft202012Validator(load_schema(name), format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(doc), key=lambda e: list(e.absolute_path))
    return [f"at {_where(e.absolute_path)}: {e.message}" for e in errors]
