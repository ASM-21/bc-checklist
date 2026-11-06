"""Contract tests: schemas, fixtures, the committed unit list and its provenance.

Fixtures under fixtures/ are SYNTHETIC (see fixtures/README.md) and test
plumbing only. Folder names say what each file should do:
  valid/      passes the schema (and, for units, the extra order checks)
  invalid/    fails the schema
  invariant/  passes the schema but breaks a rule the schema cannot express
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from src.refresh import validate_units
from src.refresh.contracts import (
    PROVENANCE_PATH,
    ROOT,
    SCHEMAS,
    UNITS_PATH,
    current_version,
    load_schema,
    schema_errors,
)
from tools.stable_json import dumps

FIX = ROOT / "fixtures"


def files(*parts: str) -> list[Path]:
    found = sorted((FIX.joinpath(*parts)).glob("*.json"))
    assert found, f"no fixtures in fixtures/{'/'.join(parts)}"
    return found


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def ids(paths: list[Path]) -> list[str]:
    return [p.stem for p in paths]


# --- schema-level contracts -------------------------------------------------


@pytest.mark.parametrize("name", sorted(SCHEMAS))
def test_schema_declares_current_version(name):
    version = current_version(name)
    assert version == ("1.1.0" if name == "units" else "1.0.0")
    assert schema_errors(name, {}) != []  # an empty object is never valid


def _find(schema, key):
    """Every subschema stored under property name `key`, at any depth."""
    out = []
    if isinstance(schema, dict):
        for k, v in schema.items():
            if k == "properties" and isinstance(v, dict) and key in v:
                out.append(v[key])
            out.extend(_find(v, key))
    elif isinstance(schema, list):
        for v in schema:
            out.extend(_find(v, key))
    return out


@pytest.mark.parametrize("key, attr", [
    ("region", "enum"),
    ("game_version", "pattern"),
    ("data_game_version", "pattern"),
    ("unit_id", "minimum"),
])
def test_shared_field_rules_agree_across_schemas(key, attr):
    values = []
    for name in SCHEMAS:
        for sub in _find(load_schema(name), key):
            if attr in sub:
                values.append(json.dumps(sub[attr]))
    if key == "data_game_version":
        values.append(json.dumps(load_schema("units")["$defs"]["region_list"]["properties"]
                                 ["game_version"]["pattern"]))
    assert len(values) >= 2
    assert len(set(values)) == 1, values


def _patterns(schema):
    if isinstance(schema, dict):
        for k, v in schema.items():
            if k == "pattern" and isinstance(v, str):
                yield v
            else:
                yield from _patterns(v)
    elif isinstance(schema, list):
        for v in schema:
            yield from _patterns(v)


def test_utc_patterns_agree():
    patterns = {p for name in SCHEMAS for p in _patterns(load_schema(name)) if "T[0-9]" in p}
    assert len(patterns) == 1, patterns


# --- profile backups --------------------------------------------------------


@pytest.mark.parametrize("path", files("profile", "valid"), ids=ids(files("profile", "valid")))
def test_valid_profile_fixtures(path):
    assert schema_errors("profile", load(path)) == []


@pytest.mark.parametrize("path", files("profile", "invalid"),
                         ids=ids(files("profile", "invalid")))
def test_invalid_profile_fixtures(path):
    assert schema_errors("profile", load(path)) != []


@pytest.mark.parametrize("path", files("profile", "invariant"),
                         ids=ids(files("profile", "invariant")))
def test_invariant_profile_fixtures_pass_schema(path):
    # The app refuses these (tests/js/validate.test.js); the schema cannot express the rule.
    assert schema_errors("profile", load(path)) == []


def test_note_limit_counts_code_points():
    doc = load(FIX / "profile" / "valid" / "SYNTHETIC_full.json")
    notes = [u["note"] for p in doc["profiles"] for u in p["units"]]
    longest = max(notes, key=len)
    assert len(longest) == 1000
    assert len(longest.encode("utf-16-le")) // 2 > 1000  # would fail a UTF-16 count


# --- owned.json -------------------------------------------------------------


@pytest.mark.parametrize("path", files("owned", "valid"), ids=ids(files("owned", "valid")))
def test_valid_owned_fixtures(path):
    assert schema_errors("owned", load(path)) == []


@pytest.mark.parametrize("path", files("owned", "invalid"), ids=ids(files("owned", "invalid")))
def test_invalid_owned_fixtures(path):
    assert schema_errors("owned", load(path)) != []


def test_owned_schema_fields_are_suite_contract_names():
    props = load_schema("owned")["properties"]
    assert set(props) == {"schema_version", "region", "game_version", "units"}
    item = load_schema("owned")["$defs"]["owned_form"]
    assert set(item["required"]) == {"unit_id", "form"}
    assert set(item["properties"]) == {"unit_id", "form", "level", "plus_level"}


# --- units.json -------------------------------------------------------------


@pytest.mark.parametrize("path", files("units", "valid"), ids=ids(files("units", "valid")))
def test_valid_units_fixtures(path):
    errors, warnings = validate_units.check_units(load(path))
    assert errors == [] and warnings == []


@pytest.mark.parametrize("path", files("units", "invalid"), ids=ids(files("units", "invalid")))
def test_invalid_units_fixtures(path):
    assert schema_errors("units", load(path)) != []


@pytest.mark.parametrize("path", files("units", "invariant"),
                         ids=ids(files("units", "invariant")))
def test_invariant_units_fixtures(path):
    doc = load(path)
    assert schema_errors("units", doc) == []
    errors, _ = validate_units.check_units(doc)
    assert errors


def test_same_unit_may_have_different_form_counts_per_region():
    doc = load(FIX / "units" / "valid" / "SYNTHETIC_units.json")
    counts = {b["region"]: {u["unit_id"]: len(u["forms"]) for u in b["units"]}
              for b in doc["regions"]}
    assert counts["en"][0] != counts["jp"][0]


def test_missing_rarity_label_is_a_warning_only():
    doc = load(FIX / "units" / "valid" / "SYNTHETIC_units.json")
    doc["regions"][0]["rarity_labels"] = doc["regions"][0]["rarity_labels"][:1]
    errors, warnings = validate_units.check_units(doc)
    assert errors == []
    assert warnings == ["units.json region en: rarity codes with no label: [1]"]


def test_no_rarity_labels_at_all_is_not_a_warning():
    # bc-dataset publishes no rarity names (its docs/ID_SCHEME.md); the app shows codes.
    doc = load(FIX / "units" / "valid" / "SYNTHETIC_units.json")
    for block in doc["regions"]:
        block["rarity_labels"] = []
    assert validate_units.check_units(doc) == ([], [])


def test_independence_flag_on_a_status_other_than_cross_checked_is_an_error():
    # independence_unproven only qualifies cross-checked (D46); the gate refuses it elsewhere.
    doc = load(FIX / "units" / "valid" / "SYNTHETIC_units.json")
    block = doc["regions"][0]
    assert block["field_status"]["forms"] != "cross-checked"
    block["independence_unproven"]["forms"] = True
    assert schema_errors("units", doc) == []
    errors, _ = validate_units.check_units(doc)
    assert any("independence_unproven is true for forms" in e for e in errors)


# --- committed site data ----------------------------------------------------


def test_committed_unit_list_passes_its_gate():
    errors, warnings, summary = validate_units.run(UNITS_PATH, PROVENANCE_PATH)
    assert errors == [] and warnings == []
    assert summary.endswith("unit(s)")


def test_provenance_hash_matches_units_file():
    prov = load(PROVENANCE_PATH)
    assert prov["output_sha256"] == hashlib.sha256(UNITS_PATH.read_bytes()).hexdigest()


def test_unit_list_is_empty_until_a_bc_dataset_release_is_vendored():
    # Andrew's decision 2 (2026-10-22): real units come only from bc-dataset.
    units = load(UNITS_PATH)
    prov = load(PROVENANCE_PATH)
    if prov["tag"] is None and prov["source_commit"] is None:
        assert units["regions"] == [] and units["dataset_tag"] is None
        assert prov["inputs"] == [] and prov["retrieved_utc"] is None
    else:
        assert prov["inputs"], "a vendored release must list its input files"


def _copy_site_data(tmp_path: Path) -> tuple[Path, Path]:
    units = tmp_path / "units.json"
    prov = tmp_path / "PROVENANCE.json"
    units.write_bytes(UNITS_PATH.read_bytes())
    prov.write_bytes(PROVENANCE_PATH.read_bytes())
    return units, prov


def test_cli_ok(tmp_path, capsys):
    units, _ = _copy_site_data(tmp_path)
    assert validate_units.main([str(units)]) == 0
    assert capsys.readouterr().out.startswith("validate_units: ok")


def test_cli_fails_on_stale_provenance_hash(tmp_path, capsys):
    units, prov = _copy_site_data(tmp_path)
    doc = load(prov)
    doc["output_sha256"] = "0" * 64
    prov.write_text(dumps(doc), encoding="utf-8")
    assert validate_units.main([str(units)]) == 1
    assert "output_sha256" in capsys.readouterr().err


def test_cli_fails_on_non_canonical_json(tmp_path, capsys):
    units, prov = _copy_site_data(tmp_path)
    text = json.dumps(load(units))  # compact, not canonical
    units.write_text(text, encoding="utf-8")
    doc = load(prov)
    doc["output_sha256"] = hashlib.sha256(text.encode()).hexdigest()
    prov.write_text(dumps(doc), encoding="utf-8")
    assert validate_units.main([str(units)]) == 1
    assert "canonical" in capsys.readouterr().err


def test_cli_missing_file_exits_2(tmp_path, capsys):
    assert validate_units.main([str(tmp_path / "nope.json"), "--no-provenance"]) == 2
    err = capsys.readouterr().err
    assert "cannot be read" in err and "What to do" in err
    assert "Traceback" not in err


def test_cli_not_json_exits_2(tmp_path, capsys):
    bad = tmp_path / "units.json"
    bad.write_text("{not json", encoding="utf-8")
    assert validate_units.main([str(bad), "--no-provenance"]) == 2
    assert "not valid UTF-8 JSON" in capsys.readouterr().err


# --- bc-dataset inputs (real samples, docs/inputs/bc-dataset/) ---------------

INPUTS = ROOT / "docs" / "inputs" / "bc-dataset" / "samples"
NEEDED = {
    "units.csv": {"region", "game_version", "unit_id", "rarity_code", "max_level",
                  "max_plus_level", "form_count"},
    "unit_forms.csv": {"region", "game_version", "unit_id", "form"},
    "names.csv": {"region", "game_version", "lang", "entity_type", "unit_id", "form", "name"},
}


@pytest.mark.parametrize("region", ["en", "jp", "kr", "tw"])
@pytest.mark.parametrize("table", sorted(NEEDED))
def test_bc_dataset_samples_have_the_columns_units_json_needs(region, table):
    header = (INPUTS / region / table).read_text(encoding="utf-8").splitlines()[0].split(",")
    assert NEEDED[table] <= set(header), sorted(NEEDED[table] - set(header))


def test_bc_dataset_publishes_no_cat_guide_flag_yet():
    # Recheck of 2026-10-23 (docs/DECISIONS.md D28): units.json in_cat_guide stays null
    # until bc-dataset publishes the flag. This test fails when it does, as a reminder.
    header = (INPUTS / "en" / "units.csv").read_text(encoding="utf-8").splitlines()[0]
    assert "cat_guide" not in header and "picture_book" not in header
