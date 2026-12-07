"""Integration tests for CLI commands and MCP 2026-07-28 stdio JSON-RPC 2.0 server."""

from __future__ import annotations

import io
import json
from pathlib import Path

import pytest

from pypod_scriptforge_autopilot import cli
from pypod_scriptforge_autopilot.mcp_server import PROTOCOL_VERSION, serve_stdio


def test_cli_all_subcommands(
    clean_repo: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert cli.main(["healthcheck", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["status"] == "ok"

    assert cli.main(["audit-env", str(clean_repo), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["passed"] is True

    assert cli.main(["gate-cli", str(clean_repo), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["passed"] is True

    out_dir = tmp_path / "scaffolded"
    assert cli.main(["scaffold", "my-new-cli", "--out", str(out_dir), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["slug"] == "my-new-cli"

    assert cli.main(["compile-launch", str(clean_repo), "--json"]) == 0
    pack = json.loads(capsys.readouterr().out)
    assert pack["project_name"] == "clean-cli"


def test_mcp_stdio_full_session(clean_repo: Path) -> None:
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": PROTOCOL_VERSION}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "ping"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "pypod_audit_environment", "arguments": {"repo_dir": str(clean_repo)}},
        },
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {"name": "autopilot_compile_launch", "arguments": {"repo_dir": str(clean_repo)}},
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n")
    stdout = io.StringIO()
    assert serve_stdio(stdin=stdin, stdout=stdout) == 0

    responses = [json.loads(line) for line in stdout.getvalue().strip().splitlines()]
    assert len(responses) == 5
    assert responses[0]["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert responses[1]["result"] == {}
    assert len(responses[2]["result"]["tools"]) >= 4

    aud_payload = json.loads(responses[3]["result"]["content"][0]["text"])
    assert aud_payload["passed"] is True

    pack_payload = json.loads(responses[4]["result"]["content"][0]["text"])
    assert pack_payload["project_name"] == "clean-cli"
