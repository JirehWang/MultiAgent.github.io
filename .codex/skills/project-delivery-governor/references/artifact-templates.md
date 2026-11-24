# Artifact Templates

## Architecture SSOT

```md
# Architecture SSOT

## Objective
- 

## Project Boundary
- 

## Main Subsystems
- 

## Entry Points
- 

## Integration Edges
- 

## Trusted Assumptions
- 

## Open Risks
- 
```

## Task Wall

```md
# Task Wall

| ID | Title | Owner | Status | Depends On | Validation Tier | Required Gates | Acceptance Owner and Runtime | State Gate Evidence | Verification Target | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T1 |  |  | queued |  |  |  | independent acceptance |  |  |  |
```

Recommended statuses:

- `queued`
- `active`
- `blocked`
- `parked`
- `ready-for-verification`
- `done`

## Blocker Parking

```md
# Blocker Parking

| ID | Blocked Task | Cause | Evidence | Original Packet | Dispatch Contract | Validation Tier | Required Gates | Required Artifacts | Unblock Condition | Re-entry Condition | Re-entry Tier | Next Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B1 |  |  |  |  |  |  |  |  |  |  |  |  |
```

## State Gate

```md
# State Gate

## Target
- 

## Acceptance decision
- decision: `PASS` / `RETRY` / `ROLLBACK`
- rationale:

## Contract integrity
- parent `dispatch_contract` inherited:
- global normalizer result:
- local downgrade detected: no
- runtime model and acceptance owner changed by governor: no

## Required evidence
- artifact exists:
- required verification ran:
- blocker notes updated:
- task wall synchronized:
- ssot impact recorded:
- acceptance result recorded:
- contract integrity evidence:

## Decision
- promotion: allowed only after the assigned acceptance owner returns `PASS` with complete required evidence; blocked when it returns `RETRY` or `ROLLBACK`
- reason:
```
