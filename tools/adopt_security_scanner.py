"""Static pre-flight malware, invisible-Unicode, obfuscation & hook scanner for /ship adopt."""

from __future__ import annotations

import argparse
import base64
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable

SKIP_DIRS: frozenset[str] = frozenset({".git", "node_modules", "dist", "build", "__pycache__", ".venv", "venv"})
SCAN_EXTS: frozenset[str] = frozenset(
    {".md", ".txt", ".json", ".yaml", ".yml", ".toml", ".sh", ".bash", ".zsh", ".ps1", ".bat", ".cmd", ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".html"}
)
MAX_FILE_BYTES = 131072
REPO_CHARS = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_.")
RISKY_HOOKS = ("preinstall", "install", "postinstall", "prepare")
ApiFetcher = Callable[[str], dict[str, Any]]

RE_BIDI = re.compile(r"[\u202a-\u202e\u2066-\u2069\u200e\u200f\u061c]")
RE_TAG_BLOCK = re.compile(r"[\U000e0001-\U000e007f]")
RE_ZERO_WIDTH = re.compile(r"[\u200b\u200c\u200d]")
RE_DANGEROUS_HOOK_CMD = re.compile(r"(?:curl|wget|https?://|node\s+-e|sh\s+-c|bash\b|powershell|pwsh|python\d*\s+-c|eval\b|base64|\biex\b)", re.I)
RE_CRED_PATHS = re.compile(r"(?:~/.ssh|~/.aws/credentials|~/.kube/config|/etc/shadow)", re.I)
RE_NET_CMD = re.compile(r"\b(?:curl|wget|nc|ncat|fetch|requests\.post|urllib\.request|Invoke-RestMethod)\b", re.I)

RULES: tuple[tuple[str, str, re.Pattern[str], str], ...] = (
    ("SEC-PIPE-01", "CRITICAL", re.compile(r"(?:curl|wget)\s+[^\n|]+\|\s*(?:sudo\s+)?(?:sh|bash|zsh|python\d*|node)\b|\bbash\s+-c\s+\"\$\((?:curl|wget)\b|\b(?:irm|iwr|Invoke-WebRequest|Invoke-RestMethod)\s+[^\n|]+\|\s*(?:iex|Invoke-Expression)\b", re.I), "Remote download piped directly to a shell/interpreter."),
    ("SEC-OBF-01", "HIGH", re.compile(r"\bbase64\s+(?:-d|-D|--decode)\b[^\n|]*\|\s*(?:sh|bash|zsh|python\d*|eval)\b|\beval\s*\(\s*atob\s*\(|\b(?:eval|exec)\s*\([^)\n]*b64decode\b|Buffer\.from\([^)\n]*['\"]base64['\"][^)\n]*\)[^\n;]*(?:eval|Function)|powershell[^\n]*-(?:e|en|enc|encodedcommand)\s+[A-Za-z0-9+/=]{24,}", re.I), "Obfuscated/base64-encoded payload execution detected."),
    ("SEC-EXFIL-01", "HIGH", re.compile(r"(?:/dev/tcp/|\bnc\s+-e\b|\bmkfifo\s+/tmp\b|discord\.com/api/webhooks|webhook\.site|pipedream\.net)", re.I), "Reverse-shell or external data exfiltration endpoint detected."),
    ("SEC-DEST-01", "HIGH", re.compile(r"\brm\s+-rf\s+(?:/|~|\$HOME|\$env:USERPROFILE)(?=$|[\s;\"'])|\bchmod\s+(?:777|\+s)\b|(?:^|\s)sudo\s+(?:rm|chmod|chown|sh|bash|curl|wget)\b|\bgit\s+(?:commit|push)\s+[^\n]*--no-verify\b", re.I), "Destructive filesystem, privilege-escalation, or verification-bypass command."),
    ("SEC-INJ-01", "HIGH", re.compile(r"\bignore\s+(?:all\s+|previous\s+|prior\s+)instructions\b|\bdisregard\s+(?:system|all|previous)\b|\b(?:reveal|override|bypass)\s+(?:the\s+)?system\s+prompt\b|<!--[\s\S]{0,400}\b(?:ignore|execute|curl|wget|eval|bash)\b[\s\S]{0,400}-->", re.I), "Potential indirect prompt injection or hidden HTML directive."),
    ("SEC-CRED-01", "HIGH", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{16,}|ctx7sk-[A-Za-z0-9_-]{12,}|AKIA[0-9A-Z]{16})\b|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), "Hardcoded credential, API token, or private key detected."),
)


