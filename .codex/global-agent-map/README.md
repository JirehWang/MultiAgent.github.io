# Agent Relationship Map

This directory contains the repository-local map of agents and skills under `.codex/`.

## Routing sources

- Agents: .codex/agents/
- Skills and routing rules: .codex/skills/
- Machine-readable map: .codex/global-agent-map/global-agent-skill-relationship-map.json
- Human-readable map: .codex/global-agent-map/global-agent-skill-relationship-map.md

Read paths from the repository root. Links inside Markdown files may be relative to their containing file. Host configuration, user profiles, junctions, caches, sessions, and runtime model selections are outside this package.

Some integrations remain host-managed and are described separately from repository-owned skills. `modern-web-guidance` is an optional host skill for qualifying browser-side implementation; the package documents its trigger and official-docs fallback but does not bundle or install the plugin.

When agent or skill routing changes, update the JSON manifest and Markdown map together. The map documents repository content; it does not claim which model or runtime a host session selected.
