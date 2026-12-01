"""Offline CLI validation and link-integrity tests for ship.py."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from ship import REPO_ROOT, main, validate_repo


class TestShipCli(unittest.TestCase):
    """Verifies repository validation, broken-link detection, and sync-check list mode."""

    def test_validate_current_repo_passes(self) -> None:
        report = validate_repo(REPO_ROOT)
        self.assertTrue(report["valid"], msg=f"Errors: {report['errors']}")
        self.assertGreaterEqual(report["skills"], 1)

    def test_validate_detects_broken_link_and_name_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "rules").mkdir()
            (root / "rules" / "01_code_quality_semver_delivery_gate.md").write_text("# Rule\n", encoding="utf-8")
            sdir = root / "skills" / "demo"
            sdir.mkdir(parents=True)
            (sdir / "SKILL.md").write_text(
                "---\nname: wrong-name\ndescription: demo\n---\nSee [missing](does_not_exist.md).\n",
                encoding="utf-8",
            )
            report = validate_repo(root)
            self.assertFalse(report["valid"])
            joined = "\n".join(report["errors"])
            self.assertIn("name mismatch", joined)
            self.assertIn("Broken relative link", joined)

    def test_cli_sync_check_list_json(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["sync-check", "--list", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(buf.getvalue())
        self.assertGreaterEqual(payload["registered"], 2)

    def test_cli_adopt_scan_json(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["adopt-scan", str(REPO_ROOT / "skills" / "ship"), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["verdict"], "PASS")

    def test_cli_install_dry_run_and_copy(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["install", "--target", "antigravity", "--dry-run", "--json"])
        self.assertEqual(code, 0)
        dry = json.loads(buf.getvalue())
        self.assertTrue(dry["dry_run"])
        self.assertEqual(dry["count"], 8)

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "skills"
            buf2 = io.StringIO()
            with contextlib.redirect_stdout(buf2):
                code2 = main(["install", "--target", "claude", "--dest", str(dest), "--copy", "--json"])
            self.assertEqual(code2, 0)
            installed = json.loads(buf2.getvalue())
            self.assertEqual(installed["count"], 8)
            self.assertTrue((dest / "ship" / "SKILL.md").is_file())
            self.assertTrue((dest / "ship-adopt" / "SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
