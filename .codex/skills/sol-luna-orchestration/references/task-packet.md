# Astra Multi-Model Task Packet and Acceptance Contract

The path remains `sol-luna-orchestration` for compatibility; Astra controls routing, packet
contracts, dispatch, and completion coordination. A selected worker may produce the technical
design or implementation artifact; the assigned acceptance owner decides pass/retry/rollback.

Use this packet only for delegated or independently reviewed work. Clear, bounded,
low-risk direct work uses the lighter evidence record in
`using-superpowers/agent-routing-rules.yaml`. Astra completes the packet before dispatch;
the executor cannot change its architecture or standards.

```yaml
architecture:
  objective: <observable outcome>
  decomposition: [<bounded slice>]
  dependencies: []

executor_selection:
  selected_executor_role: <luna | terra_batch_prep_plus_luna | terra_middle | terra_targeted_retry | sol_complex | selected semantic role>
  selected_runtime_model_role: <astra | luna | terra | sol | explicit_user_model>
  selected_runtime_model_id: <concrete ID returned by the central resolver, or explicit user-requested ID>
  supporting_runtime_model_roles: [<role aliases for selected supporting executors>]
  supporting_runtime_model_ids: [<concrete IDs returned by the central resolver>]
  execution_runtime_model_roles: [<all primary and supporting runtime role aliases>]
  execution_runtime_model_ids: [<all concrete primary and supporting runtime IDs>]
  model_catalog_fetched_at: <timestamp from the resolver result>
  selection_reason: <why this executor fits>
  luna_lifecycle_benefit:
    applicable: <true when Luna is selected; otherwise false>
    alternative_baseline: <same batch handled by the best eligible non-Luna route>
    estimate_unit: <cost, latency, throughput, or an explicitly named combined basis>
    estimated_components:
      terra_preparation: <estimate>
      luna_execution: <estimate>
      independent_acceptance: <estimate>
      expected_retries_or_rework: <estimate>
      dispatch_overhead: <estimate>
    expected_total: <estimate>
    material_benefit: <true|false|not_estimable>
    evidence_reference: <inputs or assumptions supporting the estimate>
  terra_eligibility:
    reusable_batch_preparation: <true|false>
    moderate_complexity_after_luna: <true|false>
    named_luna_acceptance_failure: <true|false>
    terra_not_assigned_as_acceptance_runtime_for_same_packet: <true|false>
  sol_eligibility:
    bounded_scope: <true|false>
    explicit_output: <true|false>
    high_complexity_technical_reasoning_design_or_implementation: <true|false>
    high_complexity_signal_present: <true|false>
    matched_high_complexity_signals: [<canonical policy signal ids>]
    task_scope_and_acceptance_contract_resolved: <true|false>
    technical_design_is_the_requested_deliverable: <true|false>
    luna_and_terra_not_fit: <true|false>
    sol_not_assigned_as_acceptance_runtime_for_same_packet: <true|false>
  luna_eligibility:
    bounded_scope: <true|false>
    explicit_output: <true|false>
    low_ambiguity: <true|false>
    repeatable_or_batch_like: <true|false>
    material_aggregate_workload_benefit: <true|false>

dispatch_contract:
  execution_required: <true|false>
  exemption: <none | control-only>
  runtime_overlay:
    mode: <luna-only | luna-with-terra-batch-prep | terra-middle | terra-targeted-retry | sol-complex | selected-semantic-runtime>
    controller: astra
    executor:
      agent_type: worker
      model_role: <role alias resolved by model-routing>
      model: <concrete resolved ID supplied to the runtime; inherit-global is not dispatchable>
      reasoning_effort: <inherit-global | low | medium | high | max>
    supporting_executors: [{ model_role: <role alias>, model: <concrete resolved ID> }]
    acceptance_owner: <acceptance_process | terra_qualified_reviewer | qualified_domain_reviewer>
    acceptance_owner_meaning: <acceptance_process resolves to the role assigned as the default acceptance runtime; the named runtime or qualified reviewer is the sole decision maker>
    acceptance_runtime:
      agent_type: worker
      model_role: <sol when owner is acceptance_process | terra when qualified and eligible | qualified reviewer role>
      model: <concrete resolved ID supplied to the runtime>
      reasoning_effort: high
    qualified_domain_reviewer_assignment:
      reviewer_id_or_agent: <required when acceptance_owner is qualified_domain_reviewer>
      domain_scope: <required qualification scope>
      qualification_evidence_reference: <required qualification evidence>
      availability_confirmed: <true|false; dispatch requires true>
    terra_acceptance_qualification:
      status: <pending | qualified | revoked>
      evidence_reference: <required when qualified>
      eligible_tiers: [<basic | standard>]
      eligibility_evaluated_against: executor_selection.execution_runtime_model_ids
    model_resolution_evidence:
      registry: skills/model-routing/model-registry.json
      resolver: skills/model-routing/scripts/resolve_model.py
      catalog_fetched_at: <same as executor_selection.model_catalog_fetched_at>
      capability_check: passed
    alternate_executor: <none | terra_middle_or_sol_complex_or_selected_semantic_executor_when_luna_ineligible>
  global_contract:
    validation_tier: <inherit-global | basic | standard | multi_stage | high_risk>
    required_gates: [<inherit-global | normalized gate>]
    required_artifacts: [<inherit-global | normalized artifact>]
    normalizer_source: validation_tier_normalization
    normalized: <true|false>
    applied_domain_contracts: [<every applicable stronger domain contract and its runtime/acceptance limits>]

ownership:
  allowed_paths: []
  forbidden_paths: []
  responsibility: <bounded responsibility>

constraints: []

acceptance_standards: # written by Astra before execution
  - id: <standard-id>
    requirement: <observable pass condition>
    required_evidence: <command output, artifact inspection, or test>

execution_return:
  changed_files: []
  produced_artifacts: []
  verification_evidence: []
  gaps: []

acceptance:
  owner: <must match dispatch_contract.runtime_overlay.acceptance_owner>
  decision_authority: assigned_acceptance_owner_only
  runtime: { agent_type: worker, model_role: <must match acceptance runtime role>, model: <must match resolved acceptance runtime ID>, reasoning_effort: high }
  qualified_reviewer_assignment_reference: <required when dispatch_contract owner is qualified_domain_reviewer>
  decision: <pass|retry|rollback>
  standard_results: []
  reasons: []
```

