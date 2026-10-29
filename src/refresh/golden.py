"""Golden cases: human observations (CLAUDE.md A1 source S4) checked against units.json.

Each file tests/golden/<case_id>.json follows schemas/golden_case.schema.json
and records what a person saw in the game or on the Battle Cats Wiki. A case
is compared with the unit list for the same region only when the game version
matches exactly; otherwise it is reported as skipped, never as passed.

Results: pass (every observed field matches), fail (any field differs or the
unit is missing), skipped (no list for that region and version).

Examples:
  python -m src.refresh.golden
  python -m src.refresh.golden --cases tests/golden --units site/data/units.json

Exit codes: 0 no failures, 1 at least one case failed, 2 a case file or the
unit list is unreadable or breaks its schema.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from src.refresh.contracts import ROOT, UNITS_PATH, schema_errors

GOLDEN_DIR = ROOT / "tests" / "golden"
# units.json field_status entry behind each observed field.
STATUS_FIELD = {"name": "form_name", "rarity_label": "rarity_label", "form_count": "forms",
                "max_level": "max_level", "max_plus_level": "max_plus_level"}


class GoldenError(Exception):
    """A case file or the unit list cannot be used."""


@dataclass
class Result:
    case_id: str
    status: str  # "pass", "fail" or "skipped"
    details: list[str] = field(default_factory=list)


def load_cases(folder: Path) -> list[dict[str, Any]]:
    """Read and schema-check every *.json case in folder, sorted by file name."""
    if not folder.is_dir():
        raise GoldenError(f"{folder}: is not a folder of golden cases")
    cases = []
    for path in sorted(folder.glob("*.json")):
        try:
            case = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            raise GoldenError(f"{path.name}: cannot be read as JSON ({exc})") from exc
        problems = schema_errors("golden_case", case)
        if problems:
            raise GoldenError(f"{path.name}: breaks schemas/golden_case.schema.json: "
                              + "; ".join(problems))
        if case["case_id"] != path.stem:
            raise GoldenError(f"{path.name}: case_id {case['case_id']!r} must equal the "
                              f"file name without .json ({path.stem!r})")
        cases.append(case)
    return cases


def _unit_facts(block: dict[str, Any], unit: dict[str, Any], form: int | None) -> dict:
    labels = {r["rarity_code"]: r["label"] for r in block["rarity_labels"]}
    names = {f["form"]: f["name"] for f in unit["forms"]}
    return {
        "name": names.get(form) if form is not None else None,
        "rarity_label": labels.get(unit["rarity_code"]),
        "form_count": len(unit["forms"]),
        "max_level": unit["max_level"],
        "max_plus_level": unit["max_plus_level"],
    }


def compare(case: dict[str, Any], units_doc: dict[str, Any]) -> Result:
    """Compare one case with the unit list."""
    cid = case["case_id"]
    blocks = [b for b in units_doc["regions"] if b["region"] == case["region"]]
    if not blocks:
        return Result(cid, "skipped", [f"no unit list for region {case['region']}"])
    block = blocks[0]
    if block["game_version"] != case["game_version"]:
        return Result(cid, "skipped", [
            f"case is for {case['region']} {case['game_version']}, "
            f"the unit list is {block['game_version']}"])
    if case["kind"] == "cat_guide_count":
        flags = [u["in_cat_guide"] for u in block["units"]]
        if block["field_status"]["in_cat_guide"] == "unverified" or all(f is None for f in flags):
            return Result(cid, "skipped", ["the unit list has no Cat Guide flag yet "
                                           "(docs/OPEN_QUESTIONS.md Q13)"])
        if any(flag is None for flag in flags):
            return Result(cid, "fail", ["some units have no Cat Guide flag, so the count "
                                        "cannot be checked"])
        got = sum(1 for flag in flags if flag)
        want = case["observed"]["count"]
        if got != want:
            return Result(cid, "fail", [f"count: observed {want}, unit list has {got}"])
        return Result(cid, "pass")
    units = {u["unit_id"]: u for u in block["units"]}
    unit = units.get(case["unit_id"])
    if unit is None:
        return Result(cid, "fail", [f"unit_id {case['unit_id']} is not in the unit list"])
    facts = _unit_facts(block, unit, case["form"])
    details, compared = [], 0
    for key, want in sorted(case["observed"].items()):
        if block["field_status"].get(STATUS_FIELD[key]) == "unverified":
            details.append(f"{key}: not compared, the unit list does not publish it yet")
            continue
        compared += 1
        if facts[key] != want:
            details.append(f"{key}: observed {want!r}, unit list has {facts[key]!r}")
    failed = any("observed" in d for d in details)
    status = "fail" if failed else "pass" if compared else "skipped"
    return Result(cid, status, details)


def run(cases_dir: Path, units_path: Path) -> list[Result]:
    try:
        units_doc = json.loads(units_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        raise GoldenError(f"{units_path}: cannot be read as JSON ({exc})") from exc
    problems = schema_errors("units", units_doc)
    if problems:
        raise GoldenError(f"{units_path}: breaks schemas/units.schema.json: "
                          + "; ".join(problems))
    return [compare(case, units_doc) for case in load_cases(cases_dir)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m src.refresh.golden",
        description="Compare human observations in tests/golden/ with the app's unit list.",
        epilog="Examples:\n"
               "  python -m src.refresh.golden\n"
               "  python -m src.refresh.golden --cases tests/golden "
               "--units site/data/units.json\n\n"
               "Exit codes: 0 no failures, 1 a case failed, 2 a file is unreadable or "
               "breaks its schema.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--cases", type=Path, default=GOLDEN_DIR,
                        help="folder of golden case files (default: tests/golden)")
    parser.add_argument("--units", type=Path, default=UNITS_PATH,
                        help="unit list (default: site/data/units.json)")
    args = parser.parse_args(argv)
    try:
        results = run(args.cases, args.units)
    except GoldenError as exc:
        print(f"error: {exc}", file=sys.stderr)
        print("What to do: fix the file named above; the format is in "
              "docs/DATA_MODEL.md.", file=sys.stderr)
        return 2
    for result in results:
        print(f"{result.status}: {result.case_id}")
        for detail in result.details:
            print(f"  {detail}")
    counts = {s: sum(1 for r in results if r.status == s) for s in ("pass", "fail", "skipped")}
    print(f"golden: {len(results)} case(s): {counts['pass']} pass, {counts['fail']} fail, "
          f"{counts['skipped']} skipped")
    return 1 if counts["fail"] else 0


if __name__ == "__main__":
    sys.exit(main())
