"""Unit tests for PyPod Guardian, ScriptForge AI, AI-Marketing Autopilot, and license guard."""

from __future__ import annotations

from pathlib import Path

import pytest

from pypod_scriptforge_autopilot.engine import (
    audit_pypod_environment,
    compile_launch_pack,
    gate_micro_cli,
    scaffold_micro_cli,
)
from pypod_scriptforge_autopilot.license_guard import check_license


def test_pypod_clean_repo_passes_with_100_score(clean_repo: Path) -> None:
    rep = audit_pypod_environment(clean_repo)
    assert rep.passed is True
    assert rep.score == 100


def test_scriptforge_gate_passes_clean_repo(clean_repo: Path) -> None:
    rep = gate_micro_cli(clean_repo)
    assert rep.passed is True
    assert rep.summary["py_typed"] is True


def test_scriptforge_scaffold_creates_valid_skeleton(tmp_path: Path) -> None:
    res = scaffold_micro_cli("demo-tool", tmp_path)
    assert res["slug"] == "demo-tool"
    assert (tmp_path / "demo-tool" / "src" / "demo_tool" / "cli.py").is_file()
    assert (tmp_path / "demo-tool" / "tests" / "unit" / "test_smoke.py").is_file()


def test_autopilot_compiles_launch_pack_from_ast_and_readme(clean_repo: Path) -> None:
    pack = compile_launch_pack(clean_repo)
    assert pack.project_name == "clean-cli"
    assert "run_check" in pack.public_symbols
    assert "verify" in pack.cli_commands
    assert "Show HN: clean-cli v1.0.0" in pack.hn_post


def test_license_guard_enforcement(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PYPOD_GATE_ENFORCE_LICENSE", "0")
    assert check_license().authorized is True

    monkeypatch.setenv("PYPOD_GATE_ENFORCE_LICENSE", "1")
    monkeypatch.delenv("PYPOD_GATE_LICENSE_KEY", raising=False)
    assert check_license().authorized is False

    monkeypatch.setenv("PYPOD_GATE_LICENSE_KEY", "pypod_gate_live_0123456789abcdef")
    assert check_license().authorized is True
