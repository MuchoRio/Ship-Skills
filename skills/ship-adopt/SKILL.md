---
name: ship-adopt
description: >-
  GitHub-to-Native Skill Adoption Pipeline — runs `ship.py adopt-scan` malware/Unicode/hook
  security gate, license & overlap triage, stdlib native rewrite, tests, and provenance stamp.
---

# `/ship-adopt` — Secure GitHub-to-Native Adoption

Direct shortcut for `ADOPT` mode in [`skills/ship/SKILL.md`](../ship/SKILL.md) using [`adopt_security_scanner.py`](../../tools/adopt_security_scanner.py).

1. Run `python3 ship.py adopt-scan <github-url|path> --json` first to block Trojan Unicode Bidi/zero-width chars, prompt injection, `curl | sh` pipes, obfuscated payloads, and malicious `postinstall` hooks.
2. Use `/ship-adopt plan <url>` for a read-only license & redundancy review, or rewrite cleanly into stdlib helpers, tests, thin skills, and `config/upstream_provenance.json`.
3. Verify offline tests and link validation (`ship.py validate`) before delivery sign-off.
