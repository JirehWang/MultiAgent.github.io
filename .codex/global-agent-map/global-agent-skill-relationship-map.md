# Global Agent And Skill Relationship Map

Updated: 2026-12-01
Scope: repository-local agent and skill topology derived from .codex/agents and .codex/skills
Purpose: repository-local relationship reference for future sessions

## Role

This map explains the current global control plane:
- how requests enter the system
- which routing skills choose workflow and specialist ownership
- which semantic agent profiles describe routed work under the global runtime overlay
- which skill families map to which agent families
- when clear low-risk work may execute directly and when delegated review is required

## Source Of Truth

- Repository agents: .codex/agents
- Repository skills: .codex/skills
- Key routing files:
  - .codex/skills/using-superpowers/SKILL.md
  - .codex/skills/sol-luna-orchestration/SKILL.md
  - .codex/skills/using-superpowers/agent-routing-rules.yaml
  - .codex/skills/using-superpowers/AGENT_ROUTER_PROMPT.md
  - .codex/skills/using-superpowers/COMPRESSION_POLICY_ROUTING.md
  - .codex/skills/using-superpowers/MCP_ROUTING_POLICY.md
  - .codex/skills/validation-standards/SKILL.md
  - .codex/skills/model-routing/SKILL.md
  - .codex/skills/model-routing/model-registry.json
  - .codex/skills/model-routing/scripts/resolve_model.py
  - .codex/agents/workflow-router.toml

## Topology

mermaid
flowchart TD
    U["User Request"]
    AST["Astra route/contract/dispatch control; completion coordination; final route authority"]
    WR["workflow-router agent"]
    JEV["Jev optional typed route/review signal"]
    US["using-superpowers skill"]
    AR["agent-routing-rules.yaml"]
    PTE["personal-tool-evaluator skill"]
    MR["model-routing skill"]
    SLO["sol-luna-orchestration"]
    DX["Current model direct execution"]
    LP["Luna repeatable batch execution"]
    TP["Terra batch preparation / moderate execution / targeted retry"]
    SX["Sol high-complexity technical analysis/design/plans/engineering"]
    SE["Selected semantic role with concrete worker runtime"]
    EM["Explicit user model runtime, subject to domain limits"]
    AA["Mandatory delegated acceptance assignment: exactly one owner"]
    TA["Qualified Terra reviewer: basic/standard after qualification and when Terra did not execute"]
    TR["Default Sol acceptance runtime when Sol did not execute"]
    QD["Qualified domain reviewer when Sol executed or domain requires it"]
    BL["Blocked; Astra escalates when no distinct qualified reviewer is available"]

    GA["general-light agent"]
    CW["code-worker agent"]
    AD["architect-deep agent"]
    ACG["api-contract-guardian agent"]
    DR["debug-reviewer agent"]
    FV["frontend-visual agent"]
    CV["creative-visual agent"]
    DO["doc-ops agent"]
    PLO["ppt-layout-reasoning overlay"]
    PP["prompt-planner agent"]
    CD["compliance-deep agent"]
    EX["extractor agent"]
    SG["skill-gatekeeper agent"]
    SA["security-auditor agent"]
    RH["release-helper agent"]
    DV["devotional-orchestrator agent"]
    SV["supervisor-agent"]

    U --> AST
    AST --> WR
    WR -. optional preflight .-> JEV
    JEV -. advisory signal .-> WR
    WR --> AST
    AST --> US
    US --> AR
    AR -->|direct low risk| DX
    AR -->|delegated or reviewed| PTE
    AR -->|delegated or reviewed| MR
    MR --> SLO
    SLO -->|eligible repeatable volume| LP
    SLO -->|bounded moderate work or named Luna retry| TP
    SLO -->|high complexity after Luna and Terra are not fit| SX
    SLO -->|eligible semantic fallback| SE
    SLO -->|explicit user model| EM
    TP -->|optional reusable preparation, then Luna executes| LP
    LP -->|execution evidence| AA
    TP -->|execution evidence| AA
    SX -->|execution evidence| AA
    SE -->|execution evidence| AA
    EM -->|execution evidence| AA
    AA -->|qualified, eligible, distinct Terra owner| TA
    AA -->|default route, Sol is not an execution runtime| TR
    AA -->|Sol executed and Terra is ineligible, or domain requires a reviewer| QD
    AA -->|no distinct qualified reviewer is available| BL
    TA -->|pass/retry/rollback| AST
    QD -->|acceptance decision| AST
    TR -->|pass/retry/rollback| AST
    BL -->|blocked contract and escalation| AST

    MR -. semantic role .-> GA
    PTE -. semantic role .-> GA
    PTE -. third-party trust support .-> SG
    MR -. semantic role .-> CW
    MR -. semantic role .-> AD
    MR -. semantic role .-> ACG
    MR -. semantic role .-> DR
    MR -. semantic role .-> FV
    MR -. semantic role .-> CV
    MR -. semantic role .-> DO
    PLO -. required overlay .-> DO
    MR -. semantic role .-> PP
    MR -. semantic role .-> CD
    MR -. semantic role .-> EX
    MR -. semantic role .-> SG
    MR -. semantic role .-> SA
    MR -. semantic role .-> RH
    MR -. semantic role .-> DV
    MR -. semantic role .-> SV


