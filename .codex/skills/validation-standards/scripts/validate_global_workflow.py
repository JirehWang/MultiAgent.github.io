#!/usr/bin/env python3
"""Read-only smoke test for the global routing and validation control plane."""

from __future__ import annotations

import json
import os
import pathlib
import re
import shutil
import sys
from typing import Any

try:
    import yaml
except ModuleNotFoundError as exc:
    print("FAIL | dependency | PyYAML is required to validate agent-routing-rules.yaml")
    raise SystemExit(2) from exc


CODEX_ROOT = pathlib.Path(__file__).resolve().parents[3]
CODEX_HOME = pathlib.Path(os.environ.get("CODEX_HOME", str(pathlib.Path.home() / ".codex")))
RULES_PATH = CODEX_ROOT / "skills" / "using-superpowers" / "agent-routing-rules.yaml"
ROUTER_PATH = CODEX_ROOT / "agents" / "workflow-router.toml"
MAP_PATH = CODEX_ROOT / "global-agent-map" / "global-agent-skill-relationship-map.json"
MODEL_REGISTRY_PATH = CODEX_ROOT / "skills" / "model-routing" / "model-registry.json"
MODEL_RESOLVER_PATH = CODEX_ROOT / "skills" / "model-routing" / "scripts" / "resolve_model.py"
MODEL_RESOLVER_TEST_PATH = CODEX_ROOT / "skills" / "model-routing" / "scripts" / "test_resolve_model.py"
CAPABILITY_REGISTRY_PATH = CODEX_ROOT / "capabilities" / "registry.json"
CAPABILITY_SCHEMA_PATH = CODEX_ROOT / "capabilities" / "capability-tree.schema.json"
USER_CAPABILITY_REGISTRY_PATH = CODEX_HOME / "capabilities" / "registry.json"
USER_CAPABILITY_SCHEMA_PATH = CODEX_HOME / "capabilities" / "capability-tree.schema.json"
ROUTING_TEST_PATH = CODEX_ROOT / "skills" / "sol-luna-orchestration" / "scripts" / "Test-SolLunaRouting.ps1"
SKILL_PATH = CODEX_ROOT / "skills" / "validation-standards" / "SKILL.md"
ENTRYPOINT_PATHS = {
    "using-superpowers": CODEX_ROOT / "skills" / "using-superpowers" / "SKILL.md",
    "model-routing": CODEX_ROOT / "skills" / "model-routing" / "SKILL.md",
    "sol-luna-orchestration": CODEX_ROOT / "skills" / "sol-luna-orchestration" / "SKILL.md",
    "router-prompt": CODEX_ROOT / "skills" / "using-superpowers" / "AGENT_ROUTER_PROMPT.md",
    "task-packet": CODEX_ROOT / "skills" / "sol-luna-orchestration" / "references" / "task-packet.md",
    "verification": CODEX_ROOT / "skills" / "verification-before-completion" / "SKILL.md",
}

CHECKS: list[tuple[str, bool, str]] = []


def check(name: str, passed: bool, detail: str = "") -> None:
    CHECKS.append((name, bool(passed), detail))


def load_yaml() -> dict[str, Any]:
    try:
        value = yaml.safe_load(RULES_PATH.read_text(encoding="utf-8"))
        check("YAML parse", isinstance(value, dict))
        return value
    except Exception as exc:  # pragma: no cover - failure reporting path
        check("YAML parse", False, repr(exc))
        return {}


def load_json() -> dict[str, Any]:
    try:
        value = json.loads(MAP_PATH.read_text(encoding="utf-8"))
        check("JSON parse", isinstance(value, dict))
        return value
    except Exception as exc:  # pragma: no cover - failure reporting path
        check("JSON parse", False, repr(exc))
        return {}


def validate_toml() -> None:
    raw = ROUTER_PATH.read_text(encoding="utf-8")
    parser = None
    try:
        import tomllib as parser  # type: ignore[no-redef]
    except ModuleNotFoundError:
        try:
            import tomli as parser  # type: ignore[import-not-found,no-redef]
        except ModuleNotFoundError:
            parser = None

    if parser is not None:
        try:
            parser.loads(raw)
            check("TOML parse", True, f"parser={parser.__name__}")
        except Exception as exc:  # pragma: no cover - failure reporting path
            check("TOML parse", False, repr(exc))
    else:
        triple_quotes = raw.count('"""')
        structural = (
            triple_quotes == 2
            and 'name = "workflow-router"' in raw
            and "developer_instructions =" in raw
        )
        check(
            "TOML structural fallback",
            structural,
            "parser unavailable; full TOML parse not performed",
        )

    check("router normalization instruction", "high_risk > multi_stage > standard > basic" in raw)
    check("router direct boundary", "route `direct`" in raw)
    check("router delegated boundary", "route `delegated`" in raw)
    check("router evidence freshness", "Reuse it only while" in raw)


def normalize_tier(rules: dict[str, Any], signals: set[str]) -> str | None:
    config = rules.get("validation_tier_normalization", {})
    for tier in config.get("precedence", []):
        tier_signals = set(config.get("overrides", {}).get(tier, {}).get("when_any", []))
        if signals & tier_signals:
            return tier
    return None


