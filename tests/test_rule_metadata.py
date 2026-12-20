import tempfile
import unittest
from pathlib import Path

from scripts.rule_metadata import Rule, read_rule
from scripts.validate import Report, validate_rule


HEADER = """---
version: 1.0.10
created: 2024-02-29
updated: 2024-02-29
---
"""


class RuleMetadataTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "sample.md"

    def test_returns_body_without_metadata(self):
        body = "# Rule\n\nPreserve the contract.\n\n---\n\nMore details."
        self.path.write_text(HEADER + "\n" + body + "\n")
        self.assertEqual(
            read_rule(self.path),
            Rule("sample", "1.0.10", "2024-02-29", "2024-02-29", body),
        )

    def test_invalid_metadata_reports_source(self):
        for header in (
            "", HEADER[:-4], HEADER.replace("version:", "other:"),
            HEADER.replace("version:", "version: 1.0.0\nversion:"),
            HEADER.replace("created: 2024-02-29\n", ""),
            HEADER.replace("2024-02-29", "2023-02-29"),
            HEADER.replace("2024-02-29", "20240229"),
            HEADER.replace("updated: 2024-02-29", "updated: 2024-02-28"),
            *(HEADER.replace("1.0.10", v) for v in ("1.2", "01.2.3", "1.00.2", "1.0.01", "v1.0.0")),
        ):
            with self.subTest(header=header):
                self.path.write_text(header + "# Rule\nBody")
                with self.assertRaisesRegex(ValueError, "sample.md"):
                    read_rule(self.path)

    def test_validator_rejects_missing_content_and_placeholders(self):
        for body in ("", "Text only", "# Heading\n## Subtitle", "# Rule\n{{REPLACE}}"):
            with self.subTest(body=body):
                self.path.write_text(HEADER + body)
                report = Report()
                validate_rule(report, self.path)
                self.assertTrue(report.errors or report.warnings)