## Control Plane

### 1. Entry and intent routing

- Astra owns route authority, task and dispatch contracts, workflow decomposition boundaries, measurable outcome standards, and completion coordination. It does not author substantive delegated technical designs or implementation plans; the assigned acceptance owner alone decides whether a packet passes.
- Sol may produce high-complexity technical analysis, architecture options, tradeoff synthesis, technical decomposition, implementation plans, and engineering as a bounded worker. Sol cannot choose or change the route, packet contract, dispatch, gates, or acceptance decision.
- workflow-router is a lightweight advisory classifier; it returns a route to Astra
  and does not execute production work.
- When a substantive request needs routing and TYPESAFE_API_KEY is available,
  workflow-router may call Jev once with a one-line synopsis. Jev adds advisory route
  and review signals; human_review stays a gate, failures fall back to native routing,
  and Astra retains final route authority.
- using-superpowers is the first routing skill it relies on.
- using-superpowers decides:
  - fast-track vs full workflow
  - artifact type
  - domain signals
  - exactly one primary agent or workflow owner
  - optional support agents
  - compression policy
  - next workflow node
  - whether execution_required is true

When execution is required, the router chooses a direct or delegated boundary. Clear,
bounded, low-risk work may stay in the current model after source/input inspection and
relevant verification. Explicit delegation or review, high-risk or ambiguous work,
material cross-boundary changes, and stronger domain contracts use the delegated path.
An explicit no-subagents preference keeps work local while retaining applicable checks
and disclosing any unavailable independent review.

### 2. Workflow and model routing

- model-routing runs after using-superpowers.
- model-routing maps the chosen workflow family to a semantic role profile.
- Model roles and their capability requirements have one source in .codex/skills/model-routing/model-registry.json. Before delegated dispatch, resolve_model.py reads the current Codex catalog, selects the newest compatible model for that role, and records the resulting ID and catalog timestamp. Routing rules and skills name roles only; a stale catalog or failed capability check blocks dispatch.
- sol-luna-orchestration is retained as the compatibility path for Astra, Luna, Terra, and Sol task orchestration, with a separate acceptance owner for every delegated or independently reviewed packet.
- The current routing pattern is:
  - classify first
  - choose the narrowest specialist when possible
  - choose direct execution for clear low-risk work when its guards pass
  - otherwise choose a workflow skill and delegated boundary
  - preserve the selected custom agent family as a semantic role contract
  - dispatch Luna for bounded, explicit, low-ambiguity repeatable work when aggregate full-lifecycle benefit remains material after preparation, execution, required acceptance, expected retries/rework, and dispatch overhead
  - optionally use Terra once to prepare reusable batch context only when the complete lifecycle estimate shows material benefit; Luna executes only after that estimate passes
  - use Terra for bounded moderate-complexity work beyond Luna or a targeted retry after Luna fails a named acceptance standard
  - estimate Luna batch value across the whole lifecycle, including Terra preparation, Luna execution, required acceptance, expected retry/rework, and dispatch overhead
  - use automatic Sol for bounded high-complexity technical reasoning, architecture, synthesis, decomposition plans, or engineering only after Luna and Terra are not fit, the task/acceptance contract is resolved, at least one canonical complexity signal is recorded, and Sol is not assigned to accept the packet; honor explicit model requests as a domain-gated branch unless higher-precedence no-subagents/direct execution conflicts
  - preserve the selected semantic role, but resolve it to a concrete eligible worker runtime before dispatch; inherit-global is not dispatchable
  - assign exactly one independent acceptance owner to every delegated packet; qualified Terra may accept only eligible basic or standard work after blind qualification evidence is recorded and only if Terra did not execute or assist on that packet
  - the acceptance_process label is the review assignment workflow; Sol is its default decision runtime when Sol did not execute. If Sol executed, use a distinct qualified reviewer or block and escalate
  - never let an executor accept its own packet; preserve all required domain and validation gates

