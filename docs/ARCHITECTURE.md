# scriptforge — Architecture

## 1. Architectural Overview

`scriptforge` (`v1.0.2`) is a zero-runtime-dependency Python manifest auditor, micro-CLI scaffolder, and AST-driven launch-pack compiler built solely on Python 3.11+ standard library modules (`ast`, `tomllib`, `argparse`, `hmac`, `hashlib`, `json`; `dependencies = []`). It catches leaked `.env`/secret/home-path issues, **PEP 639** license/classifier conflicts, and broken CLI packaging before release, exposing a typed Python API, 5-subcommand CLI (`scriptforge`), and stdio JSON-RPC 2.0 MCP server (`scriptforge-mcp`, `PROTOCOL_VERSION = "2026-07-28"` with a 4 MiB line guard).

## 2. Processing Pipeline Diagram

```text
+-----------------------------------------------------------------------------+
|                       scriptforge (Python 3.11+ stdlib)                     |
|                                                                             |
|  Target Repo Path (pyproject.toml, README.md, src/, .env)                   |
|                                     |                                       |
|                                     v                                       |
|  [license_guard.py]  Optional HMAC-SHA256 enterprise license check          |
|                      (`PYPOD_GATE_ENFORCE_LICENSE`)                         |
|  [models.py]         Typed immutable dataclasses                            |
|                      (AuditReport, AuditFinding, LaunchPack, Severity)      |
|                                     |                                       |
|         +-------------------+-------+-------+-------------------+           |
|         v                   v               v                   v           |
|  [engine.py]         [engine.py]     [engine.py]         [engine.py]        |
|  audit_pypod_        gate_micro_     scaffold_micro_     compile_launch_    |
|  environment()       cli()           cli()               pack()             |
|  - PEP 639 checks    - CLI quality   - zero-dep src/     - AST subcommands  |
|  - unpinned deps       gate            layout skeleton   - README/TOML      |
|  - .env/secret/path                                        facts (no LLM)   |
|         |                   |               |                   |           |
|         +-------------------+-------+-------+-------------------+           |
|                                     v                                       |
|  [cli.py]  audit-env | gate-cli | scaffold |             [mcp_server.py]    |
|            compile-launch | healthcheck                   2026-07-28 (4MiB) |
+-----------------------------------------------------------------------------+
```

## 3. Source Module Map (`src/scriptforge/`)

| Module | Primary Responsibility | Key Contracts / Guarantees |
| :--- | :--- | :--- |
| `engine.py` | `audit_pypod_environment`, `gate_micro_cli`, `scaffold_micro_cli`, `compile_launch_pack` | Pure stdlib static analysis & AST extraction |
| `models.py` | Immutable dataclasses (`AuditReport`, `AuditFinding`, `LaunchPack`, `Severity`) | JSON-serializable structured schemas |
| `cli.py` | CLI entrypoint (`scriptforge`) | `audit-env`, `gate-cli`, `scaffold`, `compile-launch`, `healthcheck` |
| `mcp_server.py` | Stdio JSON-RPC 2.0 MCP server (`scriptforge-mcp`) | `PROTOCOL_VERSION = "2026-07-28"`, 4 MiB line guard |
| `license_guard.py` | Optional HMAC-SHA256 license check | Controlled by `PYPOD_GATE_ENFORCE_LICENSE` |

## 4. Core Capabilities

1. **Environment & Manifest Audit (`audit_pypod_environment`)**: Scans `pyproject.toml`, `.env`, and Python files for PEP 639 classifier conflicts, unpinned dependencies, leaked secrets, hardcoded home paths, and unsafe subprocess usage.
2. **Micro-CLI Quality Gate (`gate_micro_cli`)**: Enforces deterministic packaging hygiene checks prior to release.
3. **Micro-CLI Scaffolder (`scaffold_micro_cli`)**: Generates a clean, opinionated zero-dependency `src/`-layout micro-CLI skeleton.
4. **AST Launch Pack Compiler (`compile_launch_pack`)**: Extracts release facts directly from `pyproject.toml`, `README.md`, and Python AST—zero external LLM calls.

