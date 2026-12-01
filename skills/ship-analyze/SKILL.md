---
name: ship-analyze
description: >-
  Read-only Stage 0 Deep Codebase Analysis — maps target modules, callers, data flow,
  reusable assets, blast radius, and technical debt without modifying files.
---

# `/ship-analyze` — Read-Only Stage 0 Codebase Recon

Direct shortcut for `ANALYZE` mode in [`skills/ship/SKILL.md`](../ship/SKILL.md) ([Rule 01](../../rules/01_code_quality_semver_delivery_gate.md)).

1. Inspect target files, callers/consumers, configs, style conventions, and reusable helpers.
2. Map data flow (`input -> process -> output`), blast radius, security/performance risks, and test coverage with zero edits.
3. Close with evidence-backed findings, SemVer classification, and `0–3` optional advisory items.
