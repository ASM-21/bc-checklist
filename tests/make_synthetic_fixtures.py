"""Write the SYNTHETIC_ fixtures in fixtures/. Run from the repo root:

    python tests/make_synthetic_fixtures.py

The values are made up and test plumbing only (fixtures/README.md). Writes
only files whose bytes change.
"""

import copy
import sys
from collections.abc import Callable
from pathlib import Path

sys.path.insert(0, ".")
from tools.stable_json import write_if_changed  # noqa: E402

F = Path("fixtures")
DELETE = object()


def changed(base: dict, path: tuple, value) -> dict:
    """Deep copy of base with the item at path set to value (or deleted)."""
    doc = copy.deepcopy(base)
    target = doc
    for key in path[:-1]:
        target = target[key]
    if value is DELETE:
        del target[path[-1]]
    else:
        target[path[-1]] = value
    return doc


def edited(base: dict, fn: Callable[[dict], None]) -> dict:
    doc = copy.deepcopy(base)
    fn(doc)
    return doc


def write_all(folder: Path, docs: dict[str, dict]) -> None:
    for name, doc in docs.items():
        write_if_changed(folder / f"{name}.json", doc)


def unit(uid, owned=False, forms=(), level=None, plus=None, wish=False, note="",
         archived=False, name=None):
    return {"unit_id": uid, "owned": owned, "forms": list(forms), "level": level,
            "plus_level": plus, "wishlist": wish, "note": note, "archived": archived,
            "last_seen_name": name}


def profile(pid, region, units, name="SYNTHETIC profile", ver="15.6.0"):
    return {"profile_id": pid, "name": name, "region": region, "data_game_version": ver,
            "completion_set": "cat_guide", "created_utc": "2026-10-22T10:00:00.000Z",
            "updated_utc": "2026-10-22T11:00:00.000Z", "units": units}


def backup(profiles):
    return {"format": "bc-checklist-profiles", "schema_version": "1.0.0",
            "exported_utc": "2026-10-22T12:00:00.000Z", "profiles": profiles}


def swap_first_units(doc):
    units = doc["profiles"][0]["units"]
    units[0], units[1] = units[1], units[0]


def repeat_unit(doc):
    units = doc["profiles"][0]["units"]
    units.append(copy.deepcopy(units[3]))


def profiles() -> None:
    # A note of exactly 1000 code points, with emoji (2 UTF-16 units each).
    long_note = "SYNTHETIC " + "\U0001F431" * 990
    assert len(long_note) == 1000
    minimal = backup([profile("p-min", "en", [], ver=None)])
    full = backup([
        profile("p-en", "en", [
            unit(0, owned=True, forms=[0, 1], level=30, plus=5, name="SYNTHETIC unit 0"),
            unit(3, wish=True, note="SYNTHETIC note"),
            unit(7, owned=True, name="SYNTHETIC unit 7"),
            unit(9, owned=True, forms=[0], archived=True, note=long_note,
                 name="SYNTHETIC archived unit"),
        ], name="SYNTHETIC EN \U0001F431"),
        profile("p-jp", "jp", [unit(0, owned=True, forms=[0, 1, 2], level=1, plus=0)]),
    ])
    write_all(F / "profile" / "valid", {"SYNTHETIC_minimal": minimal, "SYNTHETIC_full": full})
    u0 = ("profiles", 0, "units", 0)
    write_all(F / "profile" / "invalid", {
        "SYNTHETIC_unknown_field": changed(full, (*u0, "SYNTHETIC_extra"), 1),
        "SYNTHETIC_missing_field": changed(full, ("profiles", 0, "units", 1, "note"), DELETE),
        "SYNTHETIC_wrong_type_level": changed(full, (*u0, "level"), "30"),
        "SYNTHETIC_level_zero": changed(full, (*u0, "level"), 0),
        "SYNTHETIC_forms_without_owned": changed(full, (*u0, "owned"), False),
        "SYNTHETIC_note_too_long": changed(full, ("profiles", 0, "units", 3, "note"),
                                           long_note + "x"),
        "SYNTHETIC_bad_region": changed(full, ("profiles", 1, "region"), "us"),
        "SYNTHETIC_wrong_format": changed(full, ("format",), "something-else"),
        "SYNTHETIC_no_profiles": changed(full, ("profiles",), []),
        "SYNTHETIC_repeated_form": changed(full, (*u0, "forms"), [1, 1]),
        "SYNTHETIC_name_too_long": changed(full, ("profiles", 0, "name"), "S" * 61),
        "SYNTHETIC_bad_time": changed(full, ("exported_utc",), "2026-10-22 12:00:00"),
        "SYNTHETIC_negative_unit_id": changed(full, (*u0, "unit_id"), -1),
    })
    # Valid under the schema, refused by the app's extra rules.
    write_all(F / "profile" / "invariant", {
        "SYNTHETIC_duplicate_profile_id": changed(full, ("profiles", 1, "profile_id"), "p-en"),
        "SYNTHETIC_unsorted_units": edited(full, swap_first_units),
        "SYNTHETIC_repeated_unit": edited(full, repeat_unit),
        "SYNTHETIC_unsorted_forms": changed(full, (*u0, "forms"), [1, 0]),
    })


