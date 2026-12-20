import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.install import ROOT


class SyncTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in ("scripts", "rules", "skills/engineering-design"):
            shutil.copytree(ROOT / name, self.root / name)
        for name in ("harness.json", "sync"):
            shutil.copy(ROOT / name, self.root)
        self.file = self.root / ".claude/CLAUDE.md"
        self.assertEqual(self.sync().returncode, 0)

    def sync(self, *args):
        return subprocess.run(
            [sys.executable, "sync", "--harness", "claude", *args],
            cwd=self.root, env=dict(os.environ, HOME=str(self.root)),
            capture_output=True, text=True, check=False,
        )

    def test_order_and_missing_provider(self):
        headings = [line for line in self.file.read_text().splitlines() if line.startswith("# ")]
        self.assertEqual(headings[:4], [
            "# Local resource safety", "# Spec-driven development and property-based testing",
            "# Engineering judgment", "# Hub-and-spoke delegation",
        ])
        self.assertEqual(self.sync("--check").returncode, 0)
        self.assertNotEqual(self.sync("--check", "--harness", "codex").returncode, 0)
        self.assertFalse((self.root / ".codex").exists())

    def test_incomplete_sources_cannot_remove_installed_rules(self):
        original = self.file.read_bytes()
        safety = self.root / "rules/resource-safety.md"
        safety.unlink()
        for content in (None, "", "# Local resource safety"):
            if content is not None:
                safety.write_text(content)
            for mode in ([], ["--check"], ["--dry-run"]):
                result = self.sync(*mode)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("resource-safety", result.stderr)
                self.assertEqual(self.file.read_bytes(), original)

    def test_bad_second_target_prevents_first_update(self):
        self.file.write_text("personal")
        second = self.root / ".codex/AGENTS.md"
        second.parent.mkdir()
        second.write_text("<!-- ai-harness:begin -->")
        self.assertNotEqual(self.sync("--harness", "codex").returncode, 0)
        self.assertEqual(self.file.read_text(), "personal")
        self.assertFalse((self.root / ".agents").exists())

    def test_version_only_change_and_read_only_status(self):
        original = self.file.read_bytes()
        self.assertNotIn(b"version:", original)
        self.assertNotIn(b"created:", original)
        self.assertNotIn(b"updated:", original)
        rule = self.root / "rules/resource-safety.md"
        old = rule.read_text().split("version: ")[1].splitlines()[0]
        rule.write_text(rule.read_text().replace("version: " + old, "version: 99.2.1"))
        for option in ("--status", "--check"):
            result = self.sync(option)
            self.assertEqual(result.returncode, 1)
            row = next(line for line in result.stdout.splitlines() if line.startswith("resource-safety"))
            self.assertEqual(row.split()[1::2], ["99.2.1", old])
            self.assertEqual(self.file.read_bytes(), original)
        self.assertEqual(self.sync().returncode, 0)
        self.assertIn(b"resource-safety@99.2.1", self.file.read_bytes())
        self.assertEqual(self.sync("--status").returncode, 0)

    def test_legacy_install_has_unknown_version_until_synced(self):
        legacy = "\n".join(line for line in self.file.read_text().splitlines()
                           if "ai-harness:versions" not in line)
        self.file.write_text(legacy)
        status = self.sync("--status")
        self.assertEqual(status.returncode, 1)
        self.assertRegex(status.stdout, r"resource-safety +\S+ +\S+ +-\n")
        self.assertEqual(self.file.read_text(), legacy)
        self.assertEqual(self.sync().returncode, 0)
        self.assertEqual(self.sync("--check").returncode, 0)