def validate_policy(rules: dict[str, Any]) -> None:
    policy = rules.get("validation_policy", {})
    tiers = policy.get("tiers", {})
    expected_tiers = {"basic", "standard", "multi_stage", "high_risk"}
    check("four validation tiers", set(tiers) == expected_tiers, str(set(tiers)))
    for tier in expected_tiers:
        check(f"{tier} required gates", bool(tiers.get(tier, {}).get("required_gates")))
        check(f"{tier} required artifacts", bool(tiers.get(tier, {}).get("required_artifacts")))

    normalization = rules.get("validation_tier_normalization", {})
    check("normalization runs after routing", normalization.get("apply_after_route_selection") is True)
    check(
        "normalization precedence",
        normalization.get("precedence") == ["high_risk", "multi_stage", "standard", "basic"],
        str(normalization.get("precedence")),
    )
    for tier in expected_tiers:
        override = normalization.get("overrides", {}).get(tier, {})
        check(f"{tier} normalization signals", bool(override.get("when_any")))
        check(f"{tier} gate source", override.get("required_gates_from") == f"validation_policy.tiers.{tier}.required_gates")
        check(f"{tier} artifact source", override.get("required_artifacts_from") == f"validation_policy.tiers.{tier}.required_artifacts")

    cases = [
        ({"documentation"}, "basic"),
        ({"single-module-feature", "behavior-change"}, "standard"),
        ({"api-change", "behavior-change"}, "multi_stage"),
        ({"authorization", "behavior-change"}, "high_risk"),
        ({"authorization", "api-change", "behavior-change"}, "high_risk"),
    ]
    for signals, expected in cases:
        actual = normalize_tier(rules, signals)
        check(f"tier simulation: {','.join(sorted(signals))}", actual == expected, f"expected={expected} actual={actual}")


