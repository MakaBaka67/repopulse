"""Baseline tests for repopulse.cli."""

from __future__ import annotations

import csv
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from repopulse.cli import main


class TestCLI(unittest.TestCase):
    def test_scan_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "hello.py").write_text("x = 1\n", encoding="utf-8")

            buffer = io.StringIO()
            with redirect_stdout(buffer):
                code = main(["scan", str(root), "--format", "json"])

            self.assertEqual(code, 0)
            payload = json.loads(buffer.getvalue())
            self.assertEqual(payload["totals"]["files"], 1)

    def test_output_file_replaces_stdout_in_every_format(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "project"
            root.mkdir()
            message = "café, résumé"
            (root / "hello.py").write_text(f"# TODO: {message}\n", encoding="utf-8")

            for fmt in ("table", "json", "markdown", "csv"):
                for flag in ("-o", "--output"):
                    with self.subTest(fmt=fmt, flag=flag):
                        output = Path(tmp) / f"report{flag}.{fmt}"
                        buffer = io.StringIO()
                        with redirect_stdout(buffer):
                            code = main(["todos", str(root), "--format", fmt, flag, str(output)])

                        self.assertEqual(code, 0)
                        self.assertEqual(buffer.getvalue(), "")
                        report = output.read_text(encoding="utf-8")
                        self.assertIn(message, report)
                        if fmt == "json":
                            self.assertEqual(json.loads(report), [
                                {"file": "hello.py", "line": 1, "tag": "TODO", "message": message}
                            ])
                        elif fmt == "csv":
                            self.assertEqual(list(csv.reader(io.StringIO(report))), [
                                ["File", "Line", "Tag", "Message"],
                                ["hello.py", "1", "TODO", message],
                            ])
                        elif fmt == "markdown":
                            self.assertIn(f"| hello.py | 1 | TODO | {message} |", report)
                        else:
                            self.assertIn("-+-", report)
                            self.assertIn("hello.py", report)

    def test_organize_table_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "index.js").write_text("console.log('ok');\n", encoding="utf-8")

            buffer = io.StringIO()
            with redirect_stdout(buffer):
                code = main(["organize", str(root)])

            self.assertEqual(code, 0)
            self.assertIn(".js", buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
