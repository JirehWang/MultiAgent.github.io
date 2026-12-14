#!/usr/bin/env python3
"""Resolve a stable model role to the newest compatible model in Codex's catalog."""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import sys
from datetime import datetime, timezone
from typing import Any


SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
DEFAULT_REGISTRY = SCRIPT_DIR.parent / "model-registry.json"
MODEL_RE = re.compile(r"^gpt-(?P<major>\d+)(?:\.(?P<minor>\d+))?-(?P<family>astra|sol|terra|luna)$")


class ResolutionError(RuntimeError):
    pass


def _utc_datetime(value: str) -> datetime:
    normalized = value.replace("Z", "+00:00")
    # Codex may write nanosecond precision; Python datetime accepts at most
    # six fractional digits, so drop only the sub-microsecond tail.
    normalized = re.sub(r"(\.\d{6})\d+(?=[+-]\d{2}:\d{2}$)", r"\1", normalized)
    try:
        parsed = datetime.fromisoformat(normalized)
    except (TypeError, ValueError) as exc:
        raise ResolutionError(f"invalid catalog fetched_at timestamp: {value!r}") from exc
    if parsed.tzinfo is None:
        raise ResolutionError("catalog fetched_at must include a timezone")
    return parsed.astimezone(timezone.utc)


def _reasoning_levels(model: dict[str, Any]) -> set[str]:
    levels = model.get("supported_reasoning_levels", [])
    result: set[str] = set()
    if not isinstance(levels, list):
        return result
    for level in levels:
        if isinstance(level, str):
            result.add(level)
        elif isinstance(level, dict) and isinstance(level.get("effort"), str):
            result.add(level["effort"])
    return result


def _candidate_version(model: dict[str, Any], family: str) -> tuple[int, int] | None:
    slug = model.get("slug")
    if not isinstance(slug, str):
        return None
    match = MODEL_RE.fullmatch(slug)
    if not match or match.group("family") != family:
        return None
    return int(match.group("major")), int(match.group("minor") or 0)


def _capability_gaps(
    model: dict[str, Any],
    registry: dict[str, Any],
    role_config: dict[str, Any],
    requested_effort: str,
) -> list[str]:
    catalog_config = registry["catalog"]
    shared = registry["shared_capabilities"]
    gaps: list[str] = []

    if catalog_config.get("require_supported_in_api") and model.get("supported_in_api") is not True:
        gaps.append("model is not marked supported_in_api")
    if model.get("visibility") != catalog_config.get("required_visibility"):
        gaps.append("model is not visible in the selectable model list")

    modalities = model.get("input_modalities")
    if not isinstance(modalities, list):
        modalities = []
    for modality in shared.get("required_input_modalities", []):
        if modality not in modalities:
            gaps.append(f"missing input modality: {modality}")

    if model.get("shell_type") != shared.get("required_shell_type"):
        gaps.append("required shell capability is unavailable")
    if shared.get("require_apply_patch_tool") and not model.get("apply_patch_tool_type"):
        gaps.append("apply-patch capability is unavailable")
    if shared.get("require_search_tool") and model.get("supports_search_tool") is not True:
        gaps.append("search capability is unavailable")
    required_multi_agent = shared.get("required_multi_agent_version")
    if required_multi_agent and model.get("multi_agent_version") != required_multi_agent:
        gaps.append("required multi-agent runtime is unavailable")

    min_context = shared.get("minimum_context_window", 0)
    context_window = model.get("context_window")
    if not isinstance(context_window, int) or context_window < min_context:
        gaps.append(f"context window is below {min_context}")

    levels = _reasoning_levels(model)
    for effort in role_config.get("required_efforts", []):
        if effort not in levels:
            gaps.append(f"role-required reasoning effort is unavailable: {effort}")
    if requested_effort not in levels:
        gaps.append(f"requested reasoning effort is unavailable: {requested_effort}")
    return gaps