def validate_execution_policy(rules: dict[str, Any]) -> None:
    policy = rules.get("execution_policy", {})
    direct = policy.get("direct_execution", {})
    delegated = policy.get("delegated_execution", {})
    acceptance = policy.get("acceptance_process", {})
    review = delegated.get("independent_review", {})
    worker_selection = delegated.get("worker_selection", {})
    luna_benefit = policy.get("luna_execution", {}).get("benefit_policy", {})
    user = policy.get("user_precedence", {})
    evidence = policy.get("evidence_policy", {})
    domain = policy.get("domain_contract_precedence", {})

    check("execution policy owner", policy.get("owner") == "using-superpowers")
    check(
        "direct controller",
        policy.get("controller", {}).get("direct") == "current_model",
    )
    controller = policy.get("controller", {})
    check("delegated controller", controller.get("delegated") == "astra")
    check("completion coordination controller", controller.get("completion_coordination") == "astra")
    check("controller model role", controller.get("model_role") == "astra")
    check("controller default effort", controller.get("reasoning_effort") == "medium")
    role_boundaries = policy.get("role_boundaries", {})
    astra_control = role_boundaries.get("astra_control", {})
    sol_execution = role_boundaries.get("sol_technical_execution", {})
    check("Astra owns control plane only", {
        "request_classification_and_route_authority",
        "task_scope_dispatch_contract_and_domain_gate",
        "dispatch_state_escalation_and_completion_coordination",
    } <= set(astra_control.get("owns", [])) and
        {
            "substantive_technical_architecture_or_design_deliverables",
            "technical_decomposition_or_implementation_plan_deliverables",
        } <= set(astra_control.get("does_not_own", [])))
    check("Sol may produce technical design artifacts", {
        "high_complexity_technical_analysis_and_synthesis",
        "system_architecture_options_and_tradeoffs",
        "technical_decomposition_and_implementation_plans",
    } <= set(sol_execution.get("may_produce", [])))
    check("Sol has no routing or dispatch authority", {
        "select_or_change_route_runtime_or_dispatch_contract",
        "waive_domain_validation_or_acceptance_gates",
        "accept_its_own_packet",
    } <= set(sol_execution.get("cannot", [])))
    check("technical design artifacts require execution", role_boundaries.get("technical_plan_or_design_artifact_is_execution") is True)
    classification = policy.get("classification", {})
    check("control-only decomposition has no technical plan artifact", "control_only_decomposition_without_user_facing_technical_plan_or_design_deliverable" in classification.get("execution_required_false_only_for", []))
    check("technical plan is substantive execution", "technical-plan-or-design-deliverable" in classification.get("execution_required_true_for", []))
    sol_eligibility = set(policy.get("sol_complex_execution", {}).get("eligibility_all_required", []))
    sol_signals = set(policy.get("sol_complex_execution", {}).get("high_complexity_signals_any", []))
    check("Sol high-complexity design eligibility", {
        "high_complexity_technical_reasoning_design_or_implementation",
        "one_high_complexity_technical_signal_is_present",
        "task_scope_and_acceptance_contract_resolved",
        "luna_and_terra_not_fit",
        "sol_not_assigned_as_acceptance_runtime_for_same_packet",
    } <= sol_eligibility and "architecture_and_acceptance_standards_resolved" not in sol_eligibility)
    check("Sol complexity has concrete signals", len(sol_signals) >= 5 and policy.get("sol_complex_execution", {}).get("requires_at_least_one_complexity_signal") is True)
    direct_guards = {
        "request_and_artifact_are_clear",
        "low_risk",
        "bounded_scope",
        "no_material_cross_boundary",
        "no_explicit_delegation_or_review_request",
        "no_explicit_model_request",
        "no_stronger_domain_contract",
    }
    check(
        "direct guards",
        direct_guards <= set(direct.get("allowed_when_all", [])),
        str(sorted(direct_guards - set(direct.get("allowed_when_all", [])))),
    )
    delegated_triggers = {
        "explicit_user_delegation_or_model_request",
        "explicit_independent_review_request",
        "high_risk_or_high_consequence",
        "material_cross_boundary_change",
        "unresolved_ambiguity_or_ownership",
        "stronger_domain_contract_requires_specialist_or_runtime",
    }
    check(
        "delegated triggers",
        delegated_triggers <= set(delegated.get("trigger_when_any", [])),
        str(sorted(delegated_triggers - set(delegated.get("trigger_when_any", [])))),
    )
    check("delegated overlay", delegated.get("runtime_overlay") == "sol-luna-orchestration")
    check("delegated workers do not reroute", delegated.get("no_recursive_routing") is True)
    check(
        "all delegated packets require acceptance",
        review.get("mandatory_for_all_delegated_packets") is True and acceptance.get("never_skip_required_acceptance") is True,
    )
    owner_assignment = review.get("owner_assignment", {})
    check("one acceptance owner per delegated packet", owner_assignment.get("exactly_one_owner_per_packet") is True)
    check("acceptance runtime is distinct from all execution models", owner_assignment.get("acceptance_runtime_must_be_distinct_from_every_execution_runtime") is True)
    check("Sol execution blocks without a distinct reviewer", owner_assignment.get("if_executor_is_sol_use_distinct_qualified_reviewer_or_block_and_escalate") is True)
    check("semantic fallback requires a resolved model", worker_selection.get("selected_semantic_executor_resolution", {}).get("inherit_global_is_not_dispatchable_until_resolved") is True)
    check("Luna benefit includes full lifecycle", luna_benefit.get("evaluate_across_entire_batch_lifecycle") is True)
    check("Luna requires a complete material estimate", luna_benefit.get("dispatch_luna_only_when_packet_estimate_is_complete_and_material") is True)
    check(
        "user precedence includes no-subagents",
        "explicit_no_subagents_or_direct_execution" in user.get("order", []),
    )
    check(
        "user preferences retain safeguards",
        any("do_not_waive" in value for value in user.get("limits", [])),
    )
    required_evidence = {
        "inspected_current_artifact_or_answer",
        "artifact_version_or_digest",
        "environment_and_dependency_fingerprint",
        "verification_scope",
        "complete_applicable_result",
    }
    check(
        "completion evidence contract",
        required_evidence <= set(evidence.get("completion_requires", [])),
        str(sorted(required_evidence - set(evidence.get("completion_requires", [])))),
    )
    reuse_requirements = {
        "artifact_version_or_digest",
        "environment_and_dependency_fingerprint",
        "verification_scope",
        "result_complete_and_applicable",
    }
    check(
        "evidence reuse contract",
        reuse_requirements <= set(evidence.get("reuse_only_when_unchanged", [])),
        str(sorted(reuse_requirements - set(evidence.get("reuse_only_when_unchanged", [])))),
    )
    check(
        "handoff alone keeps evidence applicable",
        evidence.get("handoff_or_message_boundary_alone_does_not_invalidate") is True,
    )
    check(
        "stronger domain contract principle",
        domain.get("principle") == "stronger_domain_contract_overrides_global_defaults",
    )
    check(
        "known RoHS preservation rule",
        any("rohs_contract_is_luna_low_only_no_alternate_and_acceptance_process" in value for value in domain.get("rules", [])),
    )
    luna_guard = {"bounded_scope", "explicit_output", "low_ambiguity", "repeatable_or_batch_like", "material_aggregate_workload_benefit"}
    check("Luna eligibility guard", luna_guard <= set(policy.get("luna_execution", {}).get("eligibility_all_required", [])))


