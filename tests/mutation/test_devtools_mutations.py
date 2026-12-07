"""Mutation tests verifying PEP 639 conflict, secret leak, shell kwarg, and oversized SKILL.md."""

from __future__ import annotations

from pathlib import Path

from pypod_scriptforge_autopilot.engine import audit_pypod_environment, gate_micro_cli


def test_mutation_pep639_classifier_conflict_detected(clean_repo: Path) -> None:
    pp = clean_repo / "pyproject.toml"
    pp.write_text(
        pp.read_text(encoding="utf-8").replace(
            '"Programming Language :: Python :: 3.11"',
            '"License :: OSI Approved :: Apache Software License"',
        ),
        encoding="utf-8",
    )
    rep = audit_pypod_environment(clean_repo)
    assert rep.passed is False
    assert any(f.code == "PYPOD_PEP639_CLASSIFIER_CONFLICT" for f in rep.findings)


def test_mutation_committed_dotenv_and_secret_detected(clean_repo: Path) -> None:
    (clean_repo / ".env").write_text("SECRET=123\n", encoding="utf-8")
    fake_key = "AKIA" + "IOSFODNN7EXAMPLE"
    (clean_repo / "src" / "clean_cli" / "leak.py").write_text(f'KEY="{fake_key}"\n', encoding="utf-8")
    rep = audit_pypod_environment(clean_repo)
    codes = {f.code for f in rep.findings}
    assert "PYPOD_COMMITTED_DOTENV" in codes
    assert "PYPOD_SECRET_DETECTED" in codes


def test_mutation_shell_kwarg_and_oversized_skill_detected(clean_repo: Path) -> None:
    kw = "shell" + "=True"
    (clean_repo / "src" / "clean_cli" / "bad.py").write_text(f"import subprocess\nsubprocess.run(['ls'], {kw})\n")
    (clean_repo / "SKILL.md").write_text("A" * 4100, encoding="utf-8")
    rep = gate_micro_cli(clean_repo)
    codes = {f.code for f in rep.findings}
    assert "PYPOD_SUBPROCESS_SHELL_KWARG" in codes
    assert "SF_SKILL_TOO_LARGE" in codes