Dispatch rules:

- Astra completes global tier normalization after route selection and before delegated dispatch. The normalized `validation_tier`, `required_gates`, and `required_artifacts` are part of the dispatch contract.
- The worker must not modify the dispatch contract, its normalized tier, required gates or artifacts, applied domain contracts, or acceptance owner.
- Before dispatch, resolve every role alias and `inherit-global` value, including the selected semantic profile's runtime, through the central registry. Record the role, concrete ID, and catalog timestamp. If the catalog is stale or no permitted runtime passes the role capability checks, mark `contract-invalid`, block dispatch, and escalate; `inherit-global` never means Astra and is not dispatchable.
- `executor_selection.execution_runtime_model_ids` is the single list of every primary and supporting runtime; it must match the resolved IDs in the actual executor/supporting-executor fields. Keep the parallel role list for audit. Terra acceptance eligibility and acceptance-runtime disjointness are checked against the concrete ID list.
- When a delegated packet has `execution_required: true`, dispatch is rejected if any required dispatch-contract field is missing, including any required nested runtime or global-contract field.
- Every delegated packet receives exactly one independent acceptance owner. `acceptance_process` is the assignment/review workflow, not an agent identity; its default assigned decision maker uses the Sol role. The assigned runtime or named qualified domain reviewer alone returns `pass`, `retry`, or `rollback`; Astra coordinates delivery reporting and cannot override that decision.
- The acceptance runtime ID must differ from every ID in `executor_selection.execution_runtime_model_ids`; the top-level acceptance owner/runtime record must match the resolved dispatch overlay exactly. If the Sol role is an execution role in the packet, assign a distinct qualified reviewer, including qualified Terra only if its qualification and packet eligibility both pass. If no eligible distinct reviewer is available, block dispatch and escalate to Astra; do not substitute an unqualified reviewer or accept the packet in Astra's control role.
- Terra batch preparation is allowed only when its normalized schema/examples are reused across material batch volume and the estimated end-to-end benefit includes preparation, Luna execution, required independent acceptance, expected retries/rework, and dispatch overhead. A Luna packet must populate every `luna_lifecycle_benefit` estimate field and show material gain against the alternative baseline. If the full-lifecycle benefit cannot be estimated or is not material, route to the selected semantic/direct alternative; use Luna as the batch executor only after its complete estimate passes. Astra owns acceptance standards.
- Terra may execute bounded moderate-complexity technical work beyond Luna or a targeted retry after a named Luna acceptance failure. Sol may produce high-complexity technical reasoning, architecture, synthesis, technical decomposition, plans, or engineering after Luna and Terra are not fit, provided the packet names at least one canonical high-complexity signal, its task scope and acceptance contract are resolved, and Sol is not the acceptance role assigned to accept the packet.
- Terra acceptance is disabled until qualification evidence is recorded. Qualification requires a blind representative set, a fixed rubric and false-accept threshold declared before scoring, independent outcome scoring, a recorded basic/standard scope, and reviewer-owner signoff.
- Qualified Terra may accept only basic or standard work, never a high-risk packet, stronger domain contract, or its own execution packet. Otherwise assign the Sol role when Sol is not an execution role; if Sol executed, assign a named qualified domain reviewer or block dispatch when none is available.
- No executor may accept its own packet. If Sol executes, assign an acceptance owner distinct from Sol. Astra may dispatch a retry only from the assigned owner's findings; implementers never self-accept.
- Record every applicable stronger domain contract in `global_contract.applied_domain_contracts`, including runtime restrictions and acceptance requirements. A control-only request may explicitly declare `execution_required: false` with `exemption: control-only`; that exemption does not authorize production execution and must be recorded in the packet.

Luna, Terra, and Sol implementers may report facts and gaps, never acceptance on
their own work. The single assigned independent acceptance owner applies each standard and owns the decision. Direct work must still record source or input inspection,
relevant behavior/output verification, current artifact or answer identity, environment
and dependency fingerprint, and verification scope.

## Child Packet Handoff

SDD uses this packet schema for every child; it does not introduce a child schema or
dependency.

- Before delegated dispatch, Astra validates the parent contract and completes global validation
  normalization. The child receives the normalized contract with no silent downgrade.
- The child clones the parent's complete `dispatch_contract` exactly:
  `execution_required`, `runtime_overlay`, and `global_contract`. The child may narrow
  only `objective`, `decomposition`, `ownership`, `constraints`, and
  `acceptance_standards`; it cannot rewrite runtime, `validation_tier`, gates,
  artifacts, or `acceptance_owner`.
- A missing or invalid parent or child contract is `contract-invalid`; escalate and do
  not apply defaults.
- Implementer returns execution evidence only. The assigned acceptance owner (Sol under the default acceptance process, qualified Terra when eligible, or a named qualified domain reviewer) returns the `pass`/`retry`/`rollback` decision. The manager owns recomposition and delivery integration, but cannot replace or override that acceptance decision.
- Keep child decomposition bounded. Dispatch children serially when they share a file.