The canonical model and effort policy is using-superpowers/agent-routing-rules.yaml#model_effort_policy; its role targets resolve through .codex/skills/model-routing/model-registry.json:
Astra defaults to medium, Luna and Terra execution default to medium, high-complexity Sol
execution defaults to medium, and independent acceptance defaults to Sol at high.
Terra acceptance also uses high effort but is disabled until qualified for basic/standard
work; all support low, medium, high, and max.
Explicit supported user effort choices win within safety and domain contracts. Packets record
the selected model, effort, and reason.

Delegated lane sizing remains one worker for normal tasks, two to three for independent
slices, and up to four only for independent read-only work. User-visible delegation and
model choices require explicit authorization in the current request.

### SDD child-dispatch boundary

- subagent-driven-development routes to architect-deep as the semantic architecture and decomposition profile; the profile does not pin a production runtime.
- Every SDD child clones the parent dispatch_contract exactly for execution_required, runtime_overlay, and global_contract.
- SDD has no separate child runtime lane. For delegated children, the inherited contract selects eligible Luna, Terra, high-complexity Sol (including technical design/planning artifacts), or the selected semantic role resolved to a concrete eligible worker model; it preserves runtime, tier, gates, artifacts, domain contracts, and acceptance owner. No executor can execute and accept the same packet.
- A missing or invalid parent or child contract is contract-invalid; escalate; no defaults. Architect-deep is not thereby a production worker or acceptance owner.

The architecture-review overlay also applies to substantive software-design proposals that may
set long-lived ownership, public/shared contracts, data, deployment, or external-integration
boundaries, including greenfield designs. It keeps the existing 0–2 / 3–5 / 6–10 grill thresholds.
Goldfish runs only for a focused/full grill or an explicit independent design-review request, with
fresh-context read-only baseline Zoom Out, Comprehension, and Design Critic lenses plus only
the conditional roles selected by impact dimensions and artifact requirements. API, security, and
compliance reviewers remain separate domain gates; the Goldfish stage preserves the production
executor and acceptance owner.

### 3. Governance gates

- Requests to evaluate, add, install, enable, promote, or connect a tool, CLI, SDK/library, skill, plugin, agent bundle, MCP server, app connector, or extension in the personal global environment route first to personal-tool-evaluator; no explicit $ invocation is required.
- personal-tool-evaluator is the sole primary for personal-global fit. A third-party proposal adds skill-gatekeeper as mandatory trust support; a pure trust or security report stays skill-gatekeeper primary.
- YES may continue only to a separately requested global action. TRY LOCALLY FIRST is project/local/sandbox only. NO stops global adoption until an explicit user override or materially new evidence.
- Ordinary usage help, documentation, debugging, and project-local dependency installation stay outside this route unless global promotion is requested.
- skill-gatekeeper is mandatory before third-party skill or MCP install/enable decisions.
- security-auditor owns security work once scope and safe-testing boundaries are framed.
- security-scan-contract supplies the scope, evidence, coverage, remediation, and re-scan contract for security work.
- verification-before-completion is the completion proof gate.
- requesting-code-review and receiving-code-review sit in the review lane, not in the execution lane.

### 4. Risk-proportional validation ladder

- Basic tasks require a basic correctness check.
- Standard single-module behavior changes require lightweight SDD, TDD or the strongest practical test, and completion verification.
- Multi-stage work involving multiple modules, APIs, databases, user journeys, or cross-service boundaries requires SDD, applicable DDD/BDD, TDD, and integration or E2E verification.
- High-risk work involving payment, authorization, compliance, security, regulated data, or high consequence requires the complete SDD -> DDD -> BDD -> TDD chain plus review and security/domain gates.
- Missing evidence must be recorded as a gap with remaining risk; it cannot be silently bypassed.
- Validation tier is normalized after route selection with precedence high_risk > multi_stage > standard > basic; the workflow owner remains unchanged.

