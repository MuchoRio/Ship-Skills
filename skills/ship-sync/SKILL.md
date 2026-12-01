---
name: ship-sync
description: >-
  Upstream Skill Delta Synchronizer — scans provenance entries via `ship.py sync-check`
  (`all` or `<id>`) and triages `ACTIONABLE` deltas without overwriting local customizations.
---

# `/ship-sync` — Controlled Upstream Delta Sync

Direct shortcut for `ADOPT sync` mode in [`skills/ship/SKILL.md`](../ship/SKILL.md) powered by [`upstream_sync.py`](../../tools/upstream_sync.py).

1. Run `python3 ship.py sync-check --json` (`all` or `--id <skill_id>`) to classify entries as `UP-TO-DATE | NOISE-ONLY | ACTIONABLE` read-only.
2. Inspect watched file diffs `baseline..latest` and triage each item cleanly: `ADOPT | ADAPT | SKIP | REJECT` while preserving protected local customizations.
3. Update `adopted_sha` in provenance config and re-run `unittest` + `ship.py validate` (`exit code 0`).
