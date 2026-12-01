---
name: ship-review
description: >-
  Read-only 19-Point Code Quality & PR Audit — inspects files, diffs, or PRs for modularity,
  security, compatibility, SemVer impact, and `Must-Fix` vs `Optional` findings.
---

# `/ship-review` — 19-Point Code & PR Audit

Direct shortcut for `AUDIT` mode in [`skills/ship/SKILL.md`](../ship/SKILL.md) ([Rule 01](../../rules/01_code_quality_semver_delivery_gate.md)).

1. Review target diffs, contracts, error handling, `<300`-line modularity, credential hygiene, and test coverage read-only.
2. Separate actionable findings into **`Must-Fix`** (verifiable bugs/risks) and **`Optional`** (`0–3` craft improvements) with zero automatic edits.
3. Report 19-Point Quality Gate (`PASS`/`FAIL`) and explicit **SemVer** classification.