### 5. Evidence freshness

- Completion evidence names the current artifact or answer, version or digest,
  environment and dependencies, verification scope, and completeness.
- Reuse is valid only while those inputs remain unchanged and the result is complete and
  applicable. Changed artifacts or environments, failed or incomplete evidence, new
  symptoms, and scope mismatches require the relevant checks again.
- A message or handoff alone does not invalidate otherwise applicable evidence.
- Stronger domain contracts override global defaults, including the known RoHS
  Luna-low-only, no-alternate execution rule with its required independent acceptance.

### 6. Approved validation standards adapter

- validation-standards is the local tool-neutral adapter for SDD, DDD, and BDD contracts.
- SDD follows the Spec Kit core artifact shape without requiring Spec Kit installation.
- DDD follows Context Mapper concepts and uses ArchUnit/ArchUnitNET-style structural checks when the project supports them.
- BDD follows Gherkin scenarios with the project's native runner; Cucumber is not forced when another runner is already in use.
- Only official core references are allowlisted. Community extensions, presets, workflows, schemas, and third-party skills require skill-gatekeeper review.
- Supply-chain controls include version pinning, no latest, OSS notice preservation, SBOM/dependency review, OpenSpec telemetry disablement, and Spec Kit shell-workflow review.
- The adapter ships a read-only smoke test that verifies route-to-node allowlists, tier normalization, stage contracts, map consistency, and third-party installation state.

## Agent Families

| Agent | Main role |
| --- | --- |
| workflow-router | top-level routing and workflow classification |
| general-light | tiny fast-track tasks, low-risk local work, and personal-global tool-fit decisions |
| code-worker | implementation, TDD, plan execution, worktrees |
| architect-deep | architecture, decomposition, multi-agent design, OSS scouting |
| api-contract-guardian | cross-app API contract and graph-based architecture conformance |
| debug-reviewer | debugging, verification, review, regression analysis |
| frontend-visual | frontend implementation and visual QA |
| creative-visual | image generation planning and visual concept work |
| doc-ops | documents, spreadsheets, slides, PDFs |
| prompt-planner | prompts, docs, plans, brainstorming, skill/plugin authoring |
| compliance-deep | compliance and regulation comparison |
| extractor | email and thread extraction |
| skill-gatekeeper | extension trust and intake review |
| security-auditor | security audit and exploitability review |
| release-helper | branch finishing and release wrap-up |
| devotional-orchestrator | staged Bible exegesis, theology, formation, and presentation routing |
| supervisor-agent | QA governance, plan-vs-actual review, trajectory checks, and completion gating |

## Skill To Agent Mapping

### Router and routing support

- using-superpowers -> workflow-router
- model-routing -> workflow-router
- sol-luna-orchestration -> Astra route/contract/dispatch control / Luna eligible aggregate-workload execution / Terra batch preparation, moderate technical execution, and named retry / Sol high-complexity technical analysis, design, plans, engineering, and default independent acceptance

### Fast-track and basic execution

- tiny fast-track work -> general-light
- test-driven-development -> code-worker
- executing-plans -> code-worker
- using-git-worktrees -> code-worker

### Architecture and orchestration

- project-loop-builder -> workflow-router / architect-deep
- multi-agent-systems-architect -> architect-deep
- validation-standards -> architect-deep / prompt-planner

### API contracts and architecture conformance

- api-contract-governance -> api-contract-guardian
- API implementation routes retain test-driven-development as primary and add api-contract-governance as support for pre/post-change contract checks.
- api-contract-guardian prefers the already-enabled codebase_memory MCP; codegraph is optional for symbol-level traces when available.
- Code-derived graphs show observed implementation relationships. Conformance requires comparison with declared architecture rules and API contracts; missing intent or graph coverage is reported as UNKNOWN.
- subagent-driven-development -> architect-deep
- dispatching-parallel-agents -> architect-deep
- oss-solution-scout -> architect-deep

### Debug, review, verification

- systematic-debugging -> debug-reviewer
- verification-before-completion -> debug-reviewer
- requesting-code-review -> debug-reviewer
- receiving-code-review -> debug-reviewer

