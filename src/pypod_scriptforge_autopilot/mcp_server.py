"""MCP 2026-07-28 stdio JSON-RPC 2.0 server for pypod-scriptforge-autopilot."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, TextIO

from pypod_scriptforge_autopilot import __version__
from pypod_scriptforge_autopilot.engine import (
    audit_pypod_environment,
    compile_launch_pack,
    gate_micro_cli,
    scaffold_micro_cli,
)
from pypod_scriptforge_autopilot.license_guard import check_license

PROTOCOL_VERSION = "2026-07-28"
MAX_MESSAGE_BYTES = 4 * 1024 * 1024  # 4 MiB guard

TOOLS: list[dict[str, Any]] = [
    {
        "name": "pypod_audit_environment",
        "description": "Audit Python/Rust manifests, PEP 639 compliance, pinned deps, and secret leakage.",
        "inputSchema": {
            "type": "object",
            "properties": {"repo_dir": {"type": "string", "description": "Path to repository directory."}},
            "required": ["repo_dir"],
        },
    },
    {
        "name": "scriptforge_gate_cli",
        "description": "Run ScriptForge AI micro-CLI package quality gate (files, SKILL.md <4KB, py.typed, tests).",
        "inputSchema": {
            "type": "object",
            "properties": {"repo_dir": {"type": "string", "description": "Path to repository directory."}},
            "required": ["repo_dir"],
        },
    },
    {
        "name": "scriptforge_scaffold_cli",
        "description": "Generate a deterministic zero-dependency micro-CLI package skeleton.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "slug": {"type": "string", "description": "Kebab-case package slug."},
                "out_dir": {"type": "string", "description": "Output parent directory."},
            },
            "required": ["slug", "out_dir"],
        },
    },
    {
        "name": "autopilot_compile_launch",
        "description": (
            "Compile deterministic release notes, Show HN, Dev.to, and social launch pack from README + AST."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {"repo_dir": {"type": "string", "description": "Path to repository directory."}},
            "required": ["repo_dir"],
        },
    },
]


def _jsonrpc_result(req_id: Any, result: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _jsonrpc_error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _tool_text_result(payload: dict[str, Any], *, is_error: bool = False) -> dict[str, Any]:
    return {
        "content": [{"type": "text", "text": json.dumps(payload)}],
        "isError": is_error,
    }


def _dispatch_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "pypod_audit_environment":
        rep = audit_pypod_environment(Path(str(args.get("repo_dir", "."))))
        return _tool_text_result(rep.to_dict(), is_error=not rep.passed)

    if name == "scriptforge_gate_cli":
        rep = gate_micro_cli(Path(str(args.get("repo_dir", "."))))
        return _tool_text_result(rep.to_dict(), is_error=not rep.passed)

    if name == "scriptforge_scaffold_cli":
        res = scaffold_micro_cli(str(args.get("slug", "")), Path(str(args.get("out_dir", "."))))
        return _tool_text_result(res, is_error=False)

    if name == "autopilot_compile_launch":
        pack = compile_launch_pack(Path(str(args.get("repo_dir", "."))))
        return _tool_text_result(pack.to_dict(), is_error=False)

    raise KeyError(f"Unknown tool: {name}")


def handle_request(msg: dict[str, Any]) -> dict[str, Any] | None:
    """Handle a single JSON-RPC 2.0 MCP request."""
    method = msg.get("method")
    req_id = msg.get("id")

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return _jsonrpc_result(
            req_id,
            {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "pypod-scriptforge-autopilot", "version": __version__},
            },
        )

    if method == "ping":
        return _jsonrpc_result(req_id, {})

    if method == "tools/list":
        return _jsonrpc_result(req_id, {"tools": TOOLS})

    if method == "tools/call":
        lic = check_license()
        if not lic.authorized:
            return _jsonrpc_error(req_id, -32002, f"License required: {lic.reason}")

        params = msg.get("params")
        if not isinstance(params, dict):
            return _jsonrpc_error(req_id, -32602, "Invalid params: expected object.")
        tool_name = params.get("name")
        if not isinstance(tool_name, str):
            return _jsonrpc_error(req_id, -32602, "Invalid params: missing tool name.")
        arguments = params.get("arguments") or {}
        if not isinstance(arguments, dict):
            return _jsonrpc_error(req_id, -32602, "Invalid params: arguments must be an object.")
        try:
            result = _dispatch_tool(tool_name, arguments)
        except KeyError as exc:
            return _jsonrpc_error(req_id, -32601, str(exc))
        except (ValueError, TypeError) as exc:
            return _jsonrpc_error(req_id, -32602, str(exc))
        return _jsonrpc_result(req_id, result)

    return _jsonrpc_error(req_id, -32601, f"Method not found: {method}")


def serve_stdio(stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout) -> int:
    """Run the MCP stdio JSON-RPC 2.0 loop with a 4 MiB line guard."""
    for raw_line in stdin:
        if len(raw_line.encode("utf-8", errors="replace")) > MAX_MESSAGE_BYTES:
            err = _jsonrpc_error(None, -32600, f"Message exceeds {MAX_MESSAGE_BYTES} bytes limit.")
            stdout.write(json.dumps(err) + "\n")
            stdout.flush()
            continue

        stripped = raw_line.strip()
        if not stripped:
            continue

        try:
            payload = json.loads(stripped)
        except json.JSONDecodeError as exc:
            err = _jsonrpc_error(None, -32700, f"Parse error: {exc}")
            stdout.write(json.dumps(err) + "\n")
            stdout.flush()
            continue

        if not isinstance(payload, dict):
            err = _jsonrpc_error(None, -32600, "Invalid Request: expected JSON object.")
            stdout.write(json.dumps(err) + "\n")
            stdout.flush()
            continue

        response = handle_request(payload)
        if response is not None:
            stdout.write(json.dumps(response) + "\n")
            stdout.flush()

    return 0


def main() -> int:
    """Entry point for pypod-scriptforge-autopilot-mcp."""
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
