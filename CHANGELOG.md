# Changelog

All notable changes to **Ship-Skills** follow [Semantic Versioning](https://semver.org/).

## [Unreleased]
- Expanded [`rules/01_code_quality_semver_delivery_gate.md`](rules/01_code_quality_semver_delivery_gate.md) and [`README.md`](README.md) with the 8-point Performance, Concurrency, Lazy Hydration, Status SSOT & URL-Stripped Parsing engineering standards (true conditional lazy mounting, single-flight/SWR bootstrap, work-stealing pools + serialized commit mutex + single-session FIFO CLI semaphore with `shouldAbort`, multi-slice hydration `null != unauthorized`, and semantic badge tone SSOT).

## [1.0.1] — 2026-12-01
- Calibrated `SEC-INJ-01` in `tools/adopt_security_scanner.py` to downgrade quoted prompt-injection documentation examples outside HTML comments to `MEDIUM` (`WARN`), eliminating false positives on security documentation and adding a regression test (`21/21` offline tests).
- Streamlined `README.md` with copy-paste English and Indonesian **Ask Your AI Agent to Apply It** prompts replacing the manual Quick Start section.

## [1.0.0] — 2026-12-01
- Added 7 standalone shortcut skills (`/ship-analyze`, `/ship-plan`, `/ship-migrate`, `/ship-adopt`, `/ship-sync`, `/ship-advise`, `/ship-review`) alongside master `/ship`.
- Added cross-platform `ship.py install` command (`antigravity`, `claude`, `codex`, `cursor`) with `--dry-run`, `--copy`, and `--dest` support.
- Published full public documentation, Mermaid workflow diagram, and 20-test offline verification suite.

## [0.5.0] — 2026-11-24
- Added `tools/adopt_security_scanner.py` and `ship.py adopt-scan` covering Trojan Unicode Bidi/zero-width chars, indirect prompt injection, obfuscated payloads, `curl | sh` pipes, credential exfiltration, and `package.json` lifecycle hooks.
- Added 10 offline threat-detection unit tests (`tests/test_adopt_security_scanner.py`).

## [0.4.0] — 2026-10-22
- Formalized External GitHub Skill Adoption & Upstream Sync governance in `rules/01_code_quality_semver_delivery_gate.md`.
- Added `tests/test_ship_cli.py` and clean `--list` flag forwarding in `ship.py`.

## [0.3.0] — 2026-09-27
- Introduced `ship.py` CLI (`validate`, `sync-check`), `tools/upstream_sync.py`, `config/upstream_provenance.example.json`, and `tests/test_upstream_sync.py`.

## [0.2.0] — 2026-08-19
- Added Cross-Language Migration Gate (`MIGRATE`), read-only Second Opinion (`ADVISE`), and the `0–3` strict read-only Advisory Guardrail.

## [0.1.0] — 2026-07-05
- Added master `/ship` 5-stage orchestrator skill and `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules` bootstrap templates.

## [0.0.1] — 2026-06-14
- Initialized repository with MIT license, Stage 0 Read-Before-Plan, 19-Point Code Quality Gate, and SemVer governance rule.
