<div align="center">

# Ship-Skills

**Structured Delivery, Stage 0 Read-Before-Plan, 19-Point Code Quality Gate & Anti-Malware Skill Adoption for AI Coding Agents**

[Overview](#overview) · [Commands](#commands) · [Security Pre-Flight](#security-pre-flight) · [Quick Start](#quick-start) · [Ask Your AI](#ask-your-ai-agent-to-apply-it) · [Multi-Client Setup](#multi-client-setup) · [Verification](#verification)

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

## Security Pre-Flight

Adopting unvetted third-party skills can expose coding agents to hidden prompt injections or malicious lifecycle scripts. `ship.py adopt-scan` runs **zero-dependency static & read-only GitHub API screening** before cloning or executing anything:

- **`SEC-UNI-01` (`CRITICAL`)**: Trojan-Source Unicode Bidi overrides (`U+202A–U+202E`, `U+2066–U+2069`), Unicode tag blocks, and mid-line zero-width spoofing characters.
- **`SEC-PIPE-01` (`CRITICAL`)**: Remote download-and-execute chains (`curl | sh`, `irm | iex`, `bash -c "$(curl ...)"`).
- **`SEC-OBF-01` (`HIGH`)**: Base64/atob/PowerShell `-enc` obfuscated payload execution.
- **`SEC-INJ-01` (`HIGH`)**: Indirect prompt injection and hidden HTML directives.
- **`SEC-EXFIL-01` / `SEC-DEST-01` / `SEC-CRED-01` (`HIGH`)**: Reverse shells, webhook exfiltration (`~/.ssh`, `~/.aws`), `rm -rf ~`, and hardcoded API keys.
- **`SEC-HOOK-01` (`HIGH`/`MEDIUM`)**: Automatic inspection of `package.json` `preinstall`/`install`/`postinstall`/`prepare` lifecycle hooks.

---

## Quick Start

Requires **Python 3.10+** (pure standard library — zero `pip install` dependencies). Optional [`gh`](https://cli.github.com/) CLI enables remote GitHub read-only scans and upstream sync checks.

```bash
git clone https://github.com/MuchoRio/Ship-Skills.git
cd Ship-Skills

# 1. Validate skill frontmatter, UTF-8 cleanliness & Markdown links
python3 ship.py validate

# 2. Scan a local skill directory or remote GitHub repo (read-only) before adopting
python3 ship.py adopt-scan skills --json
python3 ship.py adopt-scan https://github.com/emilkowalski/skills --max-files 10 --json

# 3. Preview skill installation for Antigravity, Claude Code, Codex, or Cursor
python3 ship.py install --target antigravity --dry-run
```

---

## Ask Your AI Agent to Apply It

Don't want to wire files manually? Paste one of the prompts below directly into **Antigravity**, **Claude Code**, **Codex CLI**, or **Cursor**:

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

**Daily Prompt Examples:**
- `/ship-plan add rate limiting to our REST API`
- `/ship-adopt https://github.com/owner/cool-skill`
- `/ship-sync all`
- `/ship-review HEAD~1..HEAD`

---

## Multi-Client Setup

| Client | Install Command | Bootstrap Template |
| :--- | :--- | :--- |
| **Antigravity / Gemini CLI** | `python3 ship.py install --target antigravity` | [`GEMINI.md`](GEMINI.md) |
| **Claude Code** | `python3 ship.py install --target claude` | [`CLAUDE.md`](CLAUDE.md) |
| **Codex CLI** | `python3 ship.py install --target codex` | [`AGENTS.md`](AGENTS.md) |
| **Cursor IDE** | `python3 ship.py install --target cursor` | [`.cursorrules`](.cursorrules) |

> Pass `--copy` on Windows systems without symlink privileges, or `--dest <custom_dir>` to target a workspace-local skills folder. Also review [`rules/01_code_quality_semver_delivery_gate.md`](rules/01_code_quality_semver_delivery_gate.md).

---

## Repository Structure

```text
Ship-Skills/
├── ship.py                                      ← Stdlib CLI (validate, install, sync-check, adopt-scan)
├── rules/01_code_quality_semver_delivery_gate.md ← Stage 0, 19-Point Gate, Migration & Adoption Security rules
├── skills/
│   ├── ship/SKILL.md                            ← Master /ship 5-stage orchestrator
│   └── ship-{analyze,plan,migrate,adopt,sync,advise,review}/SKILL.md
├── tools/
│   ├── adopt_security_scanner.py                ← Anti-malware, Trojan Unicode & postinstall scanner
│   └── upstream_sync.py                         ← Zero-token GitHub upstream delta classifier
├── config/upstream_provenance.example.json      ← Sample provenance registry for adopt-sync
└── tests/                                       ← 20 offline unittest suites
```

---

## Verification

```bash
python3 -m unittest discover -s tests -v
python3 ship.py validate
python3 ship.py adopt-scan skills --json
```

See [`CHANGELOG.md`](CHANGELOG.md) for release history · Licensed under [`MIT`](LICENSE).
