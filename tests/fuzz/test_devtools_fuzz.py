"""Fuzz tests for invalid slugs, missing dirs, malformed TOML, and MCP 4 MiB frame guard."""

from __future__ import annotations

import io
import json
from pathlib import Path

import pytest

from pypod_scriptforge_autopilot.engine import audit_pypod_environment, scaffold_micro_cli
from pypod_scriptforge_autopilot.mcp_server import MAX_MESSAGE_BYTES, serve_stdio


def test_fuzz_invalid_slugs_and_missing_dirs(tmp_path: Path) -> None:
    for bad_slug in ("", "BadUpper", "under_score", "-leading", "a"):
        with pytest.raises(ValueError):
            scaffold_micro_cli(bad_slug, tmp_path)

    rep = audit_pypod_environment(tmp_path / "nonexistent")
    assert rep.passed is False
    assert rep.findings[0].code == "PYPOD_DIR_NOT_FOUND"


def test_fuzz_malformed_pyproject_toml(tmp_path: Path) -> None:
    bad_repo = tmp_path / "bad-toml"
    bad_repo.mkdir()
    (bad_repo / "pyproject.toml").write_text("[project\nbroken = ", encoding="utf-8")
    rep = audit_pypod_environment(bad_repo)
    assert rep.passed is False
    assert any(f.code == "PYPOD_INVALID_TOML" for f in rep.findings)


def test_fuzz_mcp_4mib_guard_and_bad_json() -> None:
    oversized = "x" * (MAX_MESSAGE_BYTES + 128)
    stdin = io.StringIO(oversized + "\n{bad-json}\n[]\n")
    stdout = io.StringIO()
    assert serve_stdio(stdin=stdin, stdout=stdout) == 0
    lines = [json.loads(line) for line in stdout.getvalue().strip().splitlines()]
    assert len(lines) == 3
    assert lines[0]["error"]["code"] == -32600
    assert lines[1]["error"]["code"] == -32700
    assert lines[2]["error"]["code"] == -32600
