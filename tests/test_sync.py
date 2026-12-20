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
