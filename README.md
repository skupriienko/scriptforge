# pypod-scriptforge-autopilot

Zero-dependency **BWI DevTools Suite** (Open-Core Apache-2.0) unifying three pillars:

1. **PyPod Guardian**: Deterministic Python/Rust dev-environment & reproducible manifest security auditor (`pyproject.toml` PEP 639 + dependency pinning, `Cargo.toml` lockfile/`unsafe` checks, `.env` secret-leakage scan).
2. **ScriptForge AI**: Micro-CLI scaffold & package quality gate (generates zero-dependency CLI + `pyproject.toml` + `tests/` skeletons and verifies entrypoints, `py.typed`, `SKILL.md < 4KB`, `0 shell=`, `0` hardcoded home paths).
3. **AI-Marketing Autopilot**: Deterministic `README.md` + Python `ast` launch pack compiler (extracts public functions/classes/CLI subcommands and compiles Release Notes, Show HN post, Dev.to article outline, and X/LinkedIn announcement).

## Usage

Requires Python `>= 3.11` with zero third-party runtime dependencies.

```bash
pypod-scriptforge-autopilot audit-env . --json
pypod-scriptforge-autopilot gate-cli . --json
pypod-scriptforge-autopilot compile-launch . --json
pypod-scriptforge-autopilot-mcp
```

## Licensing

- **Core**: Apache License, Version 2.0 ([LICENSE](LICENSE)).
- **Enterprise / Commercial**: Common Paper SLA v1.0 ([LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md)).
