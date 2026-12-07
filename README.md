# PyPod ScriptForge Autopilot

Python DevTools suite: PyPod environment & manifest security auditor, ScriptForge micro-CLI scaffold & gate, and launch pack compiler.

[![CI](https://github.com/skupriienko/pypod-scriptforge-autopilot/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/pypod-scriptforge-autopilot/actions/workflows/ci.yml) [![Python 3.11+](https://img.shields.io/badge/python-3.11+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/) [![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-2ea44f.svg)](pyproject.toml) [![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-6f42c1.svg)](https://modelcontextprotocol.io/) [![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-ff69b4.svg)](https://skupriienko.github.io/#ai-lab)

## Why It Exists & First-Principles Architecture

Shipping small Python utilities repeatedly hits the same friction: insecure manifest defaults, inconsistent CLI ergonomics, and stale launch documentation. `pypod-scriptforge-autopilot` audits Python environments and `pyproject.toml` manifests, scaffolds and quality-gates zero-dependency micro-CLIs, and compiles AST-verified launch packs.

| Module | Responsibility |
| :--- | :--- |
| `engine.py` | PyPod environment auditor, ScriptForge CLI quality gate & scaffolder, and launch pack compiler |
| `models.py` | Typed models (`AuditReport`, `AuditFinding`, `LaunchPack`, `Severity`) |
| `cli.py` | CLI with `audit-env`, `gate-cli`, `scaffold`, `compile-launch`, and `healthcheck` subcommands |
| `mcp_server.py` | Stdio JSON-RPC 2.0 MCP server (`2026-07-28`) |
| `license_guard.py` | Open-core license guard |

## Installation

```bash
pip install "git+https://github.com/skupriienko/pypod-scriptforge-autopilot.git"
```

## CLI Quickstart

```bash
python -m pypod_scriptforge_autopilot.cli audit-env . --json
python -m pypod_scriptforge_autopilot.cli gate-cli src/my_tool/cli.py --json
python -m pypod_scriptforge_autopilot.cli compile-launch . --json
python -m pypod_scriptforge_autopilot.cli healthcheck --json
```

## Python API Quickstart

```python
from pypod_scriptforge_autopilot import (
    audit_pypod_environment,
    gate_micro_cli,
    compile_launch_pack,
)

report = audit_pypod_environment(".")
pack = compile_launch_pack(".")
```

## MCP Server Configuration

`pypod-scriptforge-autopilot` ships a zero-dependency stdio JSON-RPC 2.0 MCP server (`2026-07-28`) exposing: `pypod_audit_environment`, `scriptforge_gate_cli`, `scriptforge_scaffold_cli`, `autopilot_compile_launch`.

```json
{
  "mcpServers": {
    "pypod-scriptforge-autopilot": {
      "command": "pypod-scriptforge-autopilot-mcp",
      "args": []
    }
  }
}
```

## License

Licensed under **Apache-2.0** (see [LICENSE](LICENSE)).

- **Community Seed Tier:** Free for individuals, open-source projects, and organizations with `<200 employees` and `<$10M` annual revenue.
- **Commercial & Enterprise SLA:** Organizations exceeding those thresholds or requiring priority support, custom integrations, or compliance SLAs should review [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md).
