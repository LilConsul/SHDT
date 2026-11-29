"""Check how the CSV reader handles measurement headers."""
from pathlib import Path
import tempfile
import unittest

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
