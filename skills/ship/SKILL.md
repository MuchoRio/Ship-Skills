---
name: ship
description: >-
  Structured Delivery, Stage 0 Codebase Analysis (Read-Before-Plan), 19-Point Code Quality Gate,
  SemVer Classification, and Phase/Implementation/Task-List Orchestrator for coding agents.
  Use when asked to analyze, plan, implement, review, or ship code safely.
---

# `/ship` — Deep Analysis, Phased Planning & SemVer Delivery Gate

> **Canonical Rule**: [`rules/01_code_quality_semver_delivery_gate.md`](../../rules/01_code_quality_semver_delivery_gate.md)  
> **Modes**: `ANALYZE` (read-only recon) | `PLAN` (read-only blueprint) | `BUILD` (full 5-stage execution) | `MIGRATE` (polyglot port) | `ADOPT` (GitHub-to-native adoption & sync) | `ADVISE` (read-only second opinion) | `AUDIT` (19-point diff/PR review)

---

## 1. Execution Flow (5 Deterministic Stages)

### Stage 0 — Deep Codebase Analysis (`Read-Before-Plan`)
Inspect scoped targets before planning or editing:
- **Target & Callers**: Read target modules, callers/consumers, and relevant constants/configs.
- **Style & Reuse**: Map conventions, linter/type checks, and existing reusable helpers.
- **Data Flow & Blast Radius**: Trace `input -> process -> output`, contracts, and downstream impact.
- **Risks & Tests**: Identify security boundaries, edge cases, and current test coverage.

### Stage 1 — Phase Roadmap
Define `Total: N Phases`, exact modules per phase, and concrete finish criteria.

### Stage 2 — Implementation Plan & Compatibility
List target files, public API/schema compatibility guarantees, performance/concurrency & lazy-load checks (conditional route/tab mounting vs hidden CSS DOM, non-blocking async I/O + single-flight dedupe, worker isolation for CPU-bound work, fast RAM bootstrap vs slow external SWR, and compressed lean payloads), cross-platform constraints, and **SemVer Impact** (`PATCH` | `MINOR` | `MAJOR` | `None`).

### Stage 3 — Actionable Task List & Surgical Execution
Follow an ordered `[ ]` / `[x]` checklist: keep modules `<300` lines, DRY, SRP, typed, validated, secret-free, and scoped strictly to requested changes.

### Stage 4 — 19-Point Code Quality Audit & Empirical Sign-Off
Run real build/lint/test commands (`exit code 0`) and report:

```markdown
### Delivery Sign-Off (`/ship`)
- **Verification**: `<exact command(s)>` -> `PASS (exit code 0)`
- **19-Point Quality Gate**: `PASS`
- **SemVer Impact**: `PATCH` | `MINOR` | `MAJOR` | `None` — `<1-line reason>`
```

---

## 2. Mode Routing & Standalone Shortcuts
- `/ship analyze <path>` ([`/ship-analyze`](../ship-analyze/SKILL.md)) -> Read-only Stage 0 reconnaissance (`ANALYZE`, zero edits).
- `/ship plan <task>` ([`/ship-plan`](../ship-plan/SKILL.md)) -> Read-only Stage 0 + Phase Roadmap + Implementation Plan + Task List + SemVer (`PLAN`, zero edits).
- `/ship <task>` -> Full 5-stage pipeline (`BUILD`).
- `/ship migrate plan <target> <A -> B>` ([`/ship-migrate`](../ship-migrate/SKILL.md)) -> Read-only semantics trap check, golden parity contract, and phased Strangler-Fig migration plan (`MIGRATE`, zero edits).
- `/ship migrate <target> <A -> B>` ([`/ship-migrate`](../ship-migrate/SKILL.md)) -> Incremental Strangler-Fig cross-language port until 100% parity + 19-Point Sign-Off (`MIGRATE`).
- `/ship adopt plan <github-url|path>` ([`/ship-adopt`](../ship-adopt/SKILL.md)) -> Read-only pre-flight `ship.py adopt-scan`, license, flaw & overlap audit (`ADOPT`, zero edits).
- `/ship adopt <github-url|path>` ([`/ship-adopt`](../ship-adopt/SKILL.md)) -> Pre-flight `ship.py adopt-scan` security gate + convert external skill into clean stdlib helper + unit tests + provenance entry (`ADOPT`).
- `/ship adopt sync all | <id>` ([`/ship-sync`](../ship-sync/SKILL.md)) -> Run `python3 ship.py sync-check` and triage upstream deltas (`ADOPT | ADAPT | SKIP | REJECT`).
- `/ship advise <target|idea>` ([`/ship-advise`](../ship-advise/SKILL.md)) -> Read-only ranked architecture second opinion (`1–3` options with `(Recommended)` + trade-offs, `ADVISE`).
- `/ship review <target>` ([`/ship-review`](../ship-review/SKILL.md)) -> Read-only 19-point code/PR audit split into `Must-Fix` vs `Optional` (`AUDIT`, zero edits).

> **Advisory Guardrail (`0–3` Cap, Strictly Read-Only)**: Surface `0–3` evidence-backed recommendations (`None` when optimal) and never auto-edit out-of-scope files until explicitly approved.
