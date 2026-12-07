"""Shared fixtures for pypod-scriptforge-autopilot test suite."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture
def clean_repo(tmp_path: Path) -> Path:
    """Create a clean compliant Python micro-CLI repository in tmp_path."""
    repo = tmp_path / "clean-cli"
    (repo / "src" / "clean_cli").mkdir(parents=True)
    (repo / "tests" / "unit").mkdir(parents=True)
    (repo / "pyproject.toml").write_text(
        '[project]\nname = "clean-cli"\nversion = "1.0.0"\n'
        'description = "Clean sample CLI"\nlicense = "Apache-2.0"\n'
        'requires-python = ">=3.11"\ndependencies = []\n'
        'classifiers = ["Programming Language :: Python :: 3.11"]\n',
        encoding="utf-8",
    )
    (repo / "LICENSE").write_text("Apache-2.0\n", encoding="utf-8")
    (repo / "NOTICE").write_text("Notice\n", encoding="utf-8")
    (repo / "README.md").write_text("# clean-cli\n\nClean sample CLI.\n", encoding="utf-8")
    (repo / "SKILL.md").write_text("---\nname: clean-cli\n---\n# Clean CLI\n", encoding="utf-8")
    (repo / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
    (repo / "src" / "clean_cli" / "py.typed").write_text("", encoding="utf-8")
    (repo / "src" / "clean_cli" / "cli.py").write_text(
        'import argparse\ndef run_check() -> bool:\n    return True\n'
        'def main() -> int:\n    p = argparse.ArgumentParser()\n'
        '    sub = p.add_subparsers()\n    sub.add_parser("verify")\n    return 0\n',
        encoding="utf-8",
    )
    (repo / "tests" / "unit" / "test_clean.py").write_text(
        "def test_ok() -> None:\n    assert True\n",
        encoding="utf-8",
    )
    return repo
