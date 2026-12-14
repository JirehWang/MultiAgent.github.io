# Capabilities

This repository registers four daily capabilities. Company capability packages are not included in this repository snapshot. Reusable skill packages remain under .codex/skills/.

## Classification and cloud sync

.codex/capabilities/registry.json describes capability routing. sync-policy.json controls cloud sync:

- daily entries may follow the default cloud-sync policy only outside company or unknown context.
- if a company capability is added later, it requires explicit user approval for each cloud sync.
- company repository/data context and unknown context require explicit approval regardless of capability category.

Before syncing capability content, run the gate from the repository root:

    pwsh -NoProfile -File .\.codex/capabilities\scripts\Test-CapabilitySync.ps1 -Capability <capability-id> -Context daily

The Context argument is required: use daily, company, or unknown. Pass -Approved only after the user explicitly approves that specific sync. This script is a manual policy gate; it does not run automatically on git push.

## Capability packages

- bible-devotional, git-github, python-to-rust and web-scraper are daily.
- no company capability packages are registered in this repository snapshot.

The registry and schema define the shared structure. Capability-local routing stays inside each capability rather than being hardcoded into the top-level router.
