---
name: ship-advise
description: >-
  Read-only Engineering Second Opinion — evaluates a module, schema, or architecture idea
  and returns 1–3 ranked, evidence-backed options (`(Recommended)` + trade-offs).
---

# `/ship-advise` — Evidence-Backed Second Opinion

Direct shortcut for `ADVISE` mode in [`skills/ship/SKILL.md`](../ship/SKILL.md) ([Rule 01](../../rules/01_code_quality_semver_delivery_gate.md)).

1. Inspect the scoped code or architecture context directly before proposing changes (read-only).
2. Present `1–3` ranked options with the strongest choice marked `(Recommended)`, concrete technical rationale, blast radius, and trade-offs.
3. Modify zero files unless the user explicitly selects an option and approves execution.
