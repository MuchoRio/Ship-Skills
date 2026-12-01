#!/usr/bin/env python3
"""Ship-Skills standalone stdlib CLI for validation and upstream delta syncing."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent
RE_FRONTMATTER = re.compile(r"^---\n([\s\S]*?)\n---\n", re.MULTILINE)
RE_MD_LINK = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)\)")
INSTALL_TARGETS: dict[str, Path] = {
    "antigravity": Path.home() / ".gemini" / "config" / "skills",
    "claude": Path.home() / ".claude" / "skills",
    "codex": Path.home() / ".codex" / "skills",
    "cursor": Path.cwd() / ".cursor" / "skills",
}


def _extract_frontmatter_field(block: str, key: str) -> str:
    match = re.search(rf"(?m)^{re.escape(key)}:\s*(.+)$", block)
    if not match:
        return ""
    val = match.group(1).strip().strip("'\"")
    return val


def validate_repo(root: Path = REPO_ROOT) -> dict[str, Any]:
    """Validate skill frontmatter, UTF-8 cleanliness, and relative Markdown links."""
    errors: list[str] = []
    skill_dirs = sorted(p for p in (root / "skills").iterdir() if p.is_dir()) if (root / "skills").is_dir() else []
    md_files: list[Path] = []

    for top_md in ("README.md", "AGENTS.md", "CLAUDE.md", "GEMINI.md"):
        p = root / top_md
        if p.is_file():
            md_files.append(p)
    if (root / "rules").is_dir():
        md_files.extend(sorted((root / "rules").glob("*.md")))

    rule_file = root / "rules" / "01_code_quality_semver_delivery_gate.md"
    if not rule_file.is_file():
        errors.append("Missing canonical rule file: rules/01_code_quality_semver_delivery_gate.md")

    for sdir in skill_dirs:
        skill_md = sdir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"Missing SKILL.md inside {sdir.relative_to(root)}")
            continue
        md_files.append(skill_md)
        try:
            text = skill_md.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"Invalid UTF-8 in {skill_md.relative_to(root)}: {exc}")
            continue
        fm_match = RE_FRONTMATTER.match(text)
        if not fm_match:
            errors.append(f"Missing YAML frontmatter in {skill_md.relative_to(root)}")
            continue
        fm_text = fm_match.group(1)
        declared_name = _extract_frontmatter_field(fm_text, "name")
        if declared_name != sdir.name:
            errors.append(f"Skill name mismatch in {skill_md.relative_to(root)}: {declared_name!r} != {sdir.name!r}")
        if not _extract_frontmatter_field(fm_text, "description"):
            errors.append(f"Missing description in {skill_md.relative_to(root)}")

    for md_path in md_files:
        try:
            content = md_path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"Invalid UTF-8 in {md_path.relative_to(root)}: {exc}")
            continue
        for raw_target in RE_MD_LINK.findall(content):
            if raw_target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_part = raw_target.split("#", 1)[0]
            if not target_part:
                continue
            resolved = (md_path.parent / target_part).resolve()
            if not resolved.exists():
                errors.append(f"Broken relative link in {md_path.relative_to(root)}: {raw_target}")

    return {"valid": not errors, "skills": len(skill_dirs), "markdown_files": len(md_files), "errors": errors}


def install_skills(
    target: str,
    dest_override: Path | None = None,
    use_copy: bool = False,
    dry_run: bool = False,
    root: Path = REPO_ROOT,
) -> dict[str, Any]:
    """Install all /ship* skills into an AI coding client's skill directory safely."""
    dest_dir = (dest_override or INSTALL_TARGETS[target]).expanduser().resolve()
    skill_dirs = sorted(p for p in (root / "skills").iterdir() if p.is_dir() and (p / "SKILL.md").is_file())
    actions: list[dict[str, str]] = []
    if not dry_run:
        dest_dir.mkdir(parents=True, exist_ok=True)
    for src in skill_dirs:
        dst = dest_dir / src.name
        if dst.exists() and not dst.is_symlink():
            actions.append({"skill": src.name, "status": "SKIPPED_EXISTING_DIR", "dest": str(dst)})
            continue
        mode = "copy" if use_copy else "symlink"
        if not dry_run:
            if dst.is_symlink():
                dst.unlink()
            if use_copy:
                shutil.copytree(src, dst)
            else:
                try:
                    os.symlink(src, dst, target_is_directory=True)
                except OSError:
                    shutil.copytree(src, dst)
                    mode = "copy-fallback"
        actions.append({"skill": src.name, "status": f"DRY_RUN_{mode.upper()}" if dry_run else mode.upper(), "dest": str(dst)})
    return {"target": target, "dest_dir": str(dest_dir), "dry_run": dry_run, "count": len(actions), "actions": actions}


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for Ship-Skills tooling."""
    raw_args = list(sys.argv[1:] if argv is None else argv)
    if raw_args and raw_args[0] == "sync-check":
        from tools.upstream_sync import main as sync_main
        return sync_main(raw_args[1:])
    if raw_args and raw_args[0] == "adopt-scan":
        from tools.adopt_security_scanner import main as scan_main
        return scan_main(raw_args[1:])

    parser = argparse.ArgumentParser(prog="ship.py", description="Ship-Skills verification & security CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    val_p = sub.add_parser("validate", help="Validate skill frontmatter, UTF-8 hygiene, and Markdown links")
    val_p.add_argument("--json", action="store_true", help="Emit JSON report")
    inst_p = sub.add_parser("install", help="Install /ship* skills into Antigravity, Claude, Codex, or Cursor")
    inst_p.add_argument("--target", required=True, choices=sorted(INSTALL_TARGETS), help="Target AI coding agent client")
    inst_p.add_argument("--dest", type=Path, default=None, help="Override target skills directory")
    inst_p.add_argument("--copy", action="store_true", help="Copy skill folders instead of creating symlinks")
    inst_p.add_argument("--dry-run", action="store_true", help="Preview installation without writing files")
    inst_p.add_argument("--json", action="store_true", help="Emit JSON report")
    sub.add_parser("sync-check", help="Check upstream deltas for adopted skills")
    sub.add_parser("adopt-scan", help="Run pre-flight malware, invisible Unicode & hook scanner")

    args = parser.parse_args(raw_args)
    if args.command == "install":
        res = install_skills(args.target, dest_override=args.dest, use_copy=args.copy, dry_run=args.dry_run)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print(f"[{'DRY-RUN' if res['dry_run'] else 'OK'}] Installed {res['count']} skill(s) for {res['target']} -> {res['dest_dir']}")
        return 0

    report = validate_repo(REPO_ROOT)
    if args.json:
        print(json.dumps(report, indent=2))
    elif report["valid"]:
        print(f"[PASS] Ship-Skills valid: {report['skills']} skill(s), {report['markdown_files']} Markdown file(s), 0 errors.")
    else:
        print(f"[FAIL] {len(report['errors'])} validation error(s):", file=sys.stderr)
        for err in report["errors"]:
            print(f"  - {err}", file=sys.stderr)
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
