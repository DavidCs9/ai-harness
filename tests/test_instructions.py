import stat
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import install


class InstructionTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.target = self.root / "AGENTS.md"
        self.block = install.compose_rules(set())

    def sync(self, **options):
        return install.install_rules(
            "codex", "project", self.root, set(),
            options.get("dry_run", False), options.get("check", False),
        )

    def test_invalid_markers_refuse_all_modes(self):
        begin, end = install.BEGIN, install.END
        for content in (
            begin, end, end + begin, begin + self.block + end,
            begin + "\npersonal\n" + self.block, self.block + self.block,
        ):
            with self.subTest(content=content[:40]):
                self.target.write_text(content)
                self.assertFalse(self.sync(check=True))
                self.assertFalse(self.sync(dry_run=True))
                self.assertFalse(self.sync())
                self.assertEqual(self.target.read_text(), content)

    def test_replacement_preserves_link_permissions_and_personal_bytes(self):
        actual = self.root / "personal.md"
        actual.write_bytes(b"before\r\n" + self.block.encode() + b"after")
        actual.chmod(0o640)
        self.target.symlink_to(actual)
        expected = actual.read_bytes()
        actual.write_bytes(expected.replace(self.block.encode(), (
            install.BEGIN + "\nold\n" + install.END + "\n"
        ).encode()))
        self.assertTrue(self.sync())
        self.assertTrue(self.sync(check=True))
        self.assertTrue(self.target.is_symlink())
        self.assertEqual(stat.S_IMODE(actual.stat().st_mode), 0o640)
        self.assertEqual(actual.read_bytes(), expected)

    def test_failed_replace_keeps_original_and_cleans_temporary(self):
        self.target.write_text("personal")
        with patch.object(install.os, "replace", side_effect=OSError):
            with self.assertRaises(OSError):
                self.sync()
        self.assertEqual(self.target.read_text(), "personal")
        self.assertEqual(list(self.root.iterdir()), [self.target])
