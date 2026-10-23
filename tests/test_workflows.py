"""Workflow rules from CLAUDE.md section 2, checked on every file in .github/workflows/."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

from src.refresh.contracts import ROOT

FILES = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
PIN = re.compile(r"^\s*(?:-\s*)?uses:\s*[\w.-]+/[\w./-]+@[0-9a-f]{40} # v[0-9][\w.]*\s*$")


def load(path: Path) -> dict:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    data["on"] = data.pop(True, data.get("on"))  # YAML reads a bare "on" key as True
    return data


@pytest.mark.parametrize("path", FILES, ids=[p.name for p in FILES])
def test_workflow_rules(path):
    wf = load(path)
    assert "workflow_dispatch" in wf["on"], "every workflow can be run by hand"
    assert wf["permissions"] == {"contents": "read"}, "minimal top-level permissions"
    assert "concurrency" in wf
    for name, job in wf["jobs"].items():
        assert "timeout-minutes" in job, name


@pytest.mark.parametrize("path", FILES, ids=[p.name for p in FILES])
def test_actions_pinned_to_full_sha_with_version_comment(path):
    for line in path.read_text(encoding="utf-8").splitlines():
        if re.match(r"^\s*(-\s*)?uses:", line):
            assert PIN.match(line), line
        assert "SHA UNVERIFIED" not in line


def test_expected_workflows_exist():
    assert {p.name for p in FILES} >= {"ci.yml", "keepalive.yml", "pages.yml", "refresh.yml"}
