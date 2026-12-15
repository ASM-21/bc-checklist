"""Look for new tagged bc-dataset releases and rebuild the unit list from them.

Used by .github/workflows/refresh.yml. Steps:

  1. One request to the GitHub REST API for bc-dataset's releases.
  2. Per region, the newest release that is published (not a draft or
     prerelease), is tagged <region>-<game version> and has the asset
     bc-dataset-<tag>.zip (names as in bc-dataset's LATEST.json).
  3. If every region in the current units.json has such a release, and any
     tag differs from the current one, download those zips (checking the
     asset's sha256 digest when the API gives one) and run the builder with
     all its gates (src/refresh/build_units.py).
  4. Copy the inputs the tests check the list against (samples, the data
     dictionary, provenance) into docs/inputs/bc-dataset/ from the same zips
     (src/refresh/inputs_copy.py), so the list and its inputs move together.
  5. Write outputs for the workflow: changed, title, failure_key; and a pull
     request body in .cache/refresh/pr-body.md.

Nothing is written when a region has no tagged release yet, when nothing
changed, or when any gate fails; the last good unit list stays.

Examples:
  python -m src.refresh.check_release --dry-run
  python -m src.refresh.check_release --github-output "$GITHUB_OUTPUT"

Exit codes: 0 up to date, waiting or rebuilt; 1 a gate failed (nothing
written); 2 the releases could not be fetched or read.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from src.refresh import build_units, inputs_copy
from src.refresh.contracts import ROOT, UNITS_PATH
from tools.polite_http import FetchError, PoliteClient
from tools.stable_json import dumps, write_text_if_changed

API = "https://api.github.com/repos/ASM-21/bc-dataset/releases?per_page=100"
TAG_RE = re.compile(r"^(en|jp|kr|tw)-([0-9]+(?:\.[0-9]+)*)$")
WORK = ROOT / ".cache" / "refresh"


class FetchProblem(Exception):
    """Releases or assets could not be fetched (exit 2)."""


def newest_releases(releases: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Per region, the newest usable release: {region: {tag, version, asset}}."""
    best: dict[str, dict[str, Any]] = {}
    for rel in releases:
        if rel.get("draft") or rel.get("prerelease"):
            continue
        match = TAG_RE.match(rel.get("tag_name", ""))
        if not match:
            continue
        tag = rel["tag_name"]
        asset = next((a for a in rel.get("assets", [])
                      if a.get("name") == f"bc-dataset-{tag}.zip"), None)
        if asset is None:
            continue
        version = tuple(int(p) for p in match.group(2).split("."))
        region = match.group(1)
        if region not in best or version > best[region]["version"]:
            best[region] = {"tag": tag, "version": version, "asset": asset}
    return best


def plan(current: dict[str, Any], best: dict[str, dict[str, Any]]) -> tuple[str, list[str]]:
    """Return (decision, notes). decision: "build", "waiting" or "up-to-date"."""
    regions = [b["region"] for b in current.get("regions", [])] or sorted(best)
    missing = [r for r in regions if r not in best]
    if missing:
        return "waiting", [f"no tagged bc-dataset release yet for: {', '.join(missing)}"]
    have = {b["region"]: b.get("dataset_tag") for b in current.get("regions", [])}
    if all(have.get(r) == best[r]["tag"] for r in regions):
        return "up-to-date", [f"already on {', '.join(best[r]['tag'] for r in regions)}"]
    return "build", [f"{r}: {have.get(r) or 'snapshot'} -> {best[r]['tag']}" for r in regions]