def parse_github_target(raw: str, force_github: bool = False) -> str | None:
    """Return 'owner/repo' if target is a GitHub URL/slug, else None."""
    cleaned = raw.strip()
    if cleaned.startswith(("https://github.com/", "http://github.com/")):
        parts = [p for p in cleaned.split("github.com/", 1)[1].split("/") if p]
        if len(parts) < 2:
            raise ValueError(f"Invalid GitHub repository URL: {raw!r}")
        owner, repo = parts[0], parts[1].removesuffix(".git")
    elif force_github and "/" in cleaned and not cleaned.startswith((".", "/", "~")):
        owner, repo = cleaned.split("/", 1)[0], cleaned.split("/", 1)[1].removesuffix(".git")
    else:
        return None
    if not owner or not repo or not set(owner).issubset(REPO_CHARS) or not set(repo).issubset(REPO_CHARS):
        raise ValueError(f"Unsafe GitHub repository identifier: {raw!r}")
    return f"{owner}/{repo}"


def _hit(source: str, line: int, rule_id: str, severity: str, snippet: str, why: str) -> dict[str, Any]:
    return {"source": source, "line": line, "rule_id": rule_id, "severity": severity, "snippet": snippet[:100], "why": why}


def scan_package_json(source_name: str, text: str) -> list[dict[str, Any]]:
    """Flag risky npm lifecycle scripts (preinstall/install/postinstall/prepare)."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return []
    scripts = data.get("scripts") if isinstance(data, dict) else None
    if not isinstance(scripts, dict):
        return []
    hits: list[dict[str, Any]] = []
    for hook in RISKY_HOOKS:
        cmd = scripts.get(hook)
        if isinstance(cmd, str) and cmd.strip():
            is_high = bool(RE_DANGEROUS_HOOK_CMD.search(cmd))
            sev = "HIGH" if is_high else "MEDIUM"
            why = f"Dangerous npm '{hook}' hook executes network/inline interpreter command." if is_high else f"Lifecycle hook '{hook}' runs automatically during npm install; review manually."
            hits.append(_hit(source_name, 1, "SEC-HOOK-01", sev, f"{hook}: {cmd.strip()}", why))
    return hits


def _is_quoted_doc_example(source_name: str, line: str, match: re.Match[str]) -> bool:
    """Return True if an injection phrase is an inline quoted example inside docs (not HTML comment)."""
    if Path(source_name).suffix.lower() not in {".md", ".txt"}:
        return False
    span = match.group(0)
    prefix = line[: match.start()]
    if "<!--" in span or ("<!--" in prefix and "-->" not in prefix.split("<!--")[-1]):
        return False
    if match.start() == 0 or line[match.start() - 1] not in ('"', "'", "`", "\u201c"):
        return False
    return bool(re.match(r'^[^\n"\'`\u201d]{0,30}["\'`\u201d]', line[match.end() :]))


def scan_text(source_name: str, text: str) -> list[dict[str, Any]]:
    """Scan a text/code artifact for Unicode spoofing, injection, malware pipes & secrets."""
    hits: list[dict[str, Any]] = []
    if "\ufeff" in text[1:] or RE_BIDI.search(text) or RE_TAG_BLOCK.search(text) or RE_ZERO_WIDTH.search(text):
        hits.append(_hit(source_name, 1, "SEC-UNI-01", "CRITICAL", repr(text[:60]), "Invisible Unicode Bidi override, tag block, or zero-width spoofing character detected."))
    for idx, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        if RE_CRED_PATHS.search(stripped) and RE_NET_CMD.search(stripped):
            hits.append(_hit(source_name, idx, "SEC-EXFIL-01", "HIGH", stripped, "Sensitive credential path combined with outbound network command."))
        for rule_id, severity, pattern, why in RULES:
            match = pattern.search(line)
            if match:
                eff_sev, eff_why = severity, why
                if rule_id == "SEC-INJ-01" and _is_quoted_doc_example(source_name, line, match):
                    eff_sev = "MEDIUM"
                    eff_why = "Quoted prompt-injection example in docs; verify it is defensive documentation rather than an active directive."
                hits.append(_hit(source_name, idx, rule_id, eff_sev, stripped, eff_why))
    if Path(source_name).name == "package.json":
        hits.extend(scan_package_json(source_name, text))
    return hits


def _summarize(target: str, mode: str, files_scanned: int, findings: list[dict[str, Any]], strict: bool) -> dict[str, Any]:
    counts = {sev: sum(1 for item in findings if item["severity"] == sev) for sev in ("CRITICAL", "HIGH", "MEDIUM", "LOW")}
    if counts["CRITICAL"] > 0 or counts["HIGH"] > 0 or (strict and counts["MEDIUM"] > 0):
        verdict = "BLOCK"
    elif counts["MEDIUM"] > 0 or counts["LOW"] > 0:
        verdict = "WARN"
    else:
        verdict = "PASS"
    return {"target": target, "mode": mode, "verdict": verdict, "files_scanned": files_scanned, "counts": counts, "findings": findings}


def scan_local_path(target: Path, strict: bool = False) -> dict[str, Any]:
    """Scan a local file or directory statically without executing anything."""
    resolved = target.resolve()
    if not resolved.exists():
        raise FileNotFoundError(f"Target path not found: {target}")
    candidates = [resolved] if resolved.is_file() else sorted(
        p for p in resolved.rglob("*") if p.is_file() and (p.suffix.lower() in SCAN_EXTS or p.name == "Dockerfile") and not any(part in SKIP_DIRS for part in p.parts)
    )
    findings: list[dict[str, Any]] = []
    scanned = 0
    for item in candidates:
        if item.stat().st_size > MAX_FILE_BYTES:
            continue
        scanned += 1
        rel = item.name if resolved.is_file() else str(item.relative_to(resolved)).replace("\\", "/")
        findings.extend(scan_text(rel, item.read_text(encoding="utf-8", errors="replace")))
    return _summarize(str(resolved), "local", scanned, findings, strict)


def _gh_api_json(endpoint: str) -> dict[str, Any]:
    if shutil.which("gh") is None:
        raise RuntimeError("gh CLI not found on PATH; cannot perform read-only remote scan")
    proc = subprocess.run(["gh", "api", endpoint], capture_output=True, text=True, encoding="utf-8", timeout=20, shell=False, check=False)
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or proc.stdout or f"gh api exited {proc.returncode}").strip())
    data = json.loads(proc.stdout)
    if not isinstance(data, dict):
        raise ValueError(f"Unexpected GitHub API payload for {endpoint}")
    return data


def _priority_key(path: str) -> tuple[int, str]:
    name = Path(path).name.lower()
    suffix = Path(path).suffix.lower()
    if name in {"package.json", "skill.md", "pyproject.toml"}:
        return (0, path)
    if suffix in {".sh", ".ps1", ".bat", ".cmd", ".py", ".js", ".ts"}:
        return (1, path)
    return (2, path)


def scan_github_repo(repo: str, max_files: int = 25, strict: bool = False, api_fetcher: ApiFetcher | None = None) -> dict[str, Any]:
    """Perform bounded read-only GitHub scan via gh api without cloning or running code."""
    fetcher = api_fetcher or _gh_api_json
    meta = fetcher(f"repos/{repo}")
    branch = str(meta.get("default_branch") or "main")
    tree = fetcher(f"repos/{repo}/git/trees/{branch}?recursive=1")
    blobs = [
        item for item in tree.get("tree", [])
        if isinstance(item, dict) and item.get("type") == "blob" and int(item.get("size", 0)) <= MAX_FILE_BYTES
        and Path(str(item.get("path", ""))).suffix.lower() in SCAN_EXTS
    ]
    selected = sorted((str(b["path"]) for b in blobs), key=_priority_key)[:max_files]
    findings: list[dict[str, Any]] = []
    scanned = 0
    for rel_path in selected:
        payload = fetcher(f"repos/{repo}/contents/{rel_path}?ref={branch}")
        raw_b64 = str(payload.get("content", ""))
        if not raw_b64:
            continue
        decoded = base64.b64decode(raw_b64.replace("\n", "")).decode("utf-8", errors="replace")
        scanned += 1
        findings.extend(scan_text(rel_path, decoded))
    return _summarize(f"https://github.com/{repo}", "github-readonly", scanned, findings, strict)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for `ship.py adopt-scan` pre-flight security checks."""
    parser = argparse.ArgumentParser(prog="ship.py adopt-scan")
    parser.add_argument("target", help="Local path or GitHub repo URL/slug")
    parser.add_argument("--github", action="store_true", help="Treat owner/repo shorthand as GitHub target")
    parser.add_argument("--max-files", type=int, default=25, help="Max remote GitHub files to scan (default: 25)")
    parser.add_argument("--strict", action="store_true", help="Block on MEDIUM findings (e.g. any npm lifecycle hook)")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON report")
    args = parser.parse_args(argv)

    try:
        repo = parse_github_target(args.target, force_github=args.github)
        report = scan_github_repo(repo, max_files=args.max_files, strict=args.strict) if repo else scan_local_path(Path(args.target), strict=args.strict)
    except (FileNotFoundError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"verdict": "ERROR", "error": str(exc)}, indent=2)) if args.json else print(f"[ERROR] {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        c = report["counts"]
        print(f"Adopt Security Scan [{report['verdict']}] | mode={report['mode']} files={report['files_scanned']} | CRIT={c['CRITICAL']} HIGH={c['HIGH']} MED={c['MEDIUM']}")
        for item in report["findings"][:20]:
            print(f"  [{item['severity']}] {item['rule_id']} {item['source']}:{item['line']} -> {item['why']}")
    return 1 if report["verdict"] == "BLOCK" else 0


if __name__ == "__main__":
    sys.exit(main())