### Frontend and design

- design-taste-frontend -> frontend-visual
- redesign-existing-projects -> frontend-visual
- web-design-polish -> frontend-visual
- visual-qa -> frontend-visual
- image-to-code -> frontend-visual
- ui-ux-pro-max -> frontend-visual
- minimalist-ui -> frontend-visual (optional visual overlay)
- industrial-brutalist-ui -> frontend-visual (optional visual overlay)
- high-end-visual-design -> frontend-visual (optional visual overlay)
- stitch-design-taste -> frontend-visual (Stitch-specific visual/export overlay)
- hallmark -> frontend-visual
- GSAP skills (gsap-core, gsap-react, gsap-frameworks, gsap-performance, gsap-plugins, gsap-scrolltrigger, gsap-timeline, gsap-utils) -> frontend-visual
- modern-web-guidance -> code-worker or frontend-visual as an optional host-managed technical overlay for qualifying browser-side implementation; keep the selected primary owner
- brandkit -> creative-visual
- imagegen-frontend-web -> creative-visual
- imagegen-frontend-mobile -> creative-visual

### Documents and planning

- document and spreadsheet work -> doc-ops
- presentation layout and slide review -> doc-ops with ppt-layout-reasoning required overlay
- ppt-layout-reasoning -> doc-ops (load before slide planning or editing)
- prompt-engineer -> prompt-planner
- writing-skills -> prompt-planner
- writing-plans -> prompt-planner
- brainstorming -> prompt-planner

### Specialists and gates

- email-intelligence-engineer -> extractor
- compliance work -> compliance-deep
- personal-tool-evaluator -> general-light for personal-global fit and adoption decisions
- third-party personal-global trust -> skill-gatekeeper as mandatory support; pure third-party trust/security intake -> skill-gatekeeper primary
- security audit and exploitability -> security-auditor
- security-scan-contract -> security-auditor
- finishing-a-development-branch -> release-helper
- devotional capability skills -> devotional-orchestrator
- supervisor-agent skill and QA-first governance -> supervisor-agent
- project-delivery-governor skill -> task-wall, blocker, architecture SSOT, and state-gate ownership; execution uses the inherited concrete runtime and acceptance contract (no dedicated agent profile)
- git-version-management -> release-helper for finishing, otherwise general-light or code-worker

### Host-managed web guidance

- The repository does not bundle the `modern-web-guidance` plugin. Load it by skill name only when the host provides it; do not add a fake local entrypoint or vendor its source.
- Use it before qualifying HTML, CSS, client-side JavaScript, or browser-platform API implementation. Skip backend/database work, infrastructure/scripts, routine tooling or test-only work, trivial copy/rename, third-party documentation, and framework/package documentation.
- If the plugin is absent or returns no relevant guide after its documented retry, use official platform documentation through already available approved tools. If current documentation is unavailable or network access is not approved, record the gap and continue with project guidance; do not install or enable the plugin as part of repository work.
- Use generic platform queries and omit project names, source content, secrets, and customer data. The plugin documentation reports anonymous query and guide-ID telemetry; it says raw prompts are not collected and `DISABLE_TELEMETRY=1` opts out. Telemetry configuration remains host-managed.
- Framework/package documentation continues to follow the Context7 and official-documentation order in `MCP_ROUTING_POLICY.md`.

## Practical Read Order For Future Sessions

When a future session needs to rebuild understanding quickly, use this order:

1. Read global-agent-skill-relationship-map.md
2. Read .codex/agents/workflow-router.toml
3. Read .codex/skills/using-superpowers\SKILL.md
4. Read .codex/skills/using-superpowers\agent-routing-rules.yaml
5. Read .codex/skills/model-routing\SKILL.md
6. Read .codex/skills/sol-luna-orchestration\SKILL.md only if the route is delegated or independently reviewed



session runtime source by itself. The C: skills and agents paths are junctions to
the repository-local .codex packages.

## Refresh Trigger

Refresh this map when any of these change:
- a new file is added under .codex/agents
- a new top-level skill is added under .codex/skills
- using-superpowers routing files change
- .codex/skills/model-routing/SKILL.md changes
- .codex/skills/sol-luna-orchestration/SKILL.md changes
- a custom agent changes role or routing contract
- host-managed web guidance routing or fallback behavior changes
