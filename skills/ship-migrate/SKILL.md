---
name: ship-migrate
description: >-
  Polyglot Code Migration Pipeline (Language A -> B) — checks runtime semantics traps,
  locks golden parity contracts, runs Strangler-Fig porting, and closes with 19-Point Sign-Off.
---

# `/ship-migrate` — Phased Cross-Language Migration

Direct shortcut for `MIGRATE` mode in [`skills/ship/SKILL.md`](../ship/SKILL.md) ([Rule 01](../../rules/01_code_quality_semver_delivery_gate.md)).

1. Audit runtime semantics traps (numeric precision, concurrency, nullability, UTF-8/OS paths, error models) and lock golden I/O contracts before porting.
2. Run `/ship-migrate plan <target> <A -> B>` for a read-only migration plan, or port incrementally via non-destructive Strangler-Fig modules until parity hits 100%.
3. Verify the 19-Point Code Quality Gate, `exit code 0` test evidence, and SemVer impact.
