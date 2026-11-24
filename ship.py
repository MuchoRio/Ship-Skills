#!/usr/bin/env python3
"""Ship-Skills standalone stdlib CLI for validation and upstream delta syncing."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent
RE_FRONTMATTER = re.compile(r"^---\n([\s\S]*?)\n---\n", re.MULTILINE)
RE_MD_LINK = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)\)")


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
    sub.add_parser("sync-check", help="Check upstream deltas for adopted skills")
    sub.add_parser("adopt-scan", help="Run pre-flight malware, invisible Unicode & hook scanner")

    args = parser.parse_args(raw_args)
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
