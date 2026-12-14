---
name: python-to-rust
description: Plan or perform a Python-to-Rust migration when a user wants to port Python code, speed up a measured Python hot path, build a PyO3 extension, or move a Python CLI or service toward a Rust implementation.
metadata:
  short-description: Migrate Python code to Rust with behavior checks
---

# Python to Rust Migration

Use `rust-anything` as the migration and behavior-checking engine. Treat the job as a sequence of reviewable units with evidence that each Rust unit preserves the Python behavior.

## Choose the migration shape

- **PyO3 extension:** keep Python callers and replace selected module functions behind the existing API.
- **Rust CLI or service:** migrate a command or server incrementally, then lift it to a standalone Rust app when the app checks pass.
- **Plan or performance study:** inspect and measure candidates, then report without editing source.

Infer the requested shape from the user's goal when clear. Ask only when choosing the shape or accepting a behavior difference would change the public interface or deliverable.

## Plan

1. Inspect the Python package, entry points, tests, dependencies, and working tree. Preserve unrelated user changes.
2. Check whether `rust-anything` and its required runtimes are available with `rust-anything doctor`. If it is missing, report the prerequisite; do not install tools or change global configuration without the user's request.
3. Run `rust-anything analyze <repo> --json` and present the best starting units, dependencies, blockers, and Python-specific risks.
4. If speed is the goal, profile a representative workload before selecting a unit. Do not port already compiled or native hot paths on the assumption that Rust will be faster.
5. Before the first bridge, establish the end state for the unit: `bindings`, `replace`, or `scaffold`. Use the user's stated goal when it resolves the choice.

If the user asked only for an assessment or plan, stop before bridging or editing code.

## Migrate a unit

Use the current upstream Rust Anything skill and its Python guide for the selected unit. The usual loop is:

```sh
rust-anything bridge <repo> <unit> --end-state <bindings|replace|scaffold>
rust-anything record <crate>
rust-anything record <crate> --from-tests -- pytest
rust-anything build <crate>
rust-anything diff <crate>
rust-anything gate <crate>
rust-anything bench <crate>
```

- Record the original before changing behavior. Add representative real inputs when generated cases or the test suite miss important shapes.
- Implement only the Rust port surface described by the generated crate and task file. Keep dynamic or unsupported behavior in Python when a narrow Rust boundary cannot preserve it.
- Fix mismatches in the port. Never edit recorded cases to hide a mismatch. Record an intentional behavior change only with the user's decision and the tool's documented reason mechanism.
- Check exception types and, when message text is part of the contract, enable message comparison. Review any binding `TypeError` treated as equivalent to an original exception.
- Switch callers to Rust only after `diff` and `gate` pass. For a speed request, require a benchmark that includes bridge and conversion costs; batch work or keep the Python implementation when the bridge makes the unit slower.
- Keep the rollback path available with `disable` until the migrated unit has been exercised in its real caller.

## Migrate a whole app

For a CLI or server, follow the upstream whole-app workflow: record CLI output or HTTP responses, include file/database/network/mail effects when relevant, place a Rust front door in front of the original, wire units one at a time, and replay after each change. Before lifting, require `rust-anything obligations <repo> --check` to report no blockers and require app replay to pass with no unexplained fallback.

## Report evidence

Report the migrated units, behavior cases and gate result, benchmark including bridge overhead when relevant, retained Python boundaries and reasons, and any unverified app or packaging surface. Distinguish a successful fixture from a real-project validation.

## References

- Read [Python semantic boundaries](references/python-boundaries.md) when selecting or porting Python units.
- Use the upstream [Rust Anything repository](https://github.com/erkamyaman/rust-anything) as the source for current CLI syntax and language guidance. Its installed skill is also available through `rust-anything setup`.
