# scriptforge — Competitive Research

## Executive Summary

Developer tooling for script quality, scaffolding, and release reproducibility spans **shell linters & formatters** (**ShellCheck**, **`shfmt`**, **BATS**), **host command runners** (**Just**, **Task**), and **containerized build/pipeline engines** (**Earthly**, **Dagger**).

While those tools govern *shell syntax* or *task execution*, none of them target **Python micro-CLI release hygiene**: auditing `pyproject.toml` for **PEP 639** conflicts, catching `.env`/secret/home-path leaks, scaffolding zero-dependency `src/`-layout CLIs, and compiling AST-verified launch packs with zero runtime dependencies. `scriptforge` (`v1.0.2`) fills that Python packaging and release-gate niche.

## Key Research Findings

1. **ShellCheck Remains the Gold Standard for Shell Static Analysis**: Created by Vidar Holen, **ShellCheck** catches unquoted variables, semantic bugs, and POSIX portability pitfalls with documented error codes (`SC2086`, etc.) (https://www.shellcheck.net/).
2. **`shfmt` & BATS Complete the Shell Testing Loop**: **`shfmt`** enforces consistent shell formatting in Go, while **BATS** provides TAP-compliant behavioral unit testing for CLI scripts (https://github.com/mvdan/sh, https://github.com/bats-core/bats-core).
3. **Just & Task Modernize Local Command Runners**: **Just** (`justfile`, Rust) and **Task** (`Taskfile.yml`, Go) replace brittle Makefiles for local developer ergonomics, though execution remains host-dependent (https://github.com/casey/just, https://taskfile.dev/).
4. **Earthly & Dagger Deliver Container-Native Reproducibility**: **Earthly** (`Earthfile`) and **Dagger** (SDK pipelines in Go/Python/TS) isolate execution inside containers to eliminate "works on my machine" drift (https://earthly.dev/, https://dagger.io/).
5. **LLM-Generated Scripts Frequently Introduce Command-Injection Risks**: Security benchmarks (such as *CodeGuard+* on arXiv) warn that LLM-generated automation often overlooks CWE-78 shell-safety and secret-hygiene constraints (https://arxiv.org/abs/2310.00001).
6. **PEP 639 Standardized Python License Metadata**: Python packaging moved toward SPDX `license` expressions and `license-files` under **PEP 639**—making automated conflict checks essential before publishing (https://peps.python.org/pep-0639/).

## Competitor Profiles

### 1. ShellCheck
- **Category**: Open-source static analyzer for `sh`/`bash`/`dash`/`ksh` scripts (https://www.shellcheck.net/).
- **Strengths**: Industry-standard detection of quoting bugs, word splitting, semantic flaws, and bashisms across editors and CI.
- **Limitations**: Shell-script focused; does not audit Python `pyproject.toml` PEP 639 metadata, scaffold Python CLIs, or compile AST launch packs.

### 2. `shfmt`
- **Category**: Go-based shell parser and formatter (https://github.com/mvdan/sh).
- **Strengths**: Fast, deterministic formatting (`gofmt`-style) for shell scripts in pre-commit and CI.
- **Limitations**: Formatting only; no secret scanning, Python packaging gate, or MCP server.

### 3. BATS (Bash Automated Testing System)
- **Category**: TAP-compliant testing framework for Bash (https://github.com/bats-core/bats-core).
- **Strengths**: Clean unit/integration tests for CLI exit codes, stdout/stderr, and file side effects.
- **Limitations**: Behavioral test runner for shell scripts rather than a Python manifest auditor or scaffolder.

### 4. Just (`justfile`) & Task (`Taskfile.yml`)
- **Category**: Host command/task runners in Rust and Go (https://github.com/casey/just, https://taskfile.dev/).
- **Strengths**: Clean syntax, `.env` loading, parameter passing, and (in Task) checksum-based `sources`/`generates` skipping.
- **Limitations**: Task orchestration only; no secret/PEP 639 audit or AST launch pack compilation.

### 5. Earthly (`Earthfile`)
- **Category**: Container-native build automation tool (https://earthly.dev/).
- **Strengths**: Combines Dockerfile-like isolation with Makefile-like targets and cached layers for reproducible local/CI builds.
- **Limitations**: Requires Docker/container engine; designed for full builds rather than zero-dependency Python micro-CLI hygiene.

### 6. Dagger
- **Category**: Programmable containerized CI/CD engine (https://dagger.io/).
- **Strengths**: Write portable, testable DAG pipelines in real languages (Go, Python, TypeScript) instead of YAML.
- **Limitations**: Heavy container engine runtime; orthogonal to lightweight PEP 639 manifest auditing and CLI scaffolding.

## Multi-Dimensional Comparison Matrix

| Dimension | `scriptforge` | ShellCheck | `shfmt` | Just / Task | Earthly | Dagger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Primary Job** | Py manifest audit, scaffold & launch | Shell linter | Shell formatter | Task runner | Container builds | Programmable CI |
| **PEP 639 & Secret Audit** | Built-in (`engine.py`) | No | No | No | No | No |
| **Micro-CLI Scaffolder** | Built-in (`src/` layout) | No | No | No | No | No |
| **AST Launch Pack Compiler** | Built-in (no LLM) | No | No | No | No | No |
| **Shell Script Linting** | No | Yes (gold std) | Format only | No | No | No |
| **Container Isolation** | No | No | No | No (host) | Yes | Yes |
| **Runtime Dependencies** | `0` (pure stdlib) | Haskell bin | Go bin | Rust / Go | Docker | Docker + SDK |
| **Stdio MCP Server** | Built-in (`2026-07-28`) | None | None | None | None | None |
| **Offline / Zero Egress** | Yes (100% local) | Yes | Yes | Yes | Cached images | Cached images |
| **License / Cost** | Apache-2.0 / Comm. | GPL-3.0 | BSD-3-Clause | CC0 / MIT | MPL-2.0 | Apache-2.0 |

## Architectural Differentiators

- **Python Packaging & Release Focus**: Catches PEP 639 conflicts, unpinned deps, `.env`/secret/home-path leaks, and CLI drift in one command.
- **Zero-LLM AST Launch Packs**: `compile_launch_pack` extracts grounded facts straight from `pyproject.toml`, `README.md`, and Python AST.
- **Bounded Stdio MCP**: `scriptforge-mcp` exposes 4 tools with a 4 MiB line guard and zero runtime dependencies.

## When Competitors Are Strictly Superior

- Choose **ShellCheck** and **`shfmt`** when **linting and formatting Bash/POSIX shell scripts**.
- Choose **BATS** when running **behavioral TAP tests** against shell scripts and CLI binaries.
- Choose **Just** or **Task** for **everyday local task shortcuts** replacing sprawling Makefiles.
- Choose **Earthly** or **Dagger** when you need **strict container-isolated CI/CD reproducibility** across languages.

## Evaluation Methodology

Each tool was evaluated on documented upstream capabilities: PEP 639/secret auditing, CLI scaffolding, AST launch compilation, shell linting, container isolation, and runtime footprint. No synthetic latency benchmarks against external tools are claimed.

## Deep-Dive Trade-Offs: Release Hygiene vs. Task Execution

1. **Pre-Release Gate vs. Execution Engine**: `scriptforge` audits *what you are about to ship*; Just, Task, Earthly, and Dagger orchestrate *how you build and run it*.
2. **Zero-Dep Stdlib vs. Container Engines**: Instant startup on Python 3.11+ stdlib makes `scriptforge` ideal for fast pre-commit hooks and MCP agent loops.

## Maintenance & Update Cadence

- **Quarterly**: Re-verify upstream links and features for ShellCheck, `shfmt`, BATS, Just, Task, Earthly, and Dagger.
- **Per Release**: Re-run `pytest -q --repos scriptforge` alongside `pytest -v --strict-markers`.

## Frequently Asked Questions (FAQ)

**Q: Does `scriptforge` use an LLM to write release notes?**
No. `compile_launch_pack` extracts deterministic facts from `pyproject.toml`, `README.md`, and Python AST.

**Q: Does `scriptforge` lint Bash scripts?**
No. Use **ShellCheck** and **`shfmt`** for shell scripts; use `scriptforge` for Python micro-CLI manifests and packaging hygiene.

## Summary Recommendation

- **Python Micro-CLI Auditing, Scaffolding & Launch Packs**: Adopt `scriptforge` (`pip install -e .`).
- **Shell Script Quality**: Pair with **ShellCheck**, **`shfmt`**, and **BATS**.
- **Task Runners & Containerized CI**: Pair with **Just**, **Task**, **Earthly**, or **Dagger**.

## Glossary

- **PEP 639**: Python packaging standard for SPDX license expressions and license-files.
- **CWE-78**: OS command injection weakness common in unsanitized shell scripts.
- **TAP**: Test Anything Protocol used by BATS.

## Sources & References

1. ShellCheck: https://www.shellcheck.net/
2. `shfmt` (`mvdan/sh`): https://github.com/mvdan/sh
3. BATS (Bash Automated Testing System): https://github.com/bats-core/bats-core
4. Just (`casey/just`): https://github.com/casey/just
5. Task (`go-task`): https://taskfile.dev/
6. Earthly: https://earthly.dev/
7. Dagger: https://dagger.io/
8. PEP 639 (SPDX License Metadata): https://peps.python.org/pep-0639/

*Maintained in `skupriienko/scriptforge` under Apache-2.0 + Community Seed.*

## Additional Notes

- **Zero-Egress Posture**: Local manifests, `.env` checks, and AST scans never leave the developer machine or CI runner.
- **Deterministic Output**: Every audit and launch-pack compilation runs offline without LLM variance.
- **Complementary Ecosystem**: Pair `scriptforge` with ShellCheck/`shfmt` for shell scripts and Just/Task/Earthly/Dagger for execution.

*Last verified against upstream documentation in 2026.*