def resolve_role(
    registry: dict[str, Any],
    catalog: dict[str, Any],
    role: str,
    effort: str | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    roles = registry.get("roles", {})
    role_config = roles.get(role)
    if not isinstance(role_config, dict):
        raise ResolutionError(f"unknown model role: {role}")

    fetched_at = catalog.get("fetched_at")
    if not isinstance(fetched_at, str):
        raise ResolutionError("model catalog is missing fetched_at")
    fetched = _utc_datetime(fetched_at)
    current_time = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    age_hours = (current_time - fetched).total_seconds() / 3600
    max_age = registry.get("catalog", {}).get("max_age_hours")
    if not isinstance(max_age, (int, float)) or max_age <= 0:
        raise ResolutionError("registry catalog.max_age_hours must be a positive number")
    if age_hours < 0:
        raise ResolutionError("model catalog timestamp is in the future")
    if age_hours > max_age:
        raise ResolutionError(
            f"model catalog is stale ({age_hours:.1f}h old; maximum is {max_age}h); refresh Codex's model catalog before dispatch"
        )

    requested_effort = effort or role_config.get("default_effort")
    if not isinstance(requested_effort, str) or not requested_effort:
        raise ResolutionError(f"model role {role} has no default reasoning effort")

    models = catalog.get("models")
    if not isinstance(models, list):
        raise ResolutionError("model catalog must contain a models array")

    candidates: list[tuple[tuple[int, int], dict[str, Any]]] = []
    for model in models:
        if not isinstance(model, dict):
            continue
        version = _candidate_version(model, str(role_config.get("family", "")))
        if version is not None:
            candidates.append((version, model))
    candidates.sort(key=lambda item: item[0], reverse=True)

    considered: list[dict[str, Any]] = []
    for version, model in candidates:
        gaps = _capability_gaps(model, registry, role_config, requested_effort)
        candidate_result = {
            "model_id": model.get("slug"),
            "version": {"major": version[0], "minor": version[1]},
            "eligible": not gaps,
            "rejection_reasons": gaps,
        }
        considered.append(candidate_result)
        if not gaps:
            return {
                "role": role,
                "model_id": model["slug"],
                "reasoning_effort": requested_effort,
                "catalog_fetched_at": fetched.isoformat().replace("+00:00", "Z"),
                "catalog_age_hours": round(age_hours, 2),
                "availability_check_scope": registry["catalog"].get("availability_scope"),
                "capabilities_verified": [
                    "selectable_and_supported",
                    "text_input",
                    "shell",
                    "apply_patch",
                    "search",
                    "multi_agent_runtime",
                    "role_required_reasoning_efforts",
                    "minimum_context_window",
                ],
                "considered_candidates": considered,
            }

    if not candidates:
        raise ResolutionError(f"no catalog models match the {role!r} role family")
    raise ResolutionError(
        f"no compatible catalog model is available for role {role!r} at effort {requested_effort!r}; "
        f"candidates={json.dumps(considered, ensure_ascii=False)}"
    )


def load_json(path: pathlib.Path, description: str) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ResolutionError(f"cannot read {description} at {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ResolutionError(f"{description} must be a JSON object")
    return value


def default_catalog_path() -> pathlib.Path:
    codex_home = os.environ.get("CODEX_HOME")
    home = pathlib.Path(codex_home).expanduser() if codex_home else pathlib.Path.home() / ".codex"
    return home / "models_cache.json"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--role", required=True, choices=("astra", "sol", "terra", "luna", "all"))
    parser.add_argument("--effort", help="requested reasoning effort; defaults to the central role policy")
    parser.add_argument("--registry", type=pathlib.Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--catalog", type=pathlib.Path, default=default_catalog_path())
    parser.add_argument("--execution-model-id", action="append", default=[],
                        help="For reviewer resolution, repeat for each primary/support executor ID")
    args = parser.parse_args(argv)
    if args.execution_model_id and args.role == "all":
        parser.error("reviewer checks require one role")

    try:
        registry = load_json(args.registry, "model registry")
        catalog = load_json(args.catalog, "Codex model catalog")
        if args.role == "all":
            resolved = {
                role: resolve_role(registry, catalog, role, now=datetime.now(timezone.utc))
                for role in registry.get("roles", {})
            }
        else:
            resolved = resolve_role(registry, catalog, args.role, args.effort)
        if args.execution_model_id:
            if any(not mid or mid != mid.strip() for mid in args.execution_model_id):
                raise ResolutionError("invalid execution model ID")
            if resolved["model_id"] in args.execution_model_id:
                raise ResolutionError("reviewer overlaps an execution model ID; require a distinct qualified reviewer")
        print(json.dumps(resolved, ensure_ascii=False, indent=2))
        return 0
    except ResolutionError as exc:
        print(f"MODEL RESOLUTION BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
