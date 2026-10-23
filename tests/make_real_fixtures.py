"""Write the small real-capture fixtures in fixtures/bc-dataset/ (maintainers only).

Reads bc-dataset release zips (passed as arguments), keeps the rows for the
first 30 unit IDs of the units, unit_forms and names (unit_form) tables and
the registry rows for those tables, and rewrites _versions with the subset's
row counts and hashes so the builder's hash gate can run on it. Run from the
repo root:

    python tests/make_real_fixtures.py path/to/bc-dataset-en-14.7.0.zip ...

The rows are real bc-dataset output (see fixtures/bc-dataset/README.md); only
the selection and the _versions rows are changed.
"""

import csv
import hashlib
import io
import sys
import zipfile
from pathlib import Path

KEEP_UNITS = 30
OUT = Path("fixtures") / "bc-dataset"


def rows(data: bytes) -> tuple[list[str], list[dict[str, str]]]:
    reader = csv.DictReader(io.StringIO(data.decode("utf-8"), newline=""))
    return list(reader.fieldnames or []), list(reader)


def to_csv(header: list[str], items: list[dict[str, str]]) -> bytes:
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=header, lineterminator="\n")
    writer.writeheader()
    writer.writerows(items)
    return buf.getvalue().encode("utf-8")


def keep(table: str, row: dict[str, str]) -> bool:
    if table in ("units", "unit_forms"):
        return int(row["unit_id"]) < KEEP_UNITS
    if table == "names":
        return row["entity_type"] == "unit_form" and int(row["unit_id"]) < KEEP_UNITS
    if table == "_columns":
        return row["table"] in ("units", "unit_forms", "names")
    raise ValueError(table)


def main(paths: list[str]) -> None:
    for path in paths:
        with zipfile.ZipFile(path) as archive:
            prov = archive.read("PROVENANCE.json")
            label = Path(path).stem.removeprefix("bc-dataset-")
            dest = OUT / label
            (dest / "csv").mkdir(parents=True, exist_ok=True)
            (dest / "PROVENANCE.json").write_bytes(prov)
            vheader, versions = rows(archive.read("csv/_versions.csv"))
            new_versions = []
            for table in ("_columns", "names", "unit_forms", "units"):
                header, items = rows(archive.read(f"csv/{table}.csv"))
                data = to_csv(header, [r for r in items if keep(table, r)])
                (dest / "csv" / f"{table}.csv").write_bytes(data)
                entry = dict(next(v for v in versions if v["table"] == table))
                entry["rows"] = str(data.decode("utf-8").count("\n") - 1)
                entry["csv_sha256"] = hashlib.sha256(data).hexdigest()
                new_versions.append(entry)
            (dest / "csv" / "_versions.csv").write_bytes(to_csv(vheader, new_versions))
    print("real fixtures written")


if __name__ == "__main__":
    main(sys.argv[1:])
