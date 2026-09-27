"""Offline unit tests for tools/upstream_sync.py."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from tools.upstream_sync import check_all, classify_delta, load_registry, main


class TestUpstreamSync(unittest.TestCase):
    """Covers provenance loading, delta classification, error isolation, and --list mode."""

    def test_classify_up_to_date(self) -> None:
        entry = {"id": "s1", "upstream_repo": "o/r", "branch": "main", "adopted_sha": "abcdef123456"}
        row = classify_delta(entry, latest_sha="abcdef123456", ahead_by=0, changed_files=[])
        self.assertEqual(row["status"], "UP-TO-DATE")

    def test_classify_noise_only_vs_actionable(self) -> None:
        entry = {
            "id": "s1",
            "upstream_repo": "o/r",
            "branch": "main",
            "adopted_sha": "1111111",
            "watch_paths": ["skills/target/"],
        }
        noise = classify_delta(entry, latest_sha="2222222", ahead_by=2, changed_files=["README.md", "docs/notes.md"])
        self.assertEqual(noise["status"], "NOISE-ONLY")

        actionable = classify_delta(entry, latest_sha="2222222", ahead_by=2, changed_files=["README.md", "skills/target/SKILL.md"])
        self.assertEqual(actionable["status"], "ACTIONABLE")
        self.assertEqual(actionable["watched_files"], ["skills/target/SKILL.md"])

    def test_check_all_offline_mock_and_error_isolation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = Path(tmp) / "prov.json"
            reg.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "skills": [
                            {"id": "ok-skill", "upstream_repo": "o/ok", "branch": "main", "adopted_sha": "aaa1111", "watch_paths": ["src/"]},
                            {"id": "bad-skill", "upstream_repo": "o/bad", "branch": "main", "adopted_sha": "bbb2222", "watch_paths": ["src/"]},
                        ],
                    }
                ),
                encoding="utf-8",
            )

            def fake_fetch(repo: str, base_sha: str, branch: str) -> dict:
                if repo == "o/bad":
                    raise RuntimeError("simulated network error")
                return {"latest_sha": "ccc3333", "ahead_by": 1, "changed_files": ["src/main.py"], "recent_commits": []}

            report = check_all(registry_path=reg, fetcher=fake_fetch)
            self.assertEqual(report["checked"], 2)
            self.assertEqual(report["summary"]["ACTIONABLE"], 1)
            self.assertEqual(report["summary"]["ERROR"], 1)

    def test_load_registry_rejects_missing_fields(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = Path(tmp) / "bad.json"
            reg.write_text(json.dumps({"skills": [{"id": "only-id"}]}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_registry(reg)

    def test_cli_list_offline(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["--list", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(buf.getvalue())
        self.assertGreaterEqual(payload["registered"], 1)


if __name__ == "__main__":
    unittest.main()
