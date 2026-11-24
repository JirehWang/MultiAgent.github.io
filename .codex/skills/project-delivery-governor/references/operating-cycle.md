# Operating Cycle

## Purpose

Use this reference when running the governor as the top-level project delivery owner.

## Cycle

1. refresh project objective
2. refresh architecture SSOT
3. refresh task wall
4. scan blocker parking
5. choose next ready task
6. perform the contract handoff before route or execute:
   - clone the parent `dispatch_contract`, including `execution_required`, `runtime_overlay`, and `global_contract`
   - normalize new risk with the global normalizer; escalation is allowed, but local downgrade is not
   - Astra/global routing resolves the worker runtime and acceptance owner; the governor verifies and carries those assignments forward without replacing them
   - build the child packet without replacing the inherited contract
   - dispatch only through Astra's packet after checking Luna, Terra, and Sol eligibility in the global policy
7. route or execute the child task under Astra's handed-off contract; the governor does not select or replace its runtime
8. send the child result through the already assigned acceptance owner's review path; the governor does not select or replace that owner
9. apply the state gate; a `RETRY` or `ROLLBACK` outcome never promotes task or milestone state
10. update governance artifacts and promote only after the assigned acceptance owner returns `PASS` with complete state-gate evidence
11. loop or escalate

## Artifact Meanings

- architecture SSOT: the current project boundary, subsystem map, entry points, delivery objective, and assumptions the workflow is allowed to trust
- task wall: the active board of executable units
- blocker parking: blocked units with evidence, unblock condition, and re-entry rule
- state gate: the proof threshold required before status promotion
- dispatch contract: the inherited Astra packet contract that binds execution, runtime overlay, global tier normalization, gates, artifacts, and independent acceptance

## Delegation Rule

Delegate local work freely, but do not delegate the responsibility for:

- choosing the next task
- determining blocker parking state
- deciding whether a state transition is allowed
- maintaining the SSOT

## Promotion Rule

Promote task or milestone state only when:

- the target artifact exists
- required checks were actually run
- blockers were updated
- task wall status is synchronized
- architecture impact was recorded if relevant
- the child retained the parent dispatch contract and contract integrity evidence is present
- acceptance returned `PASS`; `RETRY` or `ROLLBACK` is a non-promotion outcome
