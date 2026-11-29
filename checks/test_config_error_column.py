"""A regression check: a configuration syntax error is located like a data-file one."""
import tempfile
import unittest
from pathlib import Path

from configuration import load_config


class ConfigErrorColumn(unittest.TestCase):
    def test_syntax_error_reports_line_and_column(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            # The value after "input": is missing; the comma is line 2, column 12.
            path.write_text('{\n  "input": ,\n}\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, r"line 2, column 12: Expecting value"):
                load_config(path)


if __name__ == "__main__":
    unittest.main()
