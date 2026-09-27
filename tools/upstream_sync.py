"""Zero-token multi-skill upstream GitHub delta scanner for adopted native skills."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable

CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"
REPO_NAME_RE_ALLOWED = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_./")
FetcherFn = Callable[[str, str, str], dict[str, Any]]


def default_registry_path() -> Path:
    """Resolve user provenance registry first, falling back to bundled example."""
    primary = CONFIG_DIR / "upstream_provenance.json"
    return primary if primary.is_file() else (CONFIG_DIR / "upstream_provenance.example.json")


def load_registry(path: Path | None = None) -> list[dict[str, Any]]:
    """Load and validate adopted upstream skill entries from JSON registry."""
    target = path or default_registry_path()
    if not target.is_file():
        raise FileNotFoundError(f"Upstream provenance registry not found: {target}")
    data = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("skills"), list):
        raise ValueError(f"Invalid registry format in {target}: expected object with 'skills' list")
    entries: list[dict[str, Any]] = []
    for idx, item in enumerate(data["skills"], start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Registry entry #{idx} must be an object")
        for req in ("id", "upstream_repo", "branch", "adopted_sha"):
            if not str(item.get(req, "")).strip():
                raise ValueError(f"Registry entry #{idx} missing required field '{req}'")
        entries.append(item)
    return entries


def _is_watched(file_path: str, watch_paths: list[str]) -> bool:
    if not watch_paths:
        return True
    normalized = file_path.replace("\\", "/")
    return any(normalized == w or normalized.startswith(w) for w in watch_paths)


def classify_delta(
    entry: dict[str, Any],
    latest_sha: str,
    ahead_by: int,
    changed_files: list[str],
) -> dict[str, Any]:
    """Classify an upstream compare snapshot as UP-TO-DATE, NOISE-ONLY, or ACTIONABLE."""
    adopted_sha = str(entry["adopted_sha"])
    watch_paths = [str(w).replace("\\", "/") for w in entry.get("watch_paths", [])]
    if ahead_by <= 0 or latest_sha == adopted_sha:
        status = "UP-TO-DATE"
        watched_files: list[str] = []
    else:
        watched_files = [f for f in changed_files if _is_watched(f, watch_paths)]
        status = "ACTIONABLE" if watched_files else "NOISE-ONLY"
    return {
        "id": entry["id"],
        "upstream_repo": entry["upstream_repo"],
        "branch": entry["branch"],
        "adopted_version": entry.get("adopted_version", ""),
        "adopted_sha": adopted_sha[:7],
        "latest_sha": latest_sha[:7] if latest_sha else "",
        "ahead_by": max(0, int(ahead_by)),
        "total_changed_files": len(changed_files),
        "watched_files": watched_files,
        "status": status,
    }


def fetch_upstream_compare(repo: str, base_sha: str, branch: str) -> dict[str, Any]:
    """Query GitHub compare API safely via gh CLI without shell interpolation."""
    if not repo or not set(repo).issubset(REPO_NAME_RE_ALLOWED) or "/" not in repo:
        raise ValueError(f"Unsafe repository identifier: {repo!r}")
    if shutil.which("gh") is None:
        raise RuntimeError("gh CLI not found on PATH")
    proc = subprocess.run(
        ["gh", "api", f"repos/{repo}/compare/{base_sha}...{branch}"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=20,
        shell=False,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or proc.stdout or f"gh exited {proc.returncode}").strip())
    payload = json.loads(proc.stdout)
    commits = payload.get("commits") or []
    head_sha = commits[-1]["sha"] if commits else base_sha
    changed_files = [f["filename"] for f in (payload.get("files") or []) if "filename" in f]
    recent_commits = [
        {
            "sha": c["sha"][:7],
            "date": ((c.get("commit") or {}).get("committer") or {}).get("date", ""),
            "message": (((c.get("commit") or {}).get("message") or "").splitlines() or [""])[0],
        }
        for c in commits[-5:]
    ]
    return {
        "latest_sha": head_sha,
        "ahead_by": int(payload.get("ahead_by", 0)),
        "changed_files": changed_files,
        "recent_commits": recent_commits,
    }


def check_all(
    registry_path: Path | None = None,
    skill_id: str | None = None,
    fetcher: FetcherFn | None = None,
) -> dict[str, Any]:
    """Check one or all adopted skills against upstream GitHub baselines."""
    target = registry_path or default_registry_path()
    entries = load_registry(target)
    if skill_id is not None:
        entries = [e for e in entries if e["id"] == skill_id]
        if not entries:
            raise ValueError(f"Unknown skill id '{skill_id}' in {target}")

    active_fetcher = fetcher or fetch_upstream_compare
    summary = {"UP-TO-DATE": 0, "NOISE-ONLY": 0, "ACTIONABLE": 0, "ERROR": 0}
    results: list[dict[str, Any]] = []

    for entry in entries:
        try:
            snap = active_fetcher(entry["upstream_repo"], entry["adopted_sha"], entry["branch"])
            row = classify_delta(
                entry,
                latest_sha=str(snap.get("latest_sha", "")),
                ahead_by=int(snap.get("ahead_by", 0)),
                changed_files=list(snap.get("changed_files", [])),
            )
            row["recent_commits"] = list(snap.get("recent_commits", []))
        except (RuntimeError, ValueError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
            row = {
                "id": entry["id"],
                "upstream_repo": entry["upstream_repo"],
                "branch": entry["branch"],
                "adopted_sha": str(entry["adopted_sha"])[:7],
                "status": "ERROR",
                "error": str(exc),
            }
        summary[row["status"]] = summary.get(row["status"], 0) + 1
        results.append(row)

    return {"checked": len(results), "summary": summary, "results": results}


def _format_text(report: dict[str, Any]) -> str:
    lines = [
        f"Checked {report['checked']} skill(s) | "
        f"UP-TO-DATE={report['summary']['UP-TO-DATE']} "
        f"NOISE-ONLY={report['summary']['NOISE-ONLY']} "
        f"ACTIONABLE={report['summary']['ACTIONABLE']} "
        f"ERROR={report['summary']['ERROR']}"
    ]
    for r in report["results"]:
        if r["status"] == "ERROR":
            lines.append(f"- {r['id']} ({r['upstream_repo']}): ERROR -> {r['error']}")
        else:
            watched = f" watched={len(r['watched_files'])}" if r["watched_files"] else ""
            lines.append(f"- {r['id']} ({r['upstream_repo']}): {r['status']} [{r['adopted_sha']}..{r['latest_sha']} +{r['ahead_by']}]{watched}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for `ship.py sync-check`."""
    parser = argparse.ArgumentParser(prog="sync-check", description="Check upstream deltas for adopted native skills")
    parser.add_argument("--id", dest="skill_id", default=None, help="Filter by single skill id")
    parser.add_argument("--list", action="store_true", help="List registered upstream skills offline without API calls")
    parser.add_argument("--registry", type=Path, default=None, help="Path to provenance registry JSON")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    target = args.registry or default_registry_path()
    try:
        if args.list:
            entries = load_registry(target)
            if args.skill_id is not None:
                entries = [e for e in entries if e["id"] == args.skill_id]
                if not entries:
                    raise ValueError(f"Unknown skill id '{args.skill_id}' in {target}")
            payload = {"registered": len(entries), "skills": entries}
            if args.json:
                print(json.dumps(payload, indent=2))
            else:
                print(f"Registered skills ({len(entries)}):")
                for e in entries:
                    print(f"- {e['id']} -> {e['upstream_repo']}@{e.get('adopted_version', '')} ({e['adopted_sha'][:7]})")
            return 0

        report = check_all(registry_path=target, skill_id=args.skill_id)
        print(json.dumps(report, indent=2) if args.json else _format_text(report))
        return 1 if report["summary"]["ERROR"] > 0 else 0
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"error": str(exc)}) if args.json else f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
