# ScriptForge Technical Specification

## Overview

`scriptforge` is a zero-dependency Python 3.11+ DevTools suite combining three deterministic pillars:

1. **PyPod Guardian** (`audit_pypod_environment`): Audits `pyproject.toml`, `requirements.txt`, `rust/Cargo.toml`, `.env*` files, and Python source files for PEP 639 classifier conflicts, unpinned dependencies, committed credentials, `subprocess` `shell=` usage, and hardcoded `/home/<user>/` or `/Users/<user>/` paths.
2. **ScriptForge AI** (`gate_micro_cli`, `scaffold_micro_cli`): Validates micro-CLI repository hygiene (required files, `SKILL.md` `< 4096` bytes, `py.typed`, `tests/**/test_*.py`) and generates deterministic zero-dependency package skeletons.
3. **AI-Marketing Autopilot** (`compile_launch_pack`): Parses `pyproject.toml`, `README.md`, and `src/**/*.py` AST (`add_parser` calls, public classes/functions) to produce release notes, Show HN copy, Dev.to outlines, and social posts.

## Module Architecture

| Module | Responsibility |
| :--- | :--- |
| `scriptforge.models` | `Severity` (`error`, `warning`, `info`), `AuditFinding`, `AuditReport`, `LaunchPack` |
| `scriptforge.engine` | `audit_pypod_environment`, `gate_micro_cli`, `scaffold_micro_cli`, `compile_launch_pack` |
| `scriptforge.cli` | `argparse` CLI (`audit-env`, `gate-cli`, `scaffold`, `compile-launch`, `healthcheck`) |
| `scriptforge.mcp_server` | Stdio JSON-RPC 2.0 MCP server (`PROTOCOL_VERSION = "2026-07-28"`, 4 MiB line guard) |
| `scriptforge.license_guard` | Open-core license check (`PYPOD_GATE_ENFORCE_LICENSE`, `PYPOD_GATE_LICENSE_KEY`, HMAC-SHA256) |

## Scoring & Exit Codes

- **PyPod Guardian**: Starts at `100`; `-25` per `error`, `-5` per `warning`, clamped to `>= 0`. Passes when `error_count == 0`.
- **ScriptForge Gate**: Starts at `100`; `-20` per `error`, `-5` per `warning`, clamped to `>= 0`. Passes when `error_count == 0`.
- **CLI Exit Codes**: `0` on pass/success, `1` on audit/gate failure or `ValueError`, `2` on invalid command dispatch.

## MCP 2026-07-28 Tools

- `pypod_audit_environment(repo_dir)`
- `scriptforge_gate_cli(repo_dir)`
- `scriptforge_scaffold_cli(slug, out_dir)`
- `autopilot_compile_launch(repo_dir)`
