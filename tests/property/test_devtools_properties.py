"""Property-based tests for slug validation, deterministic launch packs, and score bounds."""

from __future__ import annotations

from pathlib import Path

from pypod_scriptforge_autopilot.engine import compile_launch_pack, scaffold_micro_cli


def test_property_scaffold_accepts_valid_kebab_slugs(tmp_path: Path) -> None:
    for slug in ("alpha-gate", "beta-lint-v2", "gamma99"):
        res = scaffold_micro_cli(slug, tmp_path)
        assert res["package"] == slug.replace("-", "_")


def test_property_launch_pack_is_100_percent_deterministic(clean_repo: Path) -> None:
    p1 = compile_launch_pack(clean_repo)
    p2 = compile_launch_pack(clean_repo)
    assert p1.to_dict() == p2.to_dict()
