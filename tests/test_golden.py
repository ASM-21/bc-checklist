"""Golden-test harness: the loader and comparator, then the real cases.

Plumbing is tested with SYNTHETIC cases in fixtures/golden/ against
fixtures/units/valid/SYNTHETIC_units.json. The real cases live in
tests/golden/ (human observations, CLAUDE.md A1 source S4) and are compared
with site/data/units.json; none may fail.
"""

from __future__ import annotations

import json

import pytest

from src.refresh import golden
from src.refresh.contracts import ROOT, UNITS_PATH
from tools.stable_json import dumps

FIX = ROOT / "fixtures" / "golden"
SYNTH_UNITS = ROOT / "fixtures" / "units" / "valid" / "SYNTHETIC_units.json"


@pytest.mark.parametrize("expected", ["pass", "fail", "skipped"])
def test_synthetic_cases_give_expected_status(expected):
    results = golden.run(FIX / expected, SYNTH_UNITS)
    assert results, f"no cases in fixtures/golden/{expected}"
    for result in results:
        assert result.status == expected, (result.case_id, result.details)
        if expected != "pass":
            assert result.details


def test_failure_details_name_the_field():
    results = {r.case_id: r for r in golden.run(FIX / "fail", SYNTH_UNITS)}
    detail = results["SYNTHETIC_en-name-wrong"].details[0]
    assert detail.startswith("name: observed 'SYNTHETIC other name'")


def test_case_breaking_schema_is_refused():
    with pytest.raises(golden.GoldenError, match="golden_case.schema.json"):
        golden.load_cases(FIX / "invalid")


def test_case_id_must_match_file_name(tmp_path):
    case = json.loads((FIX / "pass" / "SYNTHETIC_en-count.json").read_text(encoding="utf-8"))
    (tmp_path / "SYNTHETIC_other.json").write_text(dumps(case), encoding="utf-8")
    with pytest.raises(golden.GoldenError, match="must equal the file name"):
        golden.load_cases(tmp_path)


def test_count_is_skipped_while_the_list_has_no_cat_guide_flag(tmp_path):
    units = json.loads(SYNTH_UNITS.read_text(encoding="utf-8"))
    units["regions"][0]["field_status"]["in_cat_guide"] = "unverified"
    path = tmp_path / "units.json"
    path.write_text(dumps(units), encoding="utf-8")
    count = [r for r in golden.run(FIX / "pass", path) if r.case_id == "SYNTHETIC_en-count"][0]
    assert count.status == "skipped" and "Q13" in count.details[0]


def test_null_cat_guide_flag_fails_count(tmp_path):
    units = json.loads(SYNTH_UNITS.read_text(encoding="utf-8"))
    units["regions"][0]["units"][0]["in_cat_guide"] = None
    path = tmp_path / "units.json"
    path.write_text(dumps(units), encoding="utf-8")
    results = golden.run(FIX / "pass", path)
    count = [r for r in results if r.case_id == "SYNTHETIC_en-count"][0]
    assert count.status == "fail"


def test_cli_exit_codes(capsys):
    assert golden.main(["--cases", str(FIX / "pass"), "--units", str(SYNTH_UNITS)]) == 0
    assert golden.main(["--cases", str(FIX / "fail"), "--units", str(SYNTH_UNITS)]) == 1
    assert golden.main(["--cases", str(FIX / "invalid"), "--units", str(SYNTH_UNITS)]) == 2
    err = capsys.readouterr().err
    assert "What to do" in err and "Traceback" not in err


def test_missing_cases_folder_is_an_error_not_a_pass(tmp_path, capsys):
    # Stage 3 audit: a mistyped --cases path used to report "0 case(s)" and exit 0.
    missing = tmp_path / "no-such-folder"
    assert golden.main(["--cases", str(missing), "--units", str(SYNTH_UNITS)]) == 2
    err = capsys.readouterr().err
    assert "is not a folder" in err and "Traceback" not in err


def test_real_golden_cases_do_not_fail():
    results = golden.run(golden.GOLDEN_DIR, UNITS_PATH)
    failed = [(r.case_id, r.details) for r in results if r.status == "fail"]
    assert failed == []


def test_unpublished_fields_are_not_compared(tmp_path):
    units = json.loads(SYNTH_UNITS.read_text(encoding="utf-8"))
    units["regions"][0]["field_status"]["rarity_label"] = "unverified"
    path = tmp_path / "units.json"
    path.write_text(dumps(units), encoding="utf-8")
    case = json.loads((FIX / "pass" / "SYNTHETIC_en-unit1.json").read_text(encoding="utf-8"))
    case["observed"] = {"rarity_label": "SYNTHETIC wrong label"}
    folder = tmp_path / "cases"
    folder.mkdir()
    (folder / "SYNTHETIC_en-unit1.json").write_text(dumps(case), encoding="utf-8")
    result = golden.run(folder, path)[0]
    assert result.status == "skipped"
    assert "not compared" in result.details[0]
