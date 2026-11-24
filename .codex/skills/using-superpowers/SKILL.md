---
name: using-superpowers
description: Use when starting a substantive task or choosing between a lightweight, standard, or governed workflow. Route to the smallest safe workflow before loading specialist skills.
---

# Superpowers Router

Choose the smallest workflow that protects correctness. The canonical routing YAML is
the detailed policy source. Apply `ANTI_OVERENGINEERING_POLICY.md` before adding
dependencies, abstractions, agents, or workflow stages.

## Route shape

1. Identify the artifact, domain signals, and workflow node; check for a narrow specialist.
2. Honor explicit model, delegation, review, or no-subagent preferences within stronger
   safety and domain rules.
3. Choose one semantic primary, up to two supports, a compression policy, and the next
   workflow node; normalize the validation tier after route selection.
4. For substantive code changes/reviews and long-lived software design, load the
   `architecture-review` overlay before implementation/finalizing design. It begins with
   impact/reuse triage; Goldfish is read-only and runs only at the existing grill threshold
   or on explicit independent review. Use the baseline Zoom Out, Comprehension, and Design
   Critic lenses, then only conditional roles matched by impact and artifact requirements.
   Goldfish does not replace the production executor or acceptance owner.
5. For substantive routing, `workflow-router` may call Jev once when configured; Jev is
   advisory, fail-open, and never replaces native rules or Astra's final route authority.
6. Verify the result against the applicable evidence scope before reporting completion.

`execution_required: false` is for clarification, routing, child-packet decomposition with no
user-facing technical plan/design, approval/rejection, verification judgment, or status. A substantive
technical plan, architecture, analysis, or other work product requires execution.

## Direct execution

Clear, bounded, low-risk work may stay with the current model. Explicit model requests use
the delegated model branch unless higher-precedence no-subagents/direct execution conflicts;
then keep the current runtime and report the limitation. Inspect sources or inputs, verify
the result, and tie evidence to the current artifact, environment, dependencies, and scope.
Independent review is not required by default. Route directly only when risk, ambiguity,
cross-boundary impact, and domain rules allow; an explicit no-subagents preference keeps
execution local, with safeguards preserved and any unavailable review disclosed.

## Delegated execution

Use `sol-luna-orchestration` when delegation, review, a model, risk, ambiguity, boundary, or domain rules require it. Astra owns route, packet/gates, outcome standards, and dispatch; it
does not author delegated technical design or plans. Sol may produce eligible high-complexity
architecture, analysis, synthesis, decomposition, or engineering after Luna/Terra do not fit and a policy signal is named.
Each packet has one independent acceptance owner; `acceptance_process` defaults to Sol
when Sol did not execute. Qualified Terra may replace it only for eligible basic/standard work
after blind qualification and if Terra did not execute or assist.

Use Luna for eligible repeatable volume only when full-lifecycle benefit is material after
preparation, execution, required acceptance, expected retries/rework, and dispatch overhead.
Terra handles bounded moderate work or a named Luna retry; reusable batch prep needs a
supporting full-lifecycle estimate. Automatic Sol handles eligible high-complexity technical
reasoning, design, synthesis, or engineering after Luna and Terra do not fit. An explicit
model request is a separate domain-gated branch. Otherwise preserve the semantic
role and resolve it to a concrete eligible worker model before dispatch; if unresolved,
mark `contract-invalid` and escalate. If Sol executed and no distinct qualified reviewer
is available, block dispatch. Delegated workers do not reroute or self-accept.

Resolve delegated roles with `model-routing/scripts/resolve_model.py`; record ID/time and block stale or incompatible catalogs.

## Validation ladder

Assign the lowest tier covering observed risk:

- `basic`: simple questions, documentation, and mechanical edits; basic correctness.
- `standard`: narrow behavior changes; lightweight SDD, the strongest practical test, and
  completion verification.
- `multi_stage`: multiple modules, APIs, persistence, journeys, or services; SDD,
  applicable DDD/BDD, tests, integration/E2E, and completion verification.
- `high_risk`: payment, authorization, compliance, regulated data, security, or high
  consequence; SDD → DDD → BDD → TDD plus review and domain gates.

Normalize with `high_risk > multi_stage > standard > basic`. Never skip a required gate;
record gaps, remaining risk, and escalation owner. Use `validation-standards` for
multi-stage/high-risk contracts. Keep the adapter tool-neutral, pin approved references,
preserve notices, and review third-party extensions. Use Antigravity only when requested.

## Specialist and trust boundaries

Capability matches add overlays without replacing the global skill pool. Stronger domain
contracts override global defaults; preserve runtime and acceptance limits, including the
known RoHS Luna-low-only, no-alternate, and independent acceptance requirements.

Route personal-global tool, skill, plugin, agent, MCP, SDK, or connector adoption to
`personal-tool-evaluator`; add `skill-gatekeeper` for third-party proposals. A `YES` only
permits a separately requested global action, `TRY LOCALLY FIRST` stays local, and `NO`
stops adoption pending explicit override or new evidence.

## Evidence and references

Reuse evidence only while artifact/digest, environment/dependencies, scope, completeness,
and applicability are unchanged. Changed or incomplete evidence, a new symptom, or a
scope mismatch requires the relevant checks again; a message or handoff alone does not.

Read `agent-routing-rules.yaml` for routing, runtime, risk, evidence, and domain rules;
read `AGENT_ROUTER_PROMPT.md` for the classifier contract; read `LANGGRAPH_AGENT_ROUTING.md`
only when node boundaries are unclear. Model and effort defaults come from
`agent-routing-rules.yaml#model_effort_policy`; record the concrete model, effort, and
reason in delegated packets.

Common next skills: `brainstorming` for unclear creative direction, `writing-plans` for a
needed plan, `test-driven-development` for behavior changes, `systematic-debugging` for
unexplained failures, `verification-before-completion` for completion proof, and
`subagent-driven-development` only for bounded decomposition. Do not reduce safety,
validation, accessibility, or essential verification to save context.
