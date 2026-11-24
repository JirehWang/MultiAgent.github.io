---
name: sol-luna-orchestration
description: Use for substantive work requiring Astra routing and dispatch control, eligible Luna/Terra/Sol or semantic-role execution, and independent acceptance. The path remains for compatibility.
---

# Astra Multi-Model Orchestration and Independent Acceptance

The `sol-luna-orchestration` identifier remains for compatibility. Astra controls the
delegated workflow; the assigned acceptance owner makes the final acceptance decision.

Use this overlay for explicit delegation or review, explicit model selection, high risk or
ambiguity, material cross-boundary work, or stronger domain contracts. Clear, bounded, low-risk work may stay
in the current model under `using-superpowers/agent-routing-rules.yaml`.

## Responsibilities

1. **Astra controls:** route authority, task/dispatch contracts, gates, concrete runtime,
   outcome standards, escalation, and delivery coordination; it does not author delegated
   technical design or implementation plans.
2. **Executors return bounded artifacts and evidence:** Luna handles eligible repeatable
   volume; Terra handles bounded moderate work, named Luna retries, and reusable batch prep;
   Sol handles eligible high-complexity analysis, system design, synthesis, decomposition
   plans, or engineering after Luna/Terra do not fit and a canonical signal is named.
3. **One independent acceptance owner decides:** every delegated packet has exactly one
   owner. `acceptance_process` is the assignment workflow; its default decision runtime is
   Sol when Sol did not execute. Qualified Terra may replace it only for eligible
   basic or standard work after recorded blind qualification, and only if Terra did not
   execute or assist. A named qualified domain reviewer may be assigned when required.

Astra does not implement delegated work, interpret execution evidence, or decide pass/retry/
rollback; it reports status without overriding the acceptance owner. No executor may self-
accept. If Sol executes, assign a distinct qualified reviewer or block and escalate. Workers
do not reroute or create unsolicited subdelegation. If subagents are forbidden, preserve
safeguards and disclose any unavailable independent check.

## Routing and packet rules

- Apply the canonical order: explicit user model when domain-allowed; Terra for a named
  Luna retry; eligible Luna with optional Terra batch preparation; Luna; Terra middle tier;
  automatic Sol for high-complexity technical work with a named policy signal after Luna and Terra are not fit; then the selected
  semantic role with a concrete eligible runtime.
- Resolve every delegated runtime before dispatch. `inherit-global` is not dispatchable;
  if no concrete eligible worker can be resolved, mark `contract-invalid` and escalate.
- Estimate Luna batch benefit across preparation, execution, required acceptance, expected
  retry/rework, and dispatch overhead. If the full-lifecycle benefit cannot be estimated or
  is not material, route to the selected semantic/direct alternative; use Luna as the batch
  executor only after its complete estimate passes. Terra preparation must be reused across
  material work.
- Carry every stronger domain contract into the packet. Do not override its worker,
  acceptance, or no-alternate restrictions.
- Use [references/task-packet.md](references/task-packet.md). Astra completes the packet
  and acceptance standards before dispatch; children inherit the dispatch contract without
  downgrades.

## Luna runtime

Use Luna when scope and owner are bounded, output is explicit, ambiguity is low, and work
is repeatable or batch-like with material aggregate full-lifecycle benefit. Keep small one-off work on
the direct route when dispatch overhead outweighs the benefit.

```yaml
agent_type: worker
model_role: luna
reasoning_effort: medium
fork_context: false
```

## Terra runtime and acceptance qualification

Use Terra for bounded, resolved moderate-complexity work beyond Luna or a tightly scoped
retry after Luna fails a named acceptance standard. Terra may prepare reusable schemas,
examples, and edge cases for a material Luna batch; do not duplicate the full work.

```yaml
agent_type: worker
model_role: terra
reasoning_effort: medium
fork_context: false
```

Terra acceptance is currently **pending and disabled**. Enable it only after a blind
representative set, predeclared rubric and false-accept threshold, independent scoring,
recorded eligible tiers, and reviewer-owner signoff. Even when qualified, Terra accepts
only basic or standard work and never a packet it executed or supported.

## Acceptance runtime

When eligible Terra cannot accept, the assignment workflow uses Sol only if Sol is
not an execution runtime. Otherwise assign a named, scoped, available qualified reviewer;
block and escalate if none is available. Reviewers receive the original standards, output,
evidence, changed-artifact list, and risk gates; they do not implement the fix.

```yaml
agent_type: worker
model_role: sol
reasoning_effort: high
fork_context: false
```

## Completion gate

Delegated work passes only when the executor returns evidence and the single assigned
acceptance owner applies the standards and returns `pass`. Astra reports or dispatches the
next bounded task without replacing that decision. Direct work uses the lighter evidence
record in the canonical routing YAML.

Run the contract check after changing this stack:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/Test-SolLunaRouting.ps1 -SkipCapabilities
```