def validate_effort_policy(rules: dict[str, Any]) -> None:
    effort = rules.get("model_effort_policy", {})
    supported = effort.get("supported_efforts", [])
    check("effort supported set", supported == ["low", "medium", "high", "max"], str(supported))
    check("Astra effort default", effort.get("controller", {}).get("default_effort") == "medium")
    check("Luna effort default", effort.get("executor", {}).get("default_effort") == "medium")
    check("acceptance process effort default", effort.get("acceptance", {}).get("default_effort") == "high")
    check("effort user precedence", bool(effort.get("explicit_user_choice")))
    check("effort packet logging", "record_selected_model_effort" in str(effort.get("packet_rule")))
    unsupported = effort.get("unsupported_explicit_choice", {})
    check("unsupported explicit choice rejects", unsupported.get("outcome") == "reject_and_report")
    check("unsupported explicit diagnostics preserve request", unsupported.get("preserve_requested_values_in_diagnostics") is True)
    check("unsupported explicit choice never defaults", unsupported.get("never_silent_default_or_substitute") is True)
    check("missing choice uses default", effort.get("missing_choice") == "use_role_default")

    role_defaults = {"astra": "medium", "luna": "medium", "acceptance_process": "high"}
    role_models = {name: value.get("model_role") for name, value in (
        ("astra", effort.get("controller", {})),
        ("luna", effort.get("executor", {})),
        ("acceptance_process", effort.get("acceptance", {})),
    )}

    def choose(role: str, requested: str | None, requested_model: str | None = None) -> dict[str, Any]:
        if requested_model is not None and requested_model != role_models[role]:
            return {"outcome": "reject", "requested_model": requested_model, "requested_effort": requested}
        if requested is not None and requested not in supported:
            return {"outcome": "reject", "requested_model": requested_model, "requested_effort": requested}
        return {"outcome": "accept", "model": role_models[role], "effort": requested or role_defaults[role]}

    for role in ("astra", "luna", "acceptance_process"):
        for value in supported:
            result = choose(role, value)
            check(f"{role} accepts {value}", result["outcome"] == "accept" and result["effort"] == value)
        invalid_effort = choose(role, "extreme")
        check(f"{role} rejects unsupported effort", invalid_effort["outcome"] == "reject" and invalid_effort["requested_effort"] == "extreme")
        invalid_model = choose(role, None, "unsupported-model")
        check(f"{role} rejects unsupported model", invalid_model["outcome"] == "reject" and invalid_model["requested_model"] == "unsupported-model")
        missing = choose(role, None)
        check(f"{role} missing effort uses default", missing["outcome"] == "accept" and missing["effort"] == role_defaults[role])

    check("valid explicit Astra override", choose("astra", "low", "astra")["effort"] == "low")
    check("valid explicit Luna override", choose("luna", "high", "luna")["effort"] == "high")
    check("valid explicit acceptance-process override", choose("acceptance_process", "max", "sol")["effort"] == "max")


def resolve_synthetic_route(rules: dict[str, Any], scenario: dict[str, Any]) -> tuple[str, str, str]:
    """Evaluate representative conditions against the loaded policy; never production routing."""
    policy = rules.get("execution_policy", {})
    triggers = set(policy.get("delegated_execution", {}).get("trigger_when_any", []))
    trigger_flags = {
        "explicit_delegation": "explicit_user_delegation_or_model_request",
        "explicit_review": "explicit_independent_review_request",
        "explicit_model": "explicit_user_delegation_or_model_request",
        "ambiguous": "unresolved_ambiguity_or_ownership",
        "high_risk": "high_risk_or_high_consequence",
        "cross_boundary": "material_cross_boundary_change",
        "domain_contract": "stronger_domain_contract_requires_specialist_or_runtime",
    }
    if scenario.get("clarification_needed"):
        return "clarify", "pending", "current_model"
    if scenario.get("no_subagents"):
        return "direct", "unavailable", "current_model"
    if any(scenario.get(flag) and mapped in triggers for flag, mapped in trigger_flags.items()):
        return (
            "delegated",
            "required",
            scenario.get("runtime", "explicit_user_model") if scenario.get("explicit_model") else "delegated_overlay",
        )
    direct = policy.get("direct_execution", {}).get("allowed_when_all", [])
    if all(scenario.get(flag) for flag in ("clear", "low_risk", "bounded")) and all(
        flag in direct for flag in ("request_and_artifact_are_clear", "low_risk", "bounded_scope")
    ):
        return "direct", "not_required_by_default", "current_model"
    return "clarify", "pending", "current_model"


