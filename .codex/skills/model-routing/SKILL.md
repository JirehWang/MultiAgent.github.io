---
name: model-routing
description: Use after using-superpowers has classified a task and chosen the workflow, primary skill, support skills, or subagent plan. Maps each workflow family to a semantic agent profile; the canonical router assigns the runtime model and reasoning effort.
---

# Model Routing

After `using-superpowers` selects the workflow, apply `agent-routing-rules.yaml`.
[`model-registry.json`](model-registry.json) owns roles/capabilities; before delegated
dispatch, run `scripts/resolve_model.py`, record ID/catalog time, and block stale or
incompatible catalogs. Technical plans count as execution: Astra controls dispatch; Sol may
execute eligible high-complexity work after Luna/Terra do not fit and a policy signal is named.

## Semantic role and runtime split

1. Select the profile that best fits the artifact and domain contract.
2. Preserve its instructions, constraints, and verification expectations.
3. For a clear low-risk route with no explicit model request, keep execution with the current model and apply the
   direct evidence checks in the canonical YAML. If no-subagents/direct execution conflicts with the model request, retain the current runtime and report the limitation.
4. For explicit delegation, review, or model requests, high-risk or ambiguous work, material
   boundaries, or a stronger domain contract, apply `sol-luna-orchestration` and its packet. Astra
   controls the handoff; the selected executor works; every delegated packet has exactly
   one independent acceptance owner. The `acceptance_process` label means the assignment
   workflow, whose default decision maker is Sol; a qualified domain reviewer may
   be assigned instead when needed. The assigned owner alone decides pass/retry/rollback.

Luna is eligible when scope/output are explicit, ambiguity is low, work is repeatable or
batch-like, and aggregate volume materially improves cost, latency, or throughput. Terra is
the middle tier for bounded moderate work beyond Luna and targeted retries after named Luna
acceptance failures. Terra batch preparation must include preparation, Luna execution,
required acceptance, expected retry/rework, and dispatch overhead in a full-lifecycle estimate;
if the estimate is unavailable, do not assume Luna is cheaper. Explicit Sol requests take a
separate domain-gated branch with a distinct qualified acceptance owner. Automatic Sol handles
high-complexity technical reasoning, architecture, synthesis, or engineering after Luna and
Terra are not fit, a policy signal is named, and the task contract is resolved; Sol cannot accept its packet. Terra acceptance remains disabled pending
qualification and is limited to basic/standard work. Otherwise preserve the semantic profile
and resolve a concrete eligible worker runtime before dispatch; `inherit-global` is not
dispatchable, and unresolved runtime means `contract-invalid`. Delegated workers do not reroute.

Use `using-superpowers/agent-routing-rules.yaml#model_effort_policy`: Astra coordination,
Luna and Terra execution, and automatic Sol execution default to medium; qualified Terra
acceptance and the default acceptance runtime use high effort. All support low/medium/high/max;
explicit supported user effort wins within safety/domain contracts.

## Shared Profiles

Read the selected profile first. If absent, use the exact TOML or skill listed in `agent_profile_policy.missing_profile_sources`. Stop and report an unmapped role or missing source. Runtime roles are not profile names.

Resolve each semantic model role through its configured family. Sharing a model ID never shares a worker or grants acceptance authority. Preserve Sol's execution and review restrictions, dispatch a separate qualified reviewer with fresh context, and block if independence cannot be met. For delegated acceptance, pass every concrete primary and supporting executor ID to resolve_model.py with repeated --execution-model-id flags. Reject missing or incomplete lists. A separate session with the same model ID cannot accept. Do not include a control-only role among executors.

Each installed profile lives under `references/agent-profiles/<agent>/`:

- `PROFILE.md`: internal reference only. Read the selected profile on demand for the agent family's responsibility and trigger shape.
- `MODEL.md`: a reminder that profiles do not pin a runtime model or reasoning effort.

Choose the semantic profile first. Resolve model role and effort from the canonical policy,
route, and user request. Direct work inherits the current model; an explicit model request
uses the delegated branch unless higher-precedence no-subagents/direct preference conflicts,
then keep the current runtime and report the requested model unavailable. Delegated work
requires a concrete worker runtime in `dispatch_contract` before dispatch.
Agent TOML and profile files must not pin model or effort.

## Profile Map

| Workflow family | Profile |
| --- | --- |
| `using-superpowers`, `model-routing` | `workflow-router` |
| Tiny fast-track, simple Q&A, low-risk local edits | `general-light` |
| `test-driven-development`, `executing-plans`, `using-git-worktrees` | `code-worker` |
| `multi-agent-systems-architect`, `subagent-driven-development`, `dispatching-parallel-agents`, OSS library comparison and build-vs-buy (`oss-solution-scout` legacy label) | `architect-deep` |
| `api-contract-governance` | `api-contract-guardian` |
| `systematic-debugging`, `verification-before-completion`, `requesting-code-review`, `receiving-code-review` | `debug-reviewer` |
| `design-taste-frontend`, `redesign-existing-projects`, `web-design-polish`, `visual-qa`, `image-to-code`, `ui-ux-pro-max`, `minimalist-ui`, `industrial-brutalist-ui`, `high-end-visual-design`, `stitch-design-taste`, `hallmark`, GSAP skills | `frontend-visual` |
| `brandkit`, `imagegen-frontend-web`, `imagegen-frontend-mobile`, image generation planning, frontend image prompts | `creative-visual` |
| Documents, spreadsheets, presentations, PDFs, templates | `doc-ops` |
| `prompt-engineer`, `writing-skills`, `writing-plans`, `brainstorming`, skill/plugin authoring | `prompt-planner` |
| `regulation-lookup-comparator`, compliance, customer-control comparison | `compliance-deep` |
| `email-intelligence-engineer`, MIME/thread extraction | `extractor` |
| `supervisor-agent`, AWU governance, plan-vs-actual review, trajectory QA, completion gating | `supervisor-agent` |
| `project-delivery-governor` and governed multi-stage delivery ownership | `project-delivery-governor` |
| Personal-global tool, CLI, SDK/library, skill, plugin, agent bundle, MCP server, app connector, or extension fit/adoption decision (`personal-tool-evaluator`) | `general-light` |
| Pure third-party skill, MCP, prompt-pack, extension trust/security intake | `skill-gatekeeper` |
| Security audit, vulnerability review, exploitability, auth/session review, appsec | `security-auditor` |
| `finishing-a-development-branch`, release wrap-up, PR handoff | `release-helper` |

## Security Routing Notes

- `personal-tool-evaluator` is the sole primary for a personal-global adoption decision and maps to `general-light`. For a third-party proposal, add `skill-gatekeeper` as mandatory trust support; use `skill-gatekeeper` as primary only for a pure trust or security report.
- `skill-gatekeeper` is a mandatory pre-install and pre-enable gate for third-party skills, MCP servers, prompt packs, and agent bundles.
- `security-auditor` should receive security work only after scope, evidence standard, and safe-testing boundary have been framed by the chosen workflow node.

## Boundaries

Skill activation and initial routing happen in the current session model. Do not change
stored model or effort settings, agent assignments, plugins, MCP servers, or disabled
skills as part of routing. A user preference for no subagents keeps execution local while
retaining risk gates and disclosing any unavailable independent check.
