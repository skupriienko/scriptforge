"""Core engine for PyPod Guardian, ScriptForge AI, and AI-Marketing Autopilot."""

from __future__ import annotations

import ast
import re
import tomllib
from pathlib import Path
from typing import Any

from pypod_scriptforge_autopilot.models import AuditFinding, AuditReport, LaunchPack, Severity

_SKIP_DIRS = frozenset(
    {
        ".git",
        "__pycache__",
        ".venv",
        ".mypy_cache",
        ".pytest_cache",
        ".ruff_cache",
        "dist",
        "build",
        "target",
    }
)

_SHELL_KWARG_RE = re.compile(r"\bshell\s*=")
_ABS_HOME_RE = re.compile(r"/(home|Users)/[A-Za-z0-9._-]+/")
_SECRET_LINE_RE = re.compile(r"(?i)\b(AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{16,})\b")
_SLUG_RE = re.compile(r"^[a-z][a-z0-9-]{1,48}[a-z0-9]$")


def _iter_repo_files(root: Path) -> list[Path]:
    out: list[Path] = []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        if any(part in _SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        out.append(p)
    out.sort(key=lambda x: x.relative_to(root).as_posix())
    return out


def audit_pypod_environment(repo_dir: Path) -> AuditReport:
    """PyPod Guardian: audit Python/Rust manifests, PEP 639, and env security."""
    if not repo_dir.is_dir():
        return AuditReport(
            passed=False,
            score=0,
            pillar="pypod-guardian",
            findings=[
                AuditFinding(
                    code="PYPOD_DIR_NOT_FOUND",
                    severity=Severity.ERROR,
                    message=f"Repository directory does not exist: {repo_dir}",
                    pillar="pypod-guardian",
                )
            ],
        )

    findings: list[AuditFinding] = []
    pyproject_path = repo_dir / "pyproject.toml"
    cargo_path = repo_dir / "rust" / "Cargo.toml"
    reqs_path = repo_dir / "requirements.txt"

    deps_count = 0
    if not pyproject_path.is_file():
        findings.append(
            AuditFinding(
                code="PYPOD_MISSING_PYPROJECT",
                severity=Severity.ERROR,
                message="Missing pyproject.toml.",
                pillar="pypod-guardian",
                file_path="pyproject.toml",
            )
        )
    else:
        try:
            data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
        except tomllib.TOMLDecodeError as exc:
            findings.append(
                AuditFinding(
                    code="PYPOD_INVALID_TOML",
                    severity=Severity.ERROR,
                    message=f"Invalid pyproject.toml: {exc}",
                    pillar="pypod-guardian",
                    file_path="pyproject.toml",
                )
            )
            data = {}

        proj = dict(data.get("project") or {})
        lic = proj.get("license")
        classifiers = [str(c) for c in (proj.get("classifiers") or [])]
        if isinstance(lic, str) and any(c.startswith("License ::") for c in classifiers):
            findings.append(
                AuditFinding(
                    code="PYPOD_PEP639_CLASSIFIER_CONFLICT",
                    severity=Severity.ERROR,
                    message="PEP 639 conflict: omit 'License :: ...' classifier when license is an SPDX string.",
                    pillar="pypod-guardian",
                    file_path="pyproject.toml",
                )
            )

        deps = [str(d) for d in (proj.get("dependencies") or [])]
        deps_count = len(deps)
        for dep in deps:
            if "*" in dep or ">=" not in dep and "==" not in dep and "~=" not in dep:
                findings.append(
                    AuditFinding(
                        code="PYPOD_UNPINNED_DEPENDENCY",
                        severity=Severity.WARNING,
                        message=f"Unpinned runtime dependency '{dep}' in pyproject.toml.",
                        pillar="pypod-guardian",
                        file_path="pyproject.toml",
                    )
                )

    if reqs_path.is_file():
        for line in reqs_path.read_text(encoding="utf-8", errors="replace").splitlines():
            s = line.strip()
            if s and not s.startswith("#") and "==" not in s:
                findings.append(
                    AuditFinding(
                        code="PYPOD_UNPINNED_REQUIREMENT",
                        severity=Severity.WARNING,
                        message=f"requirements.txt entry '{s}' is not exact-pinned (==).",
                        pillar="pypod-guardian",
                        file_path="requirements.txt",
                    )
                )

    if cargo_path.is_file():
        cargo_text = cargo_path.read_text(encoding="utf-8", errors="replace")
        if "Cargo.lock" not in [p.name for p in (repo_dir / "rust").iterdir()]:
            findings.append(
                AuditFinding(
                    code="PYPOD_MISSING_CARGO_LOCK",
                    severity=Severity.WARNING,
                    message="rust/Cargo.toml present without rust/Cargo.lock.",
                    pillar="pypod-guardian",
                    file_path="rust/Cargo.lock",
                )
            )
        _ = cargo_text

    # Scan for .env files and secret leaks / shell injection / absolute home paths
    for fpath in _iter_repo_files(repo_dir):
        rel = fpath.relative_to(repo_dir).as_posix()
        if fpath.name == ".env" or fpath.name.startswith(".env."):
            findings.append(
                AuditFinding(
                    code="PYPOD_COMMITTED_DOTENV",
                    severity=Severity.ERROR,
                    message=f"Committed environment file '{rel}' risks credential leakage.",
                    pillar="pypod-guardian",
                    file_path=rel,
                )
            )
            continue
        if fpath.suffix.lower() in (".py", ".toml", ".md", ".txt", ".json", ".yaml", ".yml"):
            content = fpath.read_text(encoding="utf-8", errors="replace")
            if _SECRET_LINE_RE.search(content):
                findings.append(
                    AuditFinding(
                        code="PYPOD_SECRET_DETECTED",
                        severity=Severity.ERROR,
                        message=f"Potential hardcoded API token/key detected in '{rel}'.",
                        pillar="pypod-guardian",
                        file_path=rel,
                    )
                )
            if fpath.suffix == ".py":
                if _SHELL_KWARG_RE.search(content):
                    findings.append(
                        AuditFinding(
                            code="PYPOD_SUBPROCESS_SHELL_KWARG",
                            severity=Severity.ERROR,
                            message=f"Forbidden subprocess shell keyword argument found in '{rel}'.",
                            pillar="pypod-guardian",
                            file_path=rel,
                        )
                    )
                if _ABS_HOME_RE.search(content):
                    findings.append(
                        AuditFinding(
                            code="PYPOD_HARDCODED_HOME_PATH",
                            severity=Severity.ERROR,
                            message=f"Hardcoded user home directory path found in '{rel}'.",
                            pillar="pypod-guardian",
                            file_path=rel,
                        )
                    )

    errors = sum(1 for f in findings if f.severity == Severity.ERROR)
    warnings = sum(1 for f in findings if f.severity == Severity.WARNING)
    score = max(0, 100 - errors * 25 - warnings * 5)
    return AuditReport(
        passed=errors == 0,
        score=score,
        pillar="pypod-guardian",
        summary={"dependencies_count": deps_count, "has_cargo": cargo_path.is_file()},
        findings=findings,
    )


def gate_micro_cli(repo_dir: Path) -> AuditReport:
    """ScriptForge AI: validate micro-CLI package structure, entrypoints, SKILL.md, and tests."""
    if not repo_dir.is_dir():
        return AuditReport(
            passed=False,
            score=0,
            pillar="scriptforge-ai",
            findings=[
                AuditFinding(
                    code="SF_DIR_NOT_FOUND",
                    severity=Severity.ERROR,
                    message=f"Repository directory does not exist: {repo_dir}",
                    pillar="scriptforge-ai",
                )
            ],
        )

    findings: list[AuditFinding] = []
    for req_file in ("pyproject.toml", "LICENSE", "NOTICE", "README.md", "SKILL.md", ".gitignore"):
        if not (repo_dir / req_file).is_file():
            findings.append(
                AuditFinding(
                    code="SF_MISSING_REQUIRED_FILE",
                    severity=Severity.ERROR,
                    message=f"Missing required repository file '{req_file}'.",
                    pillar="scriptforge-ai",
                    file_path=req_file,
                )
            )

    skill_path = repo_dir / "SKILL.md"
    if skill_path.is_file() and skill_path.stat().st_size >= 4096:
        findings.append(
            AuditFinding(
                code="SF_SKILL_TOO_LARGE",
                severity=Severity.ERROR,
                message=f"SKILL.md is {skill_path.stat().st_size} bytes (must be < 4096 bytes).",
                pillar="scriptforge-ai",
                file_path="SKILL.md",
            )
        )

    src_dir = repo_dir / "src"
    py_typed_found = any(src_dir.rglob("py.typed")) if src_dir.is_dir() else False
    if not py_typed_found:
        findings.append(
            AuditFinding(
                code="SF_MISSING_PY_TYPED",
                severity=Severity.WARNING,
                message="Missing py.typed marker in src/ package.",
                pillar="scriptforge-ai",
            )
        )

    tests_dir = repo_dir / "tests"
    test_files = list(tests_dir.rglob("test_*.py")) if tests_dir.is_dir() else []
    if not test_files:
        findings.append(
            AuditFinding(
                code="SF_NO_TESTS",
                severity=Severity.ERROR,
                message="No test_*.py files found under tests/.",
                pillar="scriptforge-ai",
            )
        )

    pypod_rep = audit_pypod_environment(repo_dir)
    findings.extend(pypod_rep.findings)

    errors = sum(1 for f in findings if f.severity == Severity.ERROR)
    warnings = sum(1 for f in findings if f.severity == Severity.WARNING)
    score = max(0, 100 - errors * 20 - warnings * 5)
    return AuditReport(
        passed=errors == 0,
        score=score,
        pillar="scriptforge-ai",
        summary={"test_file_count": len(test_files), "py_typed": py_typed_found},
        findings=findings,
    )


def scaffold_micro_cli(slug: str, out_dir: Path) -> dict[str, Any]:
    """ScriptForge AI: generate a clean zero-dependency micro-CLI skeleton."""
    if not _SLUG_RE.match(slug):
        raise ValueError(f"Invalid slug '{slug}': expected lowercase kebab-case [a-z0-9-].")

    pkg = slug.replace("-", "_")
    target = out_dir / slug
    (target / "src" / pkg).mkdir(parents=True, exist_ok=True)
    (target / "tests" / "unit").mkdir(parents=True, exist_ok=True)

    pyproject = (
        '[build-system]\nrequires = ["setuptools>=61.0"]\nbuild-backend = "setuptools.build_meta"\n\n'
        f'[project]\nname = "{slug}"\nversion = "0.1.0"\n'
        f'description = "Zero-dependency CLI {slug}"\nreadme = "README.md"\n'
        'license = "Apache-2.0"\nrequires-python = ">=3.11"\ndependencies = []\n\n'
        f'[project.scripts]\n{slug} = "{pkg}.cli:main"\n'
    )
    (target / "pyproject.toml").write_text(pyproject, encoding="utf-8")
    (target / "README.md").write_text(f"# {slug}\n\nZero-dependency CLI.\n", encoding="utf-8")
    (target / "src" / pkg / "__init__.py").write_text('"""Package root."""\n__version__ = "0.1.0"\n', encoding="utf-8")
    (target / "src" / pkg / "py.typed").write_text("", encoding="utf-8")
    (target / "src" / pkg / "cli.py").write_text(
        '"""CLI entry point."""\n\nfrom __future__ import annotations\n\n'
        "def main(argv: list[str] | None = None) -> int:\n    _ = argv\n    return 0\n",
        encoding="utf-8",
    )
    (target / "tests" / "unit" / "test_smoke.py").write_text(
        f'"""Smoke test."""\n\nfrom {pkg}.cli import main\n\n\ndef test_main_returns_zero() -> None:\n'
        "    assert main([]) == 0\n",
        encoding="utf-8",
    )
    return {"slug": slug, "package": pkg, "path": str(target), "files_created": 7}


def compile_launch_pack(repo_dir: Path) -> LaunchPack:
    """AI-Marketing Autopilot: compile deterministic release notes & launch pack from README + AST."""
    if not repo_dir.is_dir():
        raise ValueError(f"Repository directory does not exist: {repo_dir}")

    project_name = repo_dir.name
    version = "1.0.0"
    tagline = f"Zero-dependency Python tool: {project_name}"

    pyproject_path = repo_dir / "pyproject.toml"
    if pyproject_path.is_file():
        data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
        proj = dict(data.get("project") or {})
        project_name = str(proj.get("name", project_name))
        version = str(proj.get("version", version))
        tagline = str(proj.get("description", tagline))

    public_symbols: list[str] = []
    cli_commands: list[str] = []

    src_dir = repo_dir / "src"
    if src_dir.is_dir():
        for py_file in sorted(src_dir.rglob("*.py")):
            if "__pycache__" in py_file.parts:
                continue
            try:
                tree = ast.parse(py_file.read_text(encoding="utf-8", errors="replace"))
            except SyntaxError:
                continue
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not node.name.startswith("_"):
                    public_symbols.append(node.name)
            for walk_node in ast.walk(tree):
                if (
                    isinstance(walk_node, ast.Call)
                    and isinstance(walk_node.func, ast.Attribute)
                    and walk_node.func.attr == "add_parser"
                    and walk_node.args
                    and isinstance(walk_node.args[0], ast.Constant)
                    and isinstance(walk_node.args[0].value, str)
                ):
                    cli_commands.append(walk_node.args[0].value)

    public_symbols = sorted(set(public_symbols))
    cli_commands = sorted(set(cli_commands))

    readme_path = repo_dir / "README.md"
    if readme_path.is_file() and tagline.startswith("Zero-dependency Python tool:"):
        for line in readme_path.read_text(encoding="utf-8", errors="replace").splitlines():
            s = line.strip()
            if s and not s.startswith("#") and not s.startswith("```"):
                tagline = s
                break

    release_notes_md = (
        f"## {project_name} v{version}\n\n"
        f"{tagline}\n\n"
        f"- **Public APIs ({len(public_symbols)})**: {', '.join(public_symbols[:10]) or 'N/A'}\n"
        f"- **CLI Commands ({len(cli_commands)})**: {', '.join(cli_commands) or 'N/A'}\n"
    )
    hn_post = (
        f"Show HN: {project_name} v{version} - {tagline}\n\n"
        f"Built with Python >=3.11 stdlib (zero runtime dependencies). "
        f"CLI subcommands: {', '.join(cli_commands) or 'default'}."
    )
    devto_outline_md = (
        f"# Introducing {project_name} v{version}\n\n"
        f"## Why Zero Dependencies Matter\n{tagline}\n\n"
        f"## Key Commands\n" + "\n".join(f"- `{project_name} {cmd}`" for cmd in cli_commands)
    )
    social_post = (
        f"Shipped {project_name} v{version}! {tagline} "
        f"Zero third-party runtime deps, typed Python 3.11+, CLI + MCP ready."
    )

    return LaunchPack(
        project_name=project_name,
        version=version,
        tagline=tagline,
        public_symbols=public_symbols,
        cli_commands=cli_commands,
        release_notes_md=release_notes_md,
        hn_post=hn_post,
        devto_outline_md=devto_outline_md,
        social_post=social_post,
    )
