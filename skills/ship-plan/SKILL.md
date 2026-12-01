---
name: ship-plan
description: >-
  Read-only Architecture & Delivery Blueprint — produces Stage 0 Analysis, Phase Roadmap,
  Implementation Plan, atomic Task List, and SemVer impact before coding.
---

# `/ship-plan` — Read-Only Phased Delivery Blueprint

Direct shortcut for `PLAN` mode in [`skills/ship/SKILL.md`](../ship/SKILL.md) ([Rule 01](../../rules/01_code_quality_semver_delivery_gate.md)).

1. Run Stage 0 Read-Before-Plan on target modules and public data/API boundaries.
2. Output **Phase Roadmap** (`Total: N Phases`), **Implementation Plan** (files, backward compatibility, cross-platform checks, SemVer), and atomic **Task List**.
3. Stop strictly in read-only mode until the user approves execution.
