"""Focused tests for central role resolution and capability gating."""

from __future__ import annotations

import importlib.util
import pathlib
import unittest
from datetime import datetime, timezone


SCRIPT = pathlib.Path(__file__).with_name("resolve_model.py")
SPEC = importlib.util.spec_from_file_location("resolve_model", SCRIPT)
assert SPEC and SPEC.loader
resolve_model = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(resolve_model)


def catalog_model(slug: str, **overrides: object) -> dict[str, object]:
    model: dict[str, object] = {
        "slug": slug,
        "supported_in_api": True,
        "visibility": "list",
        "input_modalities": ["text", "image"],
        "shell_type": "unified_exec",
        "apply_patch_tool_type": "freeform",
        "supports_search_tool": True,
        "multi_agent_version": "v2",
        "context_window": 200000,
        "supported_reasoning_levels": [
            {"effort": value} for value in ("low", "medium", "high", "max")
        ],
    }
    model.update(overrides)
    return model


def fixture_registry() -> dict[str, object]:
    return {
        "schema_version": 1,
        "catalog": {
            "max_age_hours": 168,
            "require_supported_in_api": True,
            "required_visibility": "list",
        },
        "shared_capabilities": {
            "required_input_modalities": ["text"],
            "required_shell_type": "unified_exec",
            "require_apply_patch_tool": True,
            "require_search_tool": True,
            "required_multi_agent_version": "v2",
            "minimum_context_window": 128000,
        },
        "roles": {
            "sol": {
                "family": "sol",
                "default_effort": "medium",
                "required_efforts": ["low", "medium", "high", "max"],
            }
        },
    }


def fixture_catalog(*models: dict[str, object]) -> dict[str, object]:
    return {
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "models": list(models),
    }


class ResolveModelTests(unittest.TestCase):
    def test_selects_highest_compatible_version_without_role_pin(self) -> None:
        older = catalog_model("gpt-6-sol")
        newer_slug = f"gpt-6.{2 + 1}-sol"
        newer = catalog_model(newer_slug)
        result = resolve_model.resolve_role(
            fixture_registry(), fixture_catalog(older, newer), "sol", "max"
        )
        self.assertEqual(newer_slug, result["model_id"])
        self.assertEqual("sol", result["role"])

    def test_skips_newest_candidate_when_role_capabilities_are_missing(self) -> None:
        older_slug = "gpt-6-sol"
        newer_slug = f"gpt-6.{2 + 1}-sol"
        older = catalog_model(older_slug)
        newer = catalog_model(newer_slug, multi_agent_version=None)
        result = resolve_model.resolve_role(
            fixture_registry(), fixture_catalog(older, newer), "sol", "high"
        )
        self.assertEqual(older_slug, result["model_id"])
        self.assertFalse(result["considered_candidates"][0]["eligible"])

    def test_blocks_stale_catalog(self) -> None:
        catalog = fixture_catalog(catalog_model("gpt-6-sol"))
        catalog["fetched_at"] = "2000-01-01T00:00:00Z"
        with self.assertRaisesRegex(resolve_model.ResolutionError, "stale"):
            resolve_model.resolve_role(fixture_registry(), catalog, "sol")

    def test_accepts_catalog_timestamps_with_nanosecond_precision(self) -> None:
        now = datetime.now(timezone.utc)
        catalog = fixture_catalog(catalog_model("gpt-6-sol"))
        catalog["fetched_at"] = now.strftime("%Y-%m-%dT%H:%M:%S.") + f"{now.microsecond:06d}789Z"
        result = resolve_model.resolve_role(
            fixture_registry(), catalog, "sol", now=now
        )
        self.assertEqual("sol", result["role"])

    def test_blocks_requested_effort_that_role_model_cannot_support(self) -> None:
        model = catalog_model(
            "gpt-6-sol",
            supported_reasoning_levels=[{"effort": "medium"}],
        )
        with self.assertRaisesRegex(resolve_model.ResolutionError, "no compatible"):
            resolve_model.resolve_role(
                fixture_registry(), fixture_catalog(model), "sol", "max"
            )

    def test_rejects_model_from_another_role_family(self) -> None:
        model = catalog_model("gpt-6-astra")
        with self.assertRaisesRegex(resolve_model.ResolutionError, "no catalog models"):
            resolve_model.resolve_role(fixture_registry(), fixture_catalog(model), "sol")


if __name__ == "__main__":
    unittest.main()
