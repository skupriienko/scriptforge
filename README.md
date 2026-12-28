# ScriptForge

Catch leaked secrets, PEP 639 classifier conflicts, and broken micro-CLI packaging before release—without installing a single runtime dependency.

[![Version](https://img.shields.io/badge/version-1.0.1-0ea5e9.svg)](CHANGELOG.md) [![CI](https://github.com/skupriienko/scriptforge/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/scriptforge/actions/workflows/ci.yml) [![Python 3.11+](https://img.shields.io/badge/python-3.11+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/) [![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-2ea44f.svg)](pyproject.toml) [![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-6f42c1.svg)](https://modelcontextprotocol.io/) [![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-ff69b4.svg)](https://skupriienko.github.io/#ai-lab)

## The Problem
Shipping small Python CLI tools repeatedly breaks on the same three issues: accidental `.env` or token leaks, conflicting `pyproject.toml` metadata, and launch notes that drift from the actual CLI subcommands. `scriptforge` solves all three with deterministic static analysis, a strict package quality gate, and an AST-driven launch pack compiler.

## Installation

```bash
pip install "git+https://github.com/skupriienko/scriptforge.git"
```

## Quickstart

Run the end-to-end example from the repository root:

```bash
python examples/quickstart.py
```

Or invoke the CLI directly:

```bash
scriptforge audit-env . --json
scriptforge gate-cli . --json
scriptforge scaffold my-tool --out /tmp/out --json
scriptforge compile-launch . --json
scriptforge healthcheck --json
```

Python API:

```python
from pathlib import Path
from scriptforge import (
    audit_pypod_environment,
    compile_launch_pack,
    gate_micro_cli,
    scaffold_micro_cli,
)

repo = Path(".")
env_report = audit_pypod_environment(repo)
gate_report = gate_micro_cli(repo)
pack = compile_launch_pack(repo)
```

## MCP Server Configuration

`scriptforge` includes a zero-dependency stdio JSON-RPC 2.0 MCP server (`2026-07-28`) exposing `pypod_audit_environment`, `scriptforge_gate_cli`, `scriptforge_scaffold_cli`, and `autopilot_compile_launch`:

```json
{
  "mcpServers": {
    "scriptforge": {
      "command": "scriptforge-mcp",
      "args": []
    }
  }
}
```

## Technical Architecture & Specialist Reference

`scriptforge` runs entirely on the Python 3.11+ standard library (`ast`, `tomllib`, `argparse`, `hmac`, `hashlib`, `json`) with a 4 MiB line guard on MCP stdio input.

| Module | Responsibility |
| :--- | :--- |
| `engine.py` | `audit_pypod_environment` (PEP 639, unpinned deps, `.env`/secret/home-path/subprocess checks), `gate_micro_cli`, `scaffold_micro_cli`, `compile_launch_pack` |
| `models.py` | Typed immutable dataclasses (`AuditReport`, `AuditFinding`, `LaunchPack`, `Severity`) |
| `cli.py` | CLI entrypoint (`audit-env`, `gate-cli`, `scaffold`, `compile-launch`, `healthcheck`) |
| `mcp_server.py` | Stdio JSON-RPC 2.0 MCP server (`PROTOCOL_VERSION = "2026-07-28"`) |
| `license_guard.py` | Optional HMAC-SHA256 enterprise license check (`PYPOD_GATE_ENFORCE_LICENSE`) |

See [docs/spec.md](docs/spec.md) for scoring rules and exit codes.

## Competitive Comparison Matrix

| Capability | `scriptforge` | ShellCheck | `shfmt` | `just` / `Task` | Earthly / Dagger |
| :--- | :--- | :--- | :--- | :--- | :--- |
| PEP 639 & manifest secret audit | Built-in (`engine.py`) | No | No | No | No |
| Micro-CLI scaffolder (`src/` layout) | Built-in | No | No | No | No |
| AST-driven launch pack compiler | Built-in | No | No | No | No |
| Shell script linting / formatting | No (Python/Rust focus) | ShellCheck | `shfmt` | No | No |
| Containerized task execution | No | No | No | Host shell | Containers |
| Runtime dependencies | `0` (pure stdlib) | Haskell binary | Go binary | Rust / Go | Docker engine |
| Stdio MCP server | Built-in (`scriptforge-mcp`) | None | None | None | None |

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/COMPETITIVE_RESEARCH.md](docs/COMPETITIVE_RESEARCH.md) for full profiles and verified citations.

## When NOT to Use

- **Dynamic runtime vulnerability scanning or SAST across non-Python/Rust ecosystems:** `scriptforge` performs fast, deterministic static checks on Python/Rust manifests and Python files; use dedicated SAST/SCA scanners for compiled binaries or JS/Go monorepos.
- **Complex multi-package workspaces or custom Jinja templates:** `scaffold` generates a minimal, opinionated zero-dependency `src/`-layout micro-CLI skeleton, not a full framework boilerplate.
- **LLM-authored marketing copy:** `compile-launch` extracts deterministic facts from `pyproject.toml`, `README.md`, and Python AST; it does not call external LLMs.

## License

Licensed under **Apache-2.0** (see [LICENSE](LICENSE)).

- **Community Seed Tier:** Free for individuals, open-source projects, and organizations with `<200 employees` and `<$10M` annual revenue.
- **Commercial & Enterprise SLA:** Organizations exceeding those thresholds or requiring priority support, custom integrations, or compliance SLAs should review [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md).

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/