def owned() -> None:
    doc = {"schema_version": "1.0.0", "region": "en", "game_version": "15.6.0",
           "units": [{"unit_id": 0, "form": 0, "level": 30, "plus_level": 5},
                     {"unit_id": 0, "form": 1, "level": 30, "plus_level": 5},
                     {"unit_id": 9, "form": 0}]}
    empty = {"schema_version": "1.0.0", "region": "jp", "game_version": "15.7.0", "units": []}
    write_all(F / "owned" / "valid", {"SYNTHETIC_owned": doc, "SYNTHETIC_owned_empty": empty})
    write_all(F / "owned" / "invalid", {
        "SYNTHETIC_missing_form": changed(doc, ("units", 2, "form"), DELETE),
        "SYNTHETIC_null_level": changed(doc, ("units", 2, "level"), None),
        "SYNTHETIC_major_2": changed(doc, ("schema_version",), "2.0.0"),
    })


def unit_row(uid, rarity, in_guide, nforms, region, base=50, plus=10):
    return {"unit_id": uid, "rarity_code": rarity, "in_cat_guide": in_guide,
            "max_level": base, "max_plus_level": plus,
            "forms": [{"form": f, "name": f"SYNTHETIC {region} unit {uid} form {f}"}
                      for f in range(nforms)]}


def swap_first_en_units(doc):
    units = doc["regions"][0]["units"]
    units[0], units[1] = units[1], units[0]


def reverse_regions(doc):
    doc["regions"].reverse()


def reverse_forms(doc):
    doc["regions"][0]["units"][1]["forms"].reverse()


def units() -> None:
    status = {"rarity_code": "cross-checked", "rarity_label": "single-source",
              "forms": "single-source",
              "form_name": "cross-checked", "in_cat_guide": "single-source",
              "max_level": "cross-checked", "max_plus_level": "cross-checked"}
    unproven = dict.fromkeys(status, False) | {"rarity_code": True}
    labels = [{"rarity_code": 0, "label": "SYNTHETIC rarity A"},
              {"rarity_code": 1, "label": "SYNTHETIC rarity B"}]
    # The same unit_id has a different form count in each region.
    doc = {
        "schema_version": "1.1.0", "dataset_repo": "https://github.com/ASM-21/bc-dataset",
        "dataset_tag": "SYNTHETIC-v0",
        "dataset_commit": "0" * 40, "regions": [
            {"region": "en", "game_version": "15.6.0", "dataset_tag": None, "field_status": status,
             "independence_unproven": unproven,
             "rarity_labels": labels,
             "units": [unit_row(0, 0, True, 2, "en"), unit_row(1, 1, True, 3, "en"),
                       unit_row(2, 1, False, 2, "en", base=None, plus=None)]},
            {"region": "jp", "game_version": "15.7.0", "dataset_tag": None, "field_status": status,
             "independence_unproven": unproven,
             "rarity_labels": labels,
             "units": [unit_row(0, 0, True, 3, "jp"), unit_row(1, 1, True, 3, "jp"),
                       unit_row(2, 1, True, 2, "jp"), unit_row(3, 0, True, 1, "jp")]},
        ]}
    write_all(F / "units" / "valid", {"SYNTHETIC_units": doc})
    write_all(F / "units" / "invariant", {
        "SYNTHETIC_unsorted_units": edited(doc, swap_first_en_units),
        "SYNTHETIC_unsorted_regions": edited(doc, reverse_regions),
        "SYNTHETIC_unsorted_forms": edited(doc, reverse_forms),
    })
    write_all(F / "units" / "invalid", {
        "SYNTHETIC_string_rarity": changed(doc, ("regions", 0, "units", 0, "rarity_code"), "0"),
        "SYNTHETIC_bad_status": changed(doc, ("regions", 0, "field_status", "rarity_code"),
                                        "probably"),
    })


def case(cid, kind, region, ver, uid, form, observed):
    return {"schema_version": "1.0.0", "case_id": cid, "kind": kind, "region": region,
            "game_version": ver, "unit_id": uid, "form": form, "observed": observed,
            "source": "in-game",
            "evidence": "SYNTHETIC: test plumbing only, not an observation",
            "observed_by": "SYNTHETIC", "observed_date": "2026-10-22"}


def golden() -> None:
    """Golden cases matched against fixtures/units/valid/SYNTHETIC_units.json."""
    groups = {
        "pass": [
            ("SYNTHETIC_en-count", "cat_guide_count", "en", "15.6.0", None, None,
             {"count": 2}),
            ("SYNTHETIC_en-unit1", "unit", "en", "15.6.0", 1, 2,
             {"name": "SYNTHETIC en unit 1 form 2", "rarity_label": "SYNTHETIC rarity B",
              "form_count": 3, "max_level": 50, "max_plus_level": 10}),
        ],
        "fail": [
            ("SYNTHETIC_jp-count-wrong", "cat_guide_count", "jp", "15.7.0", None, None,
             {"count": 3}),
            ("SYNTHETIC_en-name-wrong", "unit", "en", "15.6.0", 0, 0,
             {"name": "SYNTHETIC other name"}),
            ("SYNTHETIC_en-missing-unit", "unit", "en", "15.6.0", 99, None,
             {"form_count": 2}),
        ],
        "skipped": [
            ("SYNTHETIC_en-old-version", "unit", "en", "15.5.0", 0, None, {"form_count": 9}),
            ("SYNTHETIC_kr-no-list", "cat_guide_count", "kr", "15.6.0", None, None,
             {"count": 1}),
        ],
        # Breaks the schema: a count case must not name a unit.
        "invalid": [
            ("SYNTHETIC_bad", "cat_guide_count", "en", "15.6.0", 3, None, {"count": 1}),
        ],
    }
    for folder, rows in groups.items():
        write_all(F / "golden" / folder, {row[0]: case(*row) for row in rows})


if __name__ == "__main__":
    profiles()
    owned()
    units()
    golden()
    print("fixtures written")