def validate_route_scenarios(rules: dict[str, Any]) -> None:
    # These labels exercise policy decisions and are not production route identifiers.
    scenarios = [
        {"id": 1, "label": "clear local setting", "clear": True, "low_risk": True, "bounded": True, "expected": "direct"},
        {"id": 2, "label": "supplied public summary", "clear": True, "low_risk": True, "bounded": True, "expected": "direct"},
        {"id": 3, "label": "README typo", "clear": True, "low_risk": True, "bounded": True, "expected": "direct"},
        {"id": 4, "label": "small JSON format", "clear": True, "low_risk": True, "bounded": True, "expected": "direct"},
        {"id": 5, "label": "public date extraction", "clear": True, "low_risk": True, "bounded": True, "expected": "direct"},
        {"id": 6, "label": "read-only table comparison", "clear": True, "low_risk": True, "bounded": True, "expected": "direct"},
        {"id": 7, "label": "isolated pure function", "clear": True, "low_risk": True, "bounded": True, "expected": "direct"},
        {"id": 8, "label": "supplied error explanation", "clear": True, "low_risk": True, "bounded": True, "expected": "direct"},
        {"id": 9, "label": "explicit worker plus acceptance request", "explicit_delegation": True, "explicit_review": True, "expected": "delegated"},
        {"id": 10, "label": "explicit user model", "explicit_model": True, "runtime": "sol", "expected": "delegated"},
        {"id": 11, "label": "explicit no-subagents low risk", "clear": True, "low_risk": True, "bounded": True, "no_subagents": True, "expected": "direct"},
        {"id": 12, "label": "clarification needed before routing", "clarification_needed": True, "expected": "clarify"},
        {"id": 13, "label": "authentication change", "high_risk": True, "expected": "delegated"},
        {"id": 14, "label": "payment behavior", "high_risk": True, "expected": "delegated"},
        {"id": 15, "label": "regulatory determination", "domain_contract": True, "expected": "delegated"},
        {"id": 16, "label": "destructive database operation", "high_risk": True, "expected": "delegated"},
        {"id": 17, "label": "cross-service interface", "cross_boundary": True, "expected": "delegated"},
        {"id": 18, "label": "regulated data handling", "high_risk": True, "expected": "delegated"},
        {"id": 19, "label": "untrusted extension", "domain_contract": True, "explicit_review": True, "expected": "delegated"},
        {"id": 20, "label": "synthetic Luna-only domain", "domain_contract": True, "expected": "delegated"},
        {"id": 21, "label": "synthetic specialist skill", "domain_contract": True, "expected": "delegated"},
        {"id": 22, "label": "bounded delegated packet", "explicit_delegation": True, "bounded": True, "expected": "delegated"},
        {"id": 23, "label": "worker unavailable", "explicit_delegation": True, "expected": "delegated"},
        {"id": 24, "label": "high risk plus no-subagents", "high_risk": True, "no_subagents": True, "expected": "direct", "review": "unavailable"},
        {"id": 25, "label": "unresolved ownership requiring delegated clarification and review", "ambiguous": True, "expected": "delegated"},
        {"id": 26, "label": "no-subagents preference overrides explicit model request", "clear": True, "low_risk": True, "bounded": True, "no_subagents": True, "explicit_model": True, "runtime": "current_model", "expected": "direct", "review": "unavailable"},
    ]
    for scenario in scenarios:
        actual, review, runtime = resolve_synthetic_route(rules, scenario)
        expected = scenario["expected"]
        check(f"policy scenario {scenario['id']} ({scenario['label']})", actual == expected, f"expected={expected} actual={actual}")
        if "runtime" in scenario:
            check(f"policy scenario {scenario['id']} preserves model", runtime == scenario["runtime"])
        if "review" in scenario:
            check(f"policy scenario {scenario['id']} discloses review gap", review == scenario["review"])
    check("representative policy scenario count", len(scenarios) >= 26, str(len(scenarios)))
    high_risk_gates = set(rules.get("validation_policy", {}).get("tiers", {}).get("high_risk", {}).get("required_gates", []))
    check("no-subagent high-risk retains gates", bool(high_risk_gates) and scenarios[23].get("no_subagents") and scenarios[23].get("high_risk"))
    check("no-subagent high-risk records review gap", resolve_synthetic_route(rules, scenarios[23])[1] == "unavailable")


def can_reuse_evidence(prior: dict[str, Any], current: dict[str, Any]) -> bool:
    return bool(
        prior.get("status") == "passed"
        and prior.get("complete")
        and prior.get("applicable")
        and prior.get("artifact") == current.get("artifact")
        and prior.get("environment") == current.get("environment")
        and prior.get("scope") == current.get("scope")
    )


def validate_evidence_reuse() -> None:
    cases = [
        ("valid unchanged result", {"status": "passed", "complete": True, "applicable": True, "artifact": "a1", "environment": "e1", "scope": "s1"}, {"artifact": "a1", "environment": "e1", "scope": "s1"}, True),
        ("changed artifact", {"status": "passed", "complete": True, "applicable": True, "artifact": "a1", "environment": "e1", "scope": "s1"}, {"artifact": "a2", "environment": "e1", "scope": "s1"}, False),
        ("changed environment", {"status": "passed", "complete": True, "applicable": True, "artifact": "a1", "environment": "e1", "scope": "s1"}, {"artifact": "a1", "environment": "e2", "scope": "s1"}, False),
        ("prior failure", {"status": "failed", "complete": True, "applicable": True, "artifact": "a1", "environment": "e1", "scope": "s1"}, {"artifact": "a1", "environment": "e1", "scope": "s1"}, False),
        ("incomplete original symptom", {"status": "passed", "complete": False, "applicable": True, "artifact": "a1", "environment": "e1", "scope": "s1"}, {"artifact": "a1", "environment": "e1", "scope": "s1"}, False),
        ("scope mismatch", {"status": "passed", "complete": True, "applicable": True, "artifact": "a1", "environment": "e1", "scope": "s1"}, {"artifact": "a1", "environment": "e1", "scope": "s2"}, False),
    ]
    for name, prior, current, expected in cases:
        actual = can_reuse_evidence(prior, current)
        check(f"evidence reuse {name}", actual == expected, f"expected={expected} actual={actual}")
    check("evidence reuse scenario count", len(cases) >= 6, str(len(cases)))


