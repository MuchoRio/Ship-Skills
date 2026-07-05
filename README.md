# Ship-Skills

Structured delivery, Stage 0 codebase analysis, 19-point clean code gate, and SemVer workflows for AI coding agents.

## Multi-Client Setup

| Client | Bootstrap File | Skill Location |
|---|---|---|
| **Antigravity / Gemini CLI** | [`GEMINI.md`](GEMINI.md) | `~/.gemini/config/skills/` |
| **Claude Code** | [`CLAUDE.md`](CLAUDE.md) | `~/.claude/skills/` |
| **Codex CLI / OpenCode / Aider** | [`AGENTS.md`](AGENTS.md) | Workspace root |
| **Cursor IDE** | [`.cursorrules`](.cursorrules) | Workspace root |

## Core Modes (`v0.2`)
- `/ship analyze <target>` — Read-only Stage 0 reconnaissance
- `/ship plan <task>` — Read-only phased architecture blueprint
- `/ship <task>` — Full 5-stage delivery + 19-Point Audit + SemVer sign-off
- `/ship review <target>` — Read-only PR / diff audit