def _download(client: PoliteClient, asset: dict[str, Any], dest: Path) -> str:
    try:
        body = client.get(asset["browser_download_url"]).body
    except FetchError as exc:
        raise FetchProblem(str(exc)) from exc
    digest = hashlib.sha256(body).hexdigest()
    want = asset.get("digest")
    if isinstance(want, str) and want.startswith("sha256:") and want[7:] != digest:
        raise FetchProblem(f"{asset['name']}: downloaded bytes hash to {digest}, the release "
                           f"says {want[7:]}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(body)
    return digest


def run(client: PoliteClient, *, dry_run: bool, out: Path,
        work: Path = WORK, inputs: Path | None = None) -> dict[str, Any]:
    """inputs: the docs/inputs/bc-dataset folder to update with the list, or None."""
    try:
        releases = client.get(API).json()
    except (FetchError, ValueError) as exc:
        raise FetchProblem(f"bc-dataset releases could not be read: {exc}") from exc
    if not isinstance(releases, list):
        raise FetchProblem("bc-dataset releases: the API did not return a list")
    units_path = out / UNITS_PATH.name
    current = json.loads(units_path.read_text(encoding="utf-8")) if units_path.is_file() else {}
    best = newest_releases(releases)
    decision, notes = plan(current, best)
    result: dict[str, Any] = {"decision": decision, "notes": notes, "changed": False}
    if decision != "build" or dry_run:
        return result
    regions = [b["region"] for b in current.get("regions", [])] or sorted(best)
    sources, tags, hashes, digests = [], {}, [], {}
    for region in regions:
        info = best[region]
        dest = work / f"{info['tag']}.zip"
        digests[region] = _download(client, info["asset"], dest)
        hashes.append(f"{info['asset']['name']}: sha256 {digests[region]}")
        sources.append(dest)
        tags[region] = info["tag"]
    retrieved = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    units, prov = build_units.build(sources, repo=build_units.DEFAULT_REPO, tags=tags,
                                    commit=None, retrieved_utc=retrieved,
                                    field_map=build_units.load_field_map())
    notes += build_units.change_gate(current or None, units, 2.0, False)
    changed = write_text_if_changed(units_path, dumps(units))
    changed |= write_text_if_changed(out / "PROVENANCE.json", dumps(prov))
    if inputs is not None:
        changed |= inputs_copy.update_inputs(dict(zip(regions, sources, strict=True)), tags,
                                             digests, retrieved, inputs)
    result.update(changed=changed, tags=units["dataset_tag"], notes=notes + hashes)
    return result


def _outputs(result: dict[str, Any], failure_key: str | None) -> dict[str, str]:
    title = f"Update unit list to bc-dataset {result.get('tags')}" if result.get("changed") else ""
    return {"changed": "true" if result.get("changed") else "false", "title": title,
            "failure_key": failure_key or ""}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m src.refresh.check_release",
        description="Rebuild site/data/units.json when bc-dataset publishes new tagged releases.",
        epilog="Examples:\n  python -m src.refresh.check_release --dry-run\n"
               "  python -m src.refresh.check_release --github-output \"$GITHUB_OUTPUT\"\n\n"
               "Exit codes: 0 up to date, waiting or rebuilt; 1 a gate failed; 2 fetch error.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--dry-run", action="store_true",
                        help="only report what would happen; download and write nothing")
    parser.add_argument("--github-output", type=Path, default=None,
                        help="file to append workflow outputs to")
    parser.add_argument("--out", type=Path, default=UNITS_PATH.parent, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    code, key, result = 0, None, {}
    try:
        inputs = inputs_copy.INPUTS_DIR if args.out == UNITS_PATH.parent else None
        result = run(PoliteClient(), dry_run=args.dry_run, out=args.out, inputs=inputs)
        for note in result["notes"]:
            print(f"note: {note}")
        print(f"check_release: {result['decision']}"
              + (", unit list updated" if result.get("changed") else ""))
        if result.get("changed"):
            WORK.mkdir(parents=True, exist_ok=True)
            body = ["Automatic update from bc-dataset's tagged releases.", ""]
            body += [f"- {n}" for n in result["notes"]]
            body += ["", "Gates passed (hashes, row counts, references, change size). Check the "
                     "counts against docs/FIRST_RUN_CHECKLIST.md before merging."]
            (WORK / "pr-body.md").write_text("\n".join(body) + "\n", encoding="utf-8")
    except FetchProblem as exc:
        code, key = 2, "refresh:fetch"
        print(f"error: {exc}", file=sys.stderr)
        print("What to do: nothing was changed. Rerun later; if it keeps failing, check that "
              "bc-dataset's releases are public.", file=sys.stderr)
    except build_units.GateError as exc:
        code, key = 1, "refresh:gate"
        print(f"FAIL gate: {exc}", file=sys.stderr)
        print("Nothing was written; the last good unit list is unchanged. What to do: check "
              "the release and report it to bc-dataset.", file=sys.stderr)
    except build_units.SourceError as exc:
        code, key = 1, "refresh:source"
        print(f"FAIL source: {exc}", file=sys.stderr)
    if args.github_output:
        with args.github_output.open("a", encoding="utf-8") as handle:
            for name, value in _outputs(result, key).items():
                handle.write(f"{name}={value}\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
