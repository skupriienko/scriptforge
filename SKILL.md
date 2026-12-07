---
name: pypod-scriptforge-autopilot
description: Zero-dependency BWI DevTools Suite combining PyPod Guardian (manifest/env security auditor), ScriptForge AI (micro-CLI scaffold & quality gate), and AI-Marketing Autopilot (AST + README launch pack compiler).
---

# Skill: PyPod Guardian + ScriptForge AI + Marketing Autopilot

Use `pypod-scriptforge-autopilot` to audit Python/Rust dev environments, scaffold or gate zero-dependency micro-CLIs, and compile deterministic release notes and launch packs from `README.md` + Python AST.

## CLI Commands

```bash
# 1. PyPod Guardian: audit Python/Rust manifests & env security
pypod-scriptforge-autopilot audit-env ./repo --json

# 2. ScriptForge AI: run micro-CLI package quality gate
pypod-scriptforge-autopilot gate-cli ./repo --json

# 3. ScriptForge AI: scaffold a zero-dep micro-CLI skeleton
pypod-scriptforge-autopilot scaffold my-tool --out ./out --json

# 4. AI-Marketing Autopilot: compile HN / Dev.to / social launch pack
pypod-scriptforge-autopilot compile-launch ./repo --json

# 5. Start MCP 2026-07-28 stdio server
pypod-scriptforge-autopilot-mcp
```
