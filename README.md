<div align="center">

# Ship-Skills

**Structured Delivery, Stage 0 Read-Before-Plan, 19-Point Code Quality Gate & Anti-Malware Skill Adoption for AI Coding Agents**

[Overview](#overview) · [Commands](#commands) · [Engineering Standards](#engineering-standards) · [Security Pre-Flight](#security-pre-flight) · [Ask Your AI](#ask-your-ai-agent-to-apply-it) · [Examples](#daily-prompt-examples) · [Repository Structure](#repository-structure)

</div>

---

## Overview

**Ship-Skills** trains any AI coding agent (**Antigravity**, **Claude Code**, **Codex CLI**, **OpenCode**, **Cursor**, **GitHub Copilot**) to ship production code with senior-engineering discipline instead of jumping blindly into unverified edits.

Every workflow enforces five deterministic stages:
1. **Stage 0 (`Read-Before-Plan`)** — Inspect target modules, callers, data flow, blast radius, and existing tests before planning.
2. **Phase Roadmap** — Concrete phase count (`Total: N Phases`), module boundaries, and finish criteria.
3. **Implementation Plan & Compatibility** — Contracts, cross-platform checks, rollback path, and explicit **SemVer** impact (`PATCH | MINOR | MAJOR | None`).
4. **Surgical Execution** — `<300`-line modules, DRY without bloat, explicit validation, zero hardcoded secrets/paths.
5. **19-Point Self-Audit & Empirical Sign-Off** — Real `build`/`lint`/`test` proofs (`exit code 0`) plus `0–3` strictly read-only advisory suggestions.

```mermaid
flowchart LR
    Target["Task / Diff / GitHub URL"] --> S0["Stage 0: Read-Before-Plan<br/>& Security Scan"]
    S0 --> Plan["Phase Roadmap · Implementation Plan<br/>Task List · SemVer"]
    Plan --> Exec["Surgical Execution<br/>(<300L · DRY · Cross-Platform)"]
    Exec --> Gate["19-Point Quality Gate<br/>Empirical Proof (exit 0)"]
```

---

## Commands

| Command | Shortcut | Mode | Purpose |
| :--- | :--- | :--- | :--- |
| `/ship <task>` | — | `BUILD` | Full 5-stage feature or refactor pipeline ending in 19-Point + SemVer sign-off |
| `/ship analyze <path>` | [`/ship-analyze`](skills/ship-analyze/SKILL.md) | `ANALYZE` | Read-only Stage 0 codebase recon (callers, data flow, blast radius, risks) |
| `/ship plan <task>` | [`/ship-plan`](skills/ship-plan/SKILL.md) | `PLAN` | Read-only Phase Roadmap, Implementation Plan, Task List & SemVer impact |
| `/ship migrate <target> <A -> B>` | [`/ship-migrate`](skills/ship-migrate/SKILL.md) | `MIGRATE` | Semantics trap check, golden parity lock & incremental Strangler-Fig porting (`plan` supported) |
| `/ship adopt <github-url\|path>` | [`/ship-adopt`](skills/ship-adopt/SKILL.md) | `ADOPT` | Security-gated GitHub-to-native conversion with stdlib helpers & tests (`plan` supported) |
| `/ship adopt sync all \| <id>` | [`/ship-sync`](skills/ship-sync/SKILL.md) | `SYNC` | Zero-token upstream delta check & controlled triage (`ADOPT \| ADAPT \| SKIP \| REJECT`) |
| `/ship advise <target\|idea>` | [`/ship-advise`](skills/ship-advise/SKILL.md) | `ADVISE` | Read-only second opinion returning 1–3 ranked options (`(Recommended)` + trade-offs) |
| `/ship review <target>` | [`/ship-review`](skills/ship-review/SKILL.md) | `AUDIT` | Read-only 19-Point Code & PR Audit split into `Must-Fix` vs `Optional` |

---

## Engineering Standards

Beyond the 19-Point Code Quality Gate, [`rules/01_code_quality_semver_delivery_gate.md`](rules/01_code_quality_semver_delivery_gate.md) enforces 8 battle-tested standards for responsive UIs, safe parallelism, and clean parsing:

- **True Lazy Loading & SWR Bootstrap**: Mount routes/tabs conditionally (`activePage === key`) rather than hiding eager DOM nodes, split fast RAM `/api/bootstrap` composites from slow external probes with Stale-While-Revalidate (SWR), and compress `>= 2 KB` JSON payloads with stdlib `gzip`/`brotli`.
- **Non-Blocking I/O & CPU Isolation**: Keep hot request loops free of blocking subprocesses; parallelize independent I/O via bounded `Promise.allSettled` + single-flight deduplication (`Map`), and isolate CPU-heavy tasks in worker pools.
- **Work-Stealing Pools, Commit Mutex & CLI Semaphores**: Use synchronous-cursor work-stealing queues (no chunk head-of-line stalls), separate parallel fan-out from a serialized commit mutex for shared risk/budget state, and guard single-session CLIs with a FIFO semaphore (`max 1`) plus `shouldAbort` queue cancellation.
- **Multi-Slice Hydration & `null != Unauthorized`**: Check every required state slice in lazy page-hydration guards, merge multi-source realtime streams rather than overwriting, and never flash login/OTP or error banners while status is still `null`.
- **Semantic Status SSOT, CSS Cascade & URL-Stripped Parsing**: Centralize status badge tone mapping (`fallback: neutral`, never defaulting unknown/blocked states to green), verify global CSS rules before placing inputs in compact toolbars, and strip URLs/markdown link targets before regex numeric extraction.

---

## Security Pre-Flight

Adopting unvetted third-party skills can expose coding agents to hidden prompt injections or malicious lifecycle scripts. `ship.py adopt-scan` runs **zero-dependency static & read-only GitHub API screening** before cloning or executing anything:

- **`SEC-UNI-01` (`CRITICAL`)**: Trojan-Source Unicode Bidi overrides (`U+202A–U+202E`, `U+2066–U+2069`), Unicode tag blocks, and mid-line zero-width spoofing characters.
- **`SEC-PIPE-01` (`CRITICAL`)**: Remote download-and-execute chains (`curl | sh`, `irm | iex`, `bash -c "$(curl ...)"`).
- **`SEC-OBF-01` (`HIGH`)**: Base64/atob/PowerShell `-enc` obfuscated payload execution.
- **`SEC-INJ-01` (`HIGH`)**: Indirect prompt injection and hidden HTML directives.
- **`SEC-EXFIL-01` / `SEC-DEST-01` / `SEC-CRED-01` (`HIGH`)**: Reverse shells, webhook exfiltration (`~/.ssh`, `~/.aws`), `rm -rf ~`, and hardcoded API keys.
- **`SEC-HOOK-01` (`HIGH`/`MEDIUM`)**: Automatic inspection of `package.json` `preinstall`/`install`/`postinstall`/`prepare` lifecycle hooks.

---

## Ask Your AI Agent to Apply It

Requires **Python 3.10+** (pure standard library — zero `pip install` dependencies; optional [`gh`](https://cli.github.com/) CLI for remote GitHub scans & sync). Paste one of the prompts below directly into **Antigravity**, **Claude Code**, **Codex CLI**, or **Cursor**:

**English:**
```text
Please inspect and apply https://github.com/MuchoRio/Ship-Skills cleanly to my environment:
1. Clone or read the repository and run `python3 ship.py adopt-scan skills --json` plus `python3 ship.py validate` first.
2. Install all 8 skills (`/ship` and `/ship-*`) for my active AI coding client using `python3 ship.py install --target <antigravity|claude|codex|cursor>`.
3. Wire `rules/01_code_quality_semver_delivery_gate.md` into my workspace rules without overwriting unrelated existing settings, then verify with `python3 -m unittest discover -s tests`.
```

**Bahasa Indonesia:**
```text
Tolong terapkan https://github.com/MuchoRio/Ship-Skills ke environment/workspace saya dengan aman:
1. Cek repositorinya dulu dan jalankan `python3 ship.py adopt-scan skills --json` serta `python3 ship.py validate`.
2. Pasang ke-8 skill (`/ship` dan `/ship-*`) ke client AI saya lewat `python3 ship.py install --target <antigravity|claude|codex|cursor>`.
3. Integrasikan `rules/01_code_quality_semver_delivery_gate.md` ke aturan workspace tanpa menimpa konfigurasi lain yang sudah ada, lalu verifikasi dengan `python3 -m unittest discover -s tests`.
```

---

## Daily Prompt Examples

Each workflow stays **read-only** when planning or auditing, and writes only verified, modular code when building or adopting:

### 1. Plan Before Coding (`/ship-plan`)
```text
/ship-plan add rate limiting to our REST API
```
<details>
<summary>View sample output — Stage 0 Analysis, Phase Roadmap, Task List &amp; SemVer</summary>

> **Mode:** `PLAN` (Read-only — zero files modified)
>
> **Stage 0 — Read-Before-Plan:**
> - **Targets & Callers:** `src/api/router.ts` registers 6 public routes (`/auth/*`, `/orders/*`); `src/middleware/index.ts` chains `cors` → `authGuard`.
> - **Data Flow & Blast Radius:** Incoming `Request` → `authGuard` → route handler. Adding rate limiting ahead of `authGuard` protects login/token routes from brute-force spikes.
> - **Risks & Tests:** Reverse-proxy deployments need `X-Forwarded-For` trust boundaries; `tests/api/router.test.ts` has 12 passing integration tests.
>
> **Phase Roadmap (`Total: 2 Phases`):**
> - **Phase 1:** Add sliding-window limiter helper (`src/middleware/rateLimit.ts`, `<120` lines) + config thresholds (`RATE_LIMIT_MAX`, `RATE_LIMIT_WINDOW_MS`).
> - **Phase 2:** Wire middleware into `src/api/router.ts`, emit `429 Too Many Requests` + `Retry-After` header, and add offline unit/integration tests.
>
> **Implementation Plan & Compatibility:**
> - **Backward Compatibility:** Existing 2xx/4xx response schemas remain unchanged; only bursts exceeding quota receive `429`.
> - **SemVer Impact:** `MINOR` (new backward-compatible middleware and optional env thresholds).
>
> **Actionable Task List:**
> - [ ] Extract rate-limit store interface & memory adapter (`src/middleware/rateLimit.ts`)
> - [ ] Attach limiter to `/auth/*` and `/orders/*` in `src/api/router.ts`
> - [ ] Add boundary tests (under-limit, exact-threshold, reset-window) and run `npm test`
>
> *Stopped in read-only mode — awaiting your approval to execute.*

</details>

### 2. Adopt an External Skill Safely (`/ship-adopt`)
```text
/ship-adopt https://github.com/owner/cool-skill
```
<details>
<summary>View sample output — Security Gate, License Triage &amp; Native Rewrite Plan</summary>

> **Mode:** `ADOPT` (Pre-flight screened via `ship.py adopt-scan`)
>
> **1. Security Screening (`python3 ship.py adopt-scan https://github.com/owner/cool-skill --json`):**
> - **Verdict:** `PASS` (`12` files scanned · `0 CRITICAL` · `0 HIGH` · `1 MEDIUM`)
> - **Finding:** `SEC-INJ-01` (`WARN`) on `README.md:42` — quoted documentation example outside HTML comment; no Bidi overrides, pipe-to-shell chains, credential reads, or malicious `package.json` hooks.
>
> **2. License & Overlap Triage:**
> - **License:** `MIT` (compatible).
> - **Check-First Overlap:** No existing skill covers `cool-skill`'s scope; safe to adopt cleanly.
>
> **3. Native Rewrite & Provenance Stamp:**
> - Rewrote core utility into pure-stdlib `tools/cool_helper.py` (`148` lines, zero external dependencies).
> - Added `skills/cool-skill/SKILL.md`, offline tests (`tests/test_cool_helper.py`), and pinned baseline commit SHA in `config/upstream_provenance.json`.
> - **Verification:** `python3 ship.py validate` + `python3 -m unittest discover -s tests` → `PASS (exit code 0)`.

</details>

### 3. Check Upstream Skill Deltas (`/ship-sync`)
```text
/ship-sync all
```
<details>
<summary>View sample output — Zero-Token Delta Classification &amp; Controlled Triage</summary>

> **Mode:** `SYNC` (Powered by `python3 ship.py sync-check --json`)
>
> | Skill ID | Upstream Repo | Status | Watched Diffs | Triage |
> | :--- | :--- | :--- | :--- | :--- |
> | `context7-docs` | `upstash/context7` | `UP-TO-DATE` | `0` commits ahead | — |
> | `design-craft` | `acme/design-skills` | `NOISE-ONLY` | `README.md` typo only | `SKIP` |
> | `cool-skill` | `owner/cool-skill` | `ACTIONABLE` | `scripts/parser.py` (`+18/-4`) | `ADAPT` |
>
> **Controlled Triage (`cool-skill`):**
> - **ADAPT:** Ported upstream edge-case fix for empty YAML blocks into `tools/cool_helper.py` while preserving local stdlib-only & `<300`-line constraints.
> - **SKIP:** Ignored upstream `package.json` telemetry script addition.
> - Updated `adopted_sha` in `config/upstream_provenance.json` and re-verified `unittest` + `ship.py validate` (`exit code 0`).

</details>

### 4. Audit a Diff or PR (`/ship-review`)
```text
/ship-review HEAD~1..HEAD
```
<details>
<summary>View sample output — 19-Point Code Audit (Must-Fix vs Optional &amp; SemVer)</summary>

> **Mode:** `AUDIT` (Read-only — zero files modified)
>
> **Must-Fix (Blocks Merge):**
> - **[Gate #14 · Command Safety]** `tools/runner.py:48` passes user-supplied `target` into `subprocess.run(f"check {target}", shell=True)`. Replace with parameterized argv `subprocess.run(["check", target], shell=False)` and validate input first.
> - **[Gate #15 · Regression Tests]** No test covers malformed/empty `target` inputs on the new parser path.
>
> **Optional (`1` Advisory Improvement):**
> - **[Gate #4 · Shallow Control Flow]** `tools/runner.py:31–46` has 4 nested `if` blocks; early returns would flatten readability without changing behavior.
>
> **Delivery Audit Sign-Off:**
> - **19-Point Quality Gate:** `FAIL` (2 Must-Fix items: #14, #15)
> - **SemVer Impact:** `PATCH` (internal security & input-validation fix; CLI contract unchanged)

</details>

---

## Repository Structure

```text
Ship-Skills/
├── ship.py                                      ← Stdlib CLI (validate, install, sync-check, adopt-scan)
├── rules/01_code_quality_semver_delivery_gate.md ← Stage 0, 19-Point Gate, Performance/Concurrency & Adoption Security rules
├── skills/
│   ├── ship/SKILL.md                            ← Master /ship 5-stage orchestrator
│   └── ship-{analyze,plan,migrate,adopt,sync,advise,review}/SKILL.md
├── tools/
│   ├── adopt_security_scanner.py                ← Anti-malware, Trojan Unicode & postinstall scanner
│   └── upstream_sync.py                         ← Zero-token GitHub upstream delta classifier
├── config/upstream_provenance.example.json      ← Sample provenance registry for adopt-sync
└── tests/                                       ← 21 offline unittest suites
```

---

See [`CHANGELOG.md`](CHANGELOG.md) for release history · Licensed under [`MIT`](LICENSE).
