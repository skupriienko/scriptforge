"""Data models for PyPod Guardian, ScriptForge AI, and AI-Marketing Autopilot."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import StrEnum
from typing import Any


class Severity(StrEnum):
    """Audit finding severity."""

    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass(frozen=True, slots=True)
class AuditFinding:
    """Single deterministic audit or quality-gate finding."""

    code: str
    severity: Severity
    message: str
    pillar: str
    file_path: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serialize finding."""
        return {
            "code": self.code,
            "severity": self.severity.value,
            "message": self.message,
            "pillar": self.pillar,
            "file_path": self.file_path,
        }


@dataclass(frozen=True, slots=True)
class AuditReport:
    """Unified audit report for PyPod Guardian or ScriptForge AI."""

    passed: bool
    score: int
    pillar: str
    summary: dict[str, Any] = field(default_factory=dict)
    findings: list[AuditFinding] = field(default_factory=list)

    @property
    def error_count(self) -> int:
        """Return count of error-level findings."""
        return sum(1 for f in self.findings if f.severity == Severity.ERROR)

    @property
    def warning_count(self) -> int:
        """Return count of warning-level findings."""
        return sum(1 for f in self.findings if f.severity == Severity.WARNING)

    def to_dict(self) -> dict[str, Any]:
        """Serialize report."""
        return {
            "passed": self.passed,
            "score": self.score,
            "pillar": self.pillar,
            "error_count": self.error_count,
            "warning_count": self.warning_count,
            "summary": self.summary,
            "findings": [f.to_dict() for f in self.findings],
        }


@dataclass(frozen=True, slots=True)
class LaunchPack:
    """Deterministic multi-channel launch pack compiled from README + Python AST."""

    project_name: str
    version: str
    tagline: str
    public_symbols: list[str]
    cli_commands: list[str]
    release_notes_md: str
    hn_post: str
    devto_outline_md: str
    social_post: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize launch pack."""
        return asdict(self)
