"""Keep the service worker's VERSION and file list in step with site/.

VERSION in site/sw.js is the first 16 hex characters of a SHA-256 over every
file in site/ except sw.js (paths and bytes, sorted). Any change to the app or
the unit list changes it, so browsers fetch the new files and offer "Reload
now". FILES in sw.js must list every file in site/ except sw.js.

Examples:
  python -m src.site_version --check
  python -m src.site_version --write

Exit codes: 0 ok (or written), 1 sw.js is out of date, 2 site/sw.js is missing.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
SW = SITE / "sw.js"
VERSION_RE = re.compile(r'const VERSION = "([0-9a-f]{16})";')


def site_files(site: Path = SITE) -> list[str]:
    return sorted(p.relative_to(site).as_posix() for p in site.rglob("*")
                  if p.is_file() and p.name != "sw.js" and not p.name.startswith("."))


def version(site: Path = SITE) -> str:
    digest = hashlib.sha256()
    for rel in site_files(site):
        digest.update(rel.encode("utf-8") + b"\0" + (site / rel).read_bytes() + b"\0")
    return digest.hexdigest()[:16]


def listed_files(text: str) -> list[str]:
    block = re.search(r"const FILES = \[(.*?)\];", text, re.S)
    if not block:
        return []
    return sorted(f for f in re.findall(r'"([^"]+)"', block.group(1)) if f != "./")


def problems(site: Path = SITE) -> list[str]:
    text = (site / "sw.js").read_text(encoding="utf-8")
    out = []
    match = VERSION_RE.search(text)
    want = version(site)
    if not match or match.group(1) != want:
        out.append(f"sw.js VERSION is {match.group(1) if match else 'missing'}, expected {want}")
    if listed_files(text) != site_files(site):
        missing = sorted(set(site_files(site)) - set(listed_files(text)))
        extra = sorted(set(listed_files(text)) - set(site_files(site)))
        out.append(f"sw.js FILES differs from site/: missing {missing}, extra {extra}")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m src.site_version",
        description="Check or update the service worker's VERSION and file list.",
        epilog="Examples:\n  python -m src.site_version --check\n  python -m src.site_version "
               "--write\n\nExit codes: 0 ok or written, 1 sw.js is out of date, 2 sw.js missing.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="fail if sw.js is out of date")
    mode.add_argument("--write", action="store_true", help="update VERSION in sw.js")
    args = parser.parse_args(argv)
    if not SW.is_file():
        print("error: site/sw.js is missing. What to do: restore it from git.", file=sys.stderr)
        return 2
    if args.write:
        text = SW.read_text(encoding="utf-8")
        new = VERSION_RE.sub(f'const VERSION = "{version()}";', text)
        if new != text:
            SW.write_text(new, encoding="utf-8")
        left = problems()
        for p in left:
            print(f"FAIL {p}. What to do: edit FILES in site/sw.js by hand.", file=sys.stderr)
        print(f"site_version: VERSION {version()}")
        return 1 if left else 0
    found = problems()
    for p in found:
        print(f"FAIL {p}. What to do: run python -m src.site_version --write.", file=sys.stderr)
    if not found:
        print(f"site_version: ok ({version()})")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
