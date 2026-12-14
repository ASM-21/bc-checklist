"""The committed site/data/units.json against the bc-dataset inputs in docs/inputs/.

The full bc-dataset tables are not in the repo; the inputs hold their hashes
(_versions) and real sample rows. These tests tie the committed list to them.
The name samples hold enemy names only, so form names are checked against
real rows in tests/test_build_units.py instead.
"""

from __future__ import annotations

import csv
import json
import re

import pytest
import yaml

from src.refresh.contracts import PROVENANCE_PATH, ROOT, UNITS_PATH

INPUTS = ROOT / "docs" / "inputs" / "bc-dataset"
UNITS = json.loads(UNITS_PATH.read_text(encoding="utf-8"))
PROV = json.loads(PROVENANCE_PATH.read_text(encoding="utf-8"))
BLOCKS = {b["region"]: b for b in UNITS["regions"]}
REGIONS = ["en", "jp", "kr", "tw"]


def sample(region: str, table: str) -> list[dict[str, str]]:
    with (INPUTS / "samples" / region / f"{table}.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_unit_list_is_the_inputs_release_or_snapshot():
    """A tagged list names, per region, the release tag the inputs were copied from; an
    untagged snapshot names the inputs' commit instead (D34, D37)."""
    inputs_prov = json.loads((INPUTS / "PROVENANCE.json").read_text(encoding="utf-8"))
    if UNITS["dataset_tag"] is None:  # unpublished snapshot
        assert UNITS["dataset_commit"] == inputs_prov["source_commit"] == PROV["source_commit"]
        return
    tags = inputs_prov["tag"]
    assert isinstance(tags, dict) and inputs_prov["published"] is True
    assert {b["region"]: b["dataset_tag"] for b in UNITS["regions"]} == tags
    assert UNITS["dataset_tag"] == PROV["tag"] == ",".join(tags[r] for r in sorted(tags))


@pytest.mark.parametrize("region", REGIONS)
def test_input_hashes_equal_the_inputs_versions_table(region):
    versions = {r["table"]: r for r in sample(region, "_versions")}
    block = BLOCKS[region]
    for item in PROV["inputs"]:
        label, table = item["name"].split("/")
        if label != f"{region}-{block['game_version']}":
            continue
        assert item["sha256"] == versions[table.removesuffix(".csv")]["csv_sha256"], item


@pytest.mark.parametrize("region", REGIONS)
def test_counts_equal_the_inputs_versions_table(region):
    versions = {r["table"]: int(r["rows"]) for r in sample(region, "_versions")}
    block = BLOCKS[region]
    assert len(block["units"]) == versions["units"]
    assert sum(len(u["forms"]) for u in block["units"]) == versions["unit_forms"]


@pytest.mark.parametrize("region", REGIONS)
def test_sample_rows_match(region):
    block = BLOCKS[region]
    units = {u["unit_id"]: u for u in block["units"]}
    for row in sample(region, "units"):
        unit = units[int(row["unit_id"])]
        assert block["game_version"] == row["game_version"]
        assert unit["rarity_code"] == int(row["rarity_code"])
        assert unit["max_level"] == int(row["max_level"])
        assert unit["max_plus_level"] == int(row["max_plus_level"])
        assert len(unit["forms"]) == int(row["form_count"])
    for row in sample(region, "unit_forms"):
        assert int(row["form"]) in [f["form"] for f in units[int(row["unit_id"])]["forms"]]
    for row in sample(region, "names"):
        if row["entity_type"] == "unit_form":
            forms = {f["form"]: f["name"] for f in units[int(row["unit_id"])]["forms"]}
            assert forms[int(row["form"])] == row["name"]


def test_unmapped_fields_stay_hidden():
    for block in UNITS["regions"]:
        assert block["field_status"]["in_cat_guide"] == "unverified"
        assert block["field_status"]["rarity_label"] == "unverified"
        assert block["rarity_labels"] == []
        assert all(u["in_cat_guide"] is None for u in block["units"])


@pytest.mark.parametrize("region", REGIONS)
def test_independence_flags_equal_the_inputs_registry(region):
    registry = yaml.safe_load((INPUTS / "columns.yml").read_text(encoding="utf-8"))
    reg = {(c["table"], c["name"]): c for c in registry["columns"]}
    block = BLOCKS[region]
    for field, key in (("rarity_code", ("units", "rarity_code")),
                       ("max_level", ("units", "max_level")),
                       ("max_plus_level", ("units", "max_plus_level")),
                       ("forms", ("units", "form_count")),
                       ("form_name", ("names", "name"))):
        row = reg[key]
        assert block["field_status"][field] == row["verification"], field
        assert block["independence_unproven"][field] == bool(row["independence_unproven"])


CREDIT = ("game data sourced from BCData (https://git.battlecatsmodding.org/fieryhenry/BCData) "
          "which is hosted by fieryhenry (https://codeberg.org/fieryhenry)")


def test_data_credit_is_where_the_data_is_shown_or_shipped():
    # The credit fieryhenry asked for (docs/DECISIONS.md D54, bc-dataset D-57).
    assert CREDIT in PROV["note"]
    for name in ("README.md", "NOTICE"):
        text = " ".join((ROOT / name).read_text(encoding="utf-8").split())
        assert CREDIT in text, name
    html = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    footer = html[html.index("<footer"):html.index("</footer>")]
    assert CREDIT in " ".join(re.sub(r"<[^>]+>", "", footer).split())
