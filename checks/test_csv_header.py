"""Check how the CSV reader handles measurement headers."""
import tempfile
import unittest
from pathlib import Path

from readers import read_csv


class CsvHeaderChecks(unittest.TestCase):
    def test_duplicate_value_column_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "readings.csv"
            path.write_text(
                "time,room,sensor_id,metric,value,unit,value\n"
                "2026-10-01T12:00:00+00:00,laboratory,station-01,temperature,20,C,99\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(
                ValueError, r"readings\.csv: CSV header has duplicate required columns: value$"
            ):
                read_csv(path)

    def test_extra_named_column_is_allowed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "readings.csv"
            path.write_text(
                "time,room,sensor_id,metric,value,unit,comment\n"
                "2026-10-01T12:00:00+00:00,laboratory,station-01,temperature,20,C,checked\n",
                encoding="utf-8",
            )

            readings = read_csv(path)
            self.assertEqual([reading["value"] for reading in readings], [20.0])
            self.assertNotIn("comment", readings[0])

    def test_missing_header_reports_only_missing_columns(self):
        cases = (
            ("time,room,sensor_id,metric,value\n", "column: unit"),
            ("time,room,sensor_id,metric\n", "columns: value, unit"),
            ("", "columns: time, room, sensor_id, metric, value, unit"),
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "readings.csv"
            for header, expected in cases:
                with self.subTest(header=header):
                    path.write_text(header, encoding="utf-8")
                    with self.assertRaisesRegex(
                        ValueError, rf"readings\.csv: CSV header is missing required {expected}$"
                    ):
                        read_csv(path)