## 5. Core Design Invariants

1. **Zero Runtime Dependencies**: `pyproject.toml` declares `dependencies = []` — runs purely on Python 3.11+ stdlib.
2. **Bounded MCP Framing**: `mcp_server.py` enforces a 4 MiB line guard on stdio JSON-RPC 2.0 input.
3. **Deterministic AST Facts**: `compile_launch_pack` never hallucinates CLI subcommands because it reads the real AST.
4. **Strict Typing & Security Linting**: Configured with `mypy --strict` and `ruff` (`E`, `F`, `W`, `I`, `UP`, `B`, `SIM`, `S`).

## 6. AIAG-VDA FMEA (Failure Mode and Effects Analysis)

| ID | Failure Mode | Potential Effect | S | O | D | RPN | Mitigation & Control |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| F1 | `.env` or secret token committed | Credential exposure on release | 10 | 3 | 1 | 30 | `audit_pypod_environment` flags secrets before publish |
| F2 | PEP 639 classifier conflict | PyPI build/upload rejection | 7 | 3 | 1 | 21 | Manifest check in `engine.py` |
| F3 | Hardcoded local home path leaked | Non-portable package & privacy leak | 6 | 3 | 1 | 18 | Path scan in `audit_pypod_environment` |
| F4 | Oversized MCP stdio JSON-RPC line | Memory spike on agent host | 6 | 2 | 1 | 12 | 4 MiB line guard in `mcp_server.py` |
| F5 | Drifted launch notes vs CLI flags | Broken release announcements | 5 | 4 | 1 | 20 | `compile_launch_pack` reads Python AST directly |
| F6 | Non-Python/JS repo scanned | Shallow ecosystem coverage | 4 | 2 | 2 | 16 | Explicit non-goal under `When NOT to Use` |

## 7. CLI & MCP Integration Surface

- **CLI Commands**: `audit-env . --json`, `gate-cli . --json`, `scaffold my-tool --out <dir> --json`, `compile-launch . --json`, `healthcheck --json`.
- **MCP Tools (`scriptforge-mcp`)**: `pypod_audit_environment`, `scriptforge_gate_cli`, `scriptforge_scaffold_cli`, `autopilot_compile_launch`.

## 8. Verification & Quality Gates

- **Test Suite**: `pytest -v --strict-markers`
- **Lint & Security**: `ruff check` (`E`, `F`, `W`, `I`, `UP`, `B`, `SIM`, `S`)
- **Strict Typing**: `mypy --strict` (`disallow_untyped_defs = true`)
- **Runnable Example**: `python examples/quickstart.py`
- **Related Docs**: `docs/spec.md`, `docs/COMPETITIVE_RESEARCH.md`

## 9. Scope Boundaries

`scriptforge` is **not** a dynamic runtime vulnerability scanner, **not** a multi-language JS/Go SAST suite, **not** a Jinja workspace template generator, and **not** an LLM marketing-copy writer.

## 10. Operational Notes

- Run `scriptforge audit-env . --json` and `scriptforge gate-cli . --json` as pre-release CI checks.
- See `LICENSE` and `LICENSE-COMMERCIAL.md` for Apache-2.0 + Community Seed terms.

## 11. Glossary

- **PEP 639**: Python packaging standard for SPDX license expressions and license-file metadata.
- **AST**: Abstract Syntax Tree inspected by `compile_launch_pack` via stdlib `ast`.
- **Micro-CLI**: Small, self-contained command-line package using the standard `src/` layout.

*Verified for `scriptforge` `v1.0.2` (`Apache-2.0` + Community Seed).*

## 12. Related Specifications

- Technical specification: `docs/spec.md`
- Competitive comparison: `docs/COMPETITIVE_RESEARCH.md`
- Example walkthrough: `examples/quickstart.py`
- License terms: `LICENSE` and `LICENSE-COMMERCIAL.md`

## 13. Security Notes

- Keep `PYPOD_GATE_ENFORCE_LICENSE` enabled in regulated/enterprise deployments where HMAC-SHA256 verification is required.
- MCP stdio input is capped at 4 MiB per line to prevent unbounded memory consumption.