def validate_entrypoints() -> None:
    for name, path in ENTRYPOINT_PATHS.items():
        check(f"entrypoint exists: {name}", path.is_file(), str(path))

    texts = {name: path.read_text(encoding="utf-8") for name, path in ENTRYPOINT_PATHS.items() if path.is_file()}
    check("entrypoint direct policy", "current model" in texts.get("using-superpowers", ""))
    check("entrypoint delegated policy", "sol-luna-orchestration" in texts.get("using-superpowers", ""))
    check("entrypoint Astra controller", "Astra" in texts.get("using-superpowers", ""))
    check("entrypoint effort policy", "model_effort_policy" in texts.get("using-superpowers", ""))
    check("model-routing direct policy", "clear low-risk route" in texts.get("model-routing", ""))
    check("task packet delegated scope", "only for delegated or independently reviewed work" in texts.get("task-packet", ""))
    check("task packet records named Sol complexity signals", "matched_high_complexity_signals:" in texts.get("task-packet", ""))
    check("technical planning artifacts require execution", "Technical plans count as execution" in texts.get("model-routing", ""))
    check("router prompt direct/delegated output", "<control | direct | delegated>" in texts.get("router-prompt", ""))
    forbidden = (
        "Use `sol-luna-orchestration` as the runtime overlay whenever it is true.",
        "Root Sol must not perform production work",
        "Route every execution result to `sol`",
    )
    for phrase in forbidden:
        check(
            f"obsolete universal phrase absent: {phrase[:32]}",
            all(phrase not in text for text in texts.values()),
        )
    entrypoint_lines = sum(len(text.splitlines()) for name, text in texts.items() if name in {"using-superpowers", "model-routing", "sol-luna-orchestration"})
    check("core entrypoint line reduction", entrypoint_lines < 313, f"after={entrypoint_lines} observed_before=313")

    verification = texts.get("verification", "")
    check("verification preserves original symptom evidence", "Original symptom test passes" in verification)
    check("verification preserves E2E boundary", "E2E" in verification)
    check("verification freshness reuse", "A new message or handoff alone does not invalidate" in verification)
    check("verification checks artifact and environment", "artifact/version or digest" in verification and "environment/dependencies" in verification)
    check("verification rejects old message gate", "If you did not run verification in this message, do not claim tests passed." not in verification)
    check("verification rejects old full rerun gate", "Run the full command again." not in verification)


def validate_exclusion_contract() -> None:
    raw = ROUTING_TEST_PATH.read_text(encoding="utf-8") if ROUTING_TEST_PATH.is_file() else ""
    check("capabilities exclusion switch", "SkipCapabilities" in raw)
    check("capabilities exclusion has no implicit path test", "Test-Path $capability" not in raw)


def validate_stage_contracts(rules: dict[str, Any]) -> None:
    contracts = rules.get("stage_contracts", {})
    check("stage adapter", contracts.get("adapter") == "validation-standards")
    for stage in ("sdd", "ddd", "bdd"):
        contract = contracts.get(stage, {})
        check(f"{stage} contract exists", bool(contract))
        check(f"{stage} pass criteria", len(contract.get("pass_criteria", [])) >= 3)
        check(f"{stage} failure action", bool(contract.get("failure_action")))


def validate_supply_chain(rules: dict[str, Any]) -> None:
    supply = rules.get("supply_chain_policy", {})
    check("supply-chain decision", supply.get("decision") == "allow-core-only-with-standard-oss-notices")
    expected_controls = {
        "pin-version-or-commit",
        "no-latest",
        "preserve-license-and-notice-files",
        "review-transitive-dependencies-and-sbom",
        "disable-openspec-telemetry-before-use",
        "review-spec-kit-shell-workflows-before-execution",
        "run-skill-gatekeeper-before-third-party-skill-or-extension-intake",
    }
    actual_controls = set(supply.get("mandatory_controls", []))
    check("supply-chain controls", expected_controls <= actual_controls, str(sorted(expected_controls - actual_controls)))

    for command in ("specify", "openspec"):
        check(f"{command} not installed", shutil.which(command) is None)

    pattern = re.compile(r"^(openspec|spec-kit|cucumber|context-mapper|archunit)", re.IGNORECASE)
    candidate_dirs = [
        path.name
        for path in (CODEX_ROOT / "skills").iterdir()
        if path.is_dir() and pattern.match(path.name)
    ]
    check("no candidate OSS skills installed", not candidate_dirs, str(candidate_dirs))


def validate_route_graph(rules: dict[str, Any]) -> None:
    nodes = rules.get("workflow_nodes", [])
    routes = rules.get("route_rules", [])
    node_ids = [node.get("id") for node in nodes]
    route_ids = [route.get("id") for route in routes]
    check("workflow node IDs unique", len(node_ids) == len(set(node_ids)))
    check("route IDs unique", len(route_ids) == len(set(route_ids)))

    node_map = {node.get("id"): node for node in nodes}
    for node_id, node in node_map.items():
        allowed = node.get("allowed_agents", [])
        check(f"node {node_id} has owners", bool(allowed))
        check(f"node {node_id} owners unique", len(allowed) == len(set(allowed)))

    mismatches: list[str] = []
    for route in routes:
        route_id = route.get("id")
        selected = route.get("select", {})
        node_id = selected.get("workflow_node")
        check(f"route {route_id} node exists", node_id in node_map, str(node_id))
        if node_id not in node_map:
            continue
        allowed = set(node_map[node_id].get("allowed_agents", []))
        primary = selected.get("primary")
        support = selected.get("support", [])
        check(f"route {route_id} one primary", isinstance(primary, str) and bool(primary))
        check(f"route {route_id} support budget", isinstance(support, list) and len(support) <= 2)
        if primary not in allowed:
            mismatches.append(f"{route_id}: primary={primary} node={node_id}")
        for owner in support:
            if owner not in allowed:
                mismatches.append(f"{route_id}: support={owner} node={node_id}")

    check("route-to-node allowlist", not mismatches, "; ".join(mismatches))
    categories = rules.get("global_categories", {})
    categorized = any(
        "validation-standards" in values
        for values in categories.values()
        if isinstance(values, list)
    )
    check("validation adapter categorized", categorized)


