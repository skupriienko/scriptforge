"""Quickstart example for scriptforge: audit, scaffold, gate, and compile launch packs."""

from __future__ import annotations

import tempfile
from pathlib import Path

from scriptforge import (
    audit_pypod_environment,
    compile_launch_pack,
    gate_micro_cli,
    scaffold_micro_cli,
)


def main() -> None:
    repo_dir = Path(__file__).resolve().parent.parent

    # 1. PyPod Guardian: audit Python/Rust manifests & environment security
    env_report = audit_pypod_environment(repo_dir)
    assert env_report.passed, f"Environment audit failed: {env_report.findings}"  # noqa: S101
    print(f"[audit-env] passed={env_report.passed} score={env_report.score}")

    # 2. ScriptForge AI: run micro-CLI package quality gate
    gate_report = gate_micro_cli(repo_dir)
    assert gate_report.passed, f"Quality gate failed: {gate_report.findings}"  # noqa: S101
    print(f"[gate-cli]  passed={gate_report.passed} score={gate_report.score}")

    # 3. ScriptForge AI: scaffold a zero-dependency micro-CLI skeleton
    with tempfile.TemporaryDirectory() as tmp:
        scaffold_result = scaffold_micro_cli("demo-tool", Path(tmp))
        assert scaffold_result["files_created"] == 7  # noqa: S101
        assert (Path(scaffold_result["path"]) / "pyproject.toml").is_file()  # noqa: S101
        print(f"[scaffold]  slug={scaffold_result['slug']} files={scaffold_result['files_created']}")

    # 4. AI-Marketing Autopilot: compile deterministic launch pack from README + AST
    pack = compile_launch_pack(repo_dir)
    assert pack.project_name == "scriptforge"  # noqa: S101
    assert "audit-env" in pack.cli_commands  # noqa: S101
    print(f"[launch]    project={pack.project_name} v{pack.version} commands={pack.cli_commands}")


if __name__ == "__main__":
    main()
