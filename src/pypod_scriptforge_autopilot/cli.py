"""Command-line interface for pypod-scriptforge-autopilot."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from pypod_scriptforge_autopilot import __version__
from pypod_scriptforge_autopilot.engine import (
    audit_pypod_environment,
    compile_launch_pack,
    gate_micro_cli,
    scaffold_micro_cli,
)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pypod-scriptforge-autopilot",
        description="BWI DevTools Suite: PyPod Guardian, ScriptForge AI, and AI-Marketing Autopilot",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_aud = sub.add_parser("audit-env", help="PyPod Guardian: audit Python/Rust manifests & env security")
    p_aud.add_argument("repo_dir", type=Path, help="Repository directory")
    p_aud.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")

    p_gate = sub.add_parser("gate-cli", help="ScriptForge AI: run micro-CLI package quality gate")
    p_gate.add_argument("repo_dir", type=Path, help="Repository directory")
    p_gate.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")

    p_sc = sub.add_parser("scaffold", help="ScriptForge AI: scaffold a zero-dep micro-CLI skeleton")
    p_sc.add_argument("slug", help="Kebab-case package slug")
    p_sc.add_argument("--out", type=Path, required=True, help="Output parent directory")
    p_sc.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")

    p_lp = sub.add_parser("compile-launch", help="AI-Marketing Autopilot: compile launch pack from README + AST")
    p_lp.add_argument("repo_dir", type=Path, help="Repository directory")
    p_lp.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")

    p_hc = sub.add_parser("healthcheck", help="Check CLI readiness")
    p_hc.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")

    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point for pypod-scriptforge-autopilot CLI."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "healthcheck":
        payload = {"status": "ok", "version": __version__, "pillars": ["pypod", "scriptforge", "autopilot"]}
        if args.as_json:
            print(json.dumps(payload))
        else:
            print(f"pypod-scriptforge-autopilot {__version__} OK")
        return 0

    if args.command == "audit-env":
        rep = audit_pypod_environment(args.repo_dir)
        if args.as_json:
            print(json.dumps(rep.to_dict()))
        else:
            print(f"PyPod Guardian: {'PASS' if rep.passed else 'FAIL'} (score={rep.score})")
        return 0 if rep.passed else 1

    if args.command == "gate-cli":
        rep = gate_micro_cli(args.repo_dir)
        if args.as_json:
            print(json.dumps(rep.to_dict()))
        else:
            print(f"ScriptForge Gate: {'PASS' if rep.passed else 'FAIL'} (score={rep.score})")
        return 0 if rep.passed else 1

    if args.command == "scaffold":
        try:
            res = scaffold_micro_cli(args.slug, args.out)
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        if args.as_json:
            print(json.dumps(res))
        else:
            print(f"Scaffolded {res['slug']} at {res['path']}")
        return 0

    if args.command == "compile-launch":
        try:
            pack = compile_launch_pack(args.repo_dir)
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        if args.as_json:
            print(json.dumps(pack.to_dict()))
        else:
            print(pack.release_notes_md)
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