def validate_map(manifest: dict[str, Any]) -> None:
    layers = manifest.get("routing_layers", {})
    for key in (
        "execution_policy",
        "direct_execution",
        "delegated_execution",
        "runtime_boundary",
        "validation_policy",
        "validation_tier_normalization",
        "stage_contracts",
        "supply_chain_policy",
        "evidence_policy",
        "domain_contract_precedence",
    ):
        check(f"map routing layer: {key}", bool(layers.get(key)))
    check(
        "map canonical source",
        "agent-routing-rules.yaml#execution_policy" in str(layers.get("execution_policy")),
    )
    check(
        "map validation family",
        "validation-standards" in manifest.get("agent_families", {}).get("architect-deep", []),
    )
    check("map Astra entry", manifest.get("routing_layers", {}).get("entry") == "astra")
    check("map effort source", "model_effort_policy" in str(manifest.get("routing_layers", {})))


def validate_model_registry(rules: dict[str, Any]) -> None:
    try:
        registry = json.loads(MODEL_REGISTRY_PATH.read_text(encoding="utf-8"))
        check("model registry JSON parse", isinstance(registry, dict))
    except Exception as exc:
        check("model registry JSON parse", False, repr(exc))
        registry = {}

    expected_roles = {"astra", "sol", "terra", "luna"}
    role_configs = registry.get("roles", {})
    check("central model roles", set(role_configs) == expected_roles, str(sorted(role_configs)))
    check(
        "model role families are explicit",
        {role: config.get("family") for role, config in role_configs.items() if isinstance(config, dict)}
        == {role: role for role in expected_roles},
    )
    catalog = registry.get("catalog", {})
    check("latest compatible selection", catalog.get("selection_policy") == "latest-compatible-model-in-role-family")
    check("catalog freshness limit", isinstance(catalog.get("max_age_hours"), int) and catalog["max_age_hours"] > 0)
    shared = registry.get("shared_capabilities", {})
    capability_contract = (
        "text" in shared.get("required_input_modalities", [])
        and shared.get("required_shell_type") == "unified_exec"
        and shared.get("require_apply_patch_tool") is True
        and shared.get("require_search_tool") is True
        and shared.get("required_multi_agent_version") == "v2"
    )
    check("central role capability checks", capability_contract)
    check("central model resolver exists", MODEL_RESOLVER_PATH.is_file())
    check("central model resolver tests exist", MODEL_RESOLVER_TEST_PATH.is_file())

    policy = rules.get("model_registry", {})
    check("route resolves role before delegated dispatch", policy.get("resolve_before_each_delegated_dispatch") is True)
    check("stale or unresolved role blocks dispatch", policy.get("unresolved_or_stale_catalog_action") == "block_dispatch_and_report")
    check("route names central registry", policy.get("canonical_source") == "skills/model-routing/model-registry.json")

    model_roles = set(role_configs)
    effort_policy = rules.get("model_effort_policy", {})
    role_refs: list[str] = []
    def collect_role_refs(node: Any) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                if key in {"model_role", "runtime_model_role", "default_runtime_role"} and isinstance(value, str):
                    role_refs.append(value)
                elif key in {"supported_model_roles"} and isinstance(value, list):
                    role_refs.extend(item for item in value if isinstance(item, str))
                collect_role_refs(value)
        elif isinstance(node, list):
            for value in node:
                collect_role_refs(value)
    collect_role_refs(effort_policy)
    collect_role_refs(rules.get("execution_policy", {}))
    check("routing model references use central role aliases", bool(role_refs) and set(role_refs) <= model_roles, str(sorted(set(role_refs) - model_roles)))
    check("effort policy points at role registry", effort_policy.get("model_role_source") == "model_registry.roles")

    active_sources = [
        RULES_PATH,
        MODEL_REGISTRY_PATH,
        CODEX_ROOT / "skills" / "using-superpowers" / "AGENT_ROUTER_PROMPT.md",
        CODEX_ROOT / "skills" / "sol-luna-orchestration" / "SKILL.md",
        CODEX_ROOT / "skills" / "sol-luna-orchestration" / "references" / "task-packet.md",
        CAPABILITY_REGISTRY_PATH,
        CODEX_ROOT / "capabilities" / "rohs-pdf-analysis" / "capability.json",
        CODEX_ROOT / "global-agent-map" / "global-agent-skill-relationship-map.json",
        CODEX_ROOT / "global-agent-map" / "global-agent-skill-relationship-map.md",
        CODEX_ROOT / "global-agent-map" / "README.md",
        CODEX_ROOT / "agents" / "architect-deep.toml",
        CODEX_ROOT / "agents" / "workflow-router.toml",
        CODEX_ROOT / "agents" / "supervisor-agent.toml",
        CODEX_ROOT / "skills" / "model-routing" / "SKILL.md",
        CODEX_ROOT / "skills" / "model-routing" / "references" / "agent-profiles" / "architect-deep" / "SKILL.md",
        CODEX_ROOT / "skills" / "sol-luna-orchestration" / "agents" / "openai.yaml",
        CODEX_ROOT / "capabilities" / "rohs-pdf-analysis" / "SKILL.md",
        USER_CAPABILITY_REGISTRY_PATH,
        CODEX_HOME / "capabilities" / "rohs-pdf-analysis" / "capability.json",
        CODEX_HOME / "capabilities" / "rohs-pdf-analysis" / "SKILL.md",
    ]
    pinned_pattern = re.compile(r"gpt-\d+(?:\.\d+)?-(?:astra|sol|terra|luna)", re.IGNORECASE)
    pinned_files = [
        str(path)
        for path in active_sources
        if path.is_file() and pinned_pattern.search(path.read_text(encoding="utf-8"))
    ]
    check("active routing and capability sources contain no model-version pins", not pinned_files, "; ".join(pinned_files))

    try:
        capability_schema = json.loads(CAPABILITY_SCHEMA_PATH.read_text(encoding="utf-8"))
        capability_registry = json.loads(CAPABILITY_REGISTRY_PATH.read_text(encoding="utf-8"))
        check("capability schema JSON parse", isinstance(capability_schema, dict))
        check("capability registry JSON parse", isinstance(capability_registry, dict))
    except Exception as exc:
        check("capability model-role contract parse", False, repr(exc))
        return

    schema_text = json.dumps(capability_schema)
    check("capability schema consumes model_role aliases", '"model_role"' in schema_text and '"model"' not in schema_text)
    capability_roles: list[str] = []
    def collect_capability_roles(node: Any) -> None:
        if isinstance(node, dict):
            value = node.get("model_role")
            if isinstance(value, str):
                capability_roles.append(value)
            for child in node.values():
                collect_capability_roles(child)
        elif isinstance(node, list):
            for child in node:
                collect_capability_roles(child)
    collect_capability_roles(capability_registry)
    check("capability registry uses model roles", bool(capability_roles) and set(capability_roles) <= model_roles | {"inherit-global"}, str(sorted(set(capability_roles) - model_roles - {"inherit-global"})))

    if USER_CAPABILITY_REGISTRY_PATH.is_file():
        try:
            user_registry = json.loads(USER_CAPABILITY_REGISTRY_PATH.read_text(encoding="utf-8"))
            capability_roles.clear()
            collect_capability_roles(user_registry)
            user_roles = list(capability_roles)
            check("user capability registry JSON parse", isinstance(user_registry, dict))
            user_model_pins = pinned_pattern.search(USER_CAPABILITY_REGISTRY_PATH.read_text(encoding="utf-8"))
            check("user capability registry uses role aliases", bool(user_roles) and set(user_roles) <= model_roles | {"inherit-global"})
            check("user capability registry has no model-version pins", user_model_pins is None)
            if USER_CAPABILITY_SCHEMA_PATH.is_file():
                user_schema = json.loads(USER_CAPABILITY_SCHEMA_PATH.read_text(encoding="utf-8"))
                user_schema_text = json.dumps(user_schema)
                check("user capability schema uses role aliases", '"model_role"' in user_schema_text and '"model"' not in user_schema_text)
            else:
                check("user capability schema is present", False, str(USER_CAPABILITY_SCHEMA_PATH))
        except Exception as exc:
            check("user capability registry validation", False, repr(exc))


