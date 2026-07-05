# AGENTS.md — Cross-Client Engineering Bootstrap

> Scanned by OpenAI Codex CLI, OpenCode, Factory, Aider, Amp, and generic agent runners.

1. **Governance First**: Read [`rules/01_code_quality_semver_delivery_gate.md`](rules/01_code_quality_semver_delivery_gate.md) before modifying code.
2. **Stage 0 Read-Before-Plan**: Inspect target files, callers, data flow, and tests prior to planning or writing code.
3. **Zero-Bypass Safety**: Never delete, rename, or weaken permissions/tests to mask errors; never clone or execute unverified external scripts.
4. **Empirical Verification**: Run unit tests and link/schema validators (`exit code 0`) before reporting completion.