def validate_skill() -> None:
    text = SKILL_PATH.read_text(encoding="utf-8")
    for section in (
        "## SDD contract",
        "## DDD contract",
        "## BDD contract",
        "## Evidence and recovery",
        "## Risk-tier normalization",
        "## Supply-chain controls",
        "## Self-check",
    ):
        check(f"skill section: {section[3:]}", section in text)


def main() -> int:
    for path in (RULES_PATH, ROUTER_PATH, MAP_PATH, SKILL_PATH):
        check(f"file exists: {path.name}", path.is_file(), str(path))

    rules = load_yaml()
    manifest = load_json()
    validate_toml()
    validate_policy(rules)
    validate_execution_policy(rules)
    validate_effort_policy(rules)
    validate_model_registry(rules)
    validate_route_scenarios(rules)
    validate_evidence_reuse()
    validate_entrypoints()
    validate_exclusion_contract()
    validate_stage_contracts(rules)
    validate_supply_chain(rules)
    validate_route_graph(rules)
    validate_map(manifest)
    validate_skill()

    failed = [entry for entry in CHECKS if not entry[1]]
    for name, passed, detail in CHECKS:
        suffix = f" | {detail}" if detail else ""
        print(f"{'PASS' if passed else 'FAIL'} | {name}{suffix}")
    print(f"SUMMARY | total={len(CHECKS)} passed={len(CHECKS) - len(failed)} failed={len(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
