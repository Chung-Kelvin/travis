"""Tests for CSV-to-Parquet data conversion."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd

from data.convert_to_parquet import convert_csv_files


class DataConversionTests(unittest.TestCase):
    def test_converts_csv_files_recursively_and_keeps_source_files(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            data_dir = Path(temporary_directory)
            nested_dir = data_dir / "nested"
            nested_dir.mkdir()
            csv_path = nested_dir / "prices.CSV"
            csv_path.write_text("time,price\n2024-01-01,10.5\n", encoding="utf-8")

            parquet_files = convert_csv_files(data_dir)

            expected_path = nested_dir / "prices.parquet"
            self.assertEqual([expected_path], parquet_files)
            self.assertTrue(csv_path.exists())
            frame = pd.read_parquet(expected_path)
            self.assertEqual(["time", "price"], list(frame.columns))
            self.assertEqual(10.5, frame.loc[0, "price"])

    def test_returns_empty_list_when_no_csv_files_exist(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            self.assertEqual([], convert_csv_files(temporary_directory))

    def test_rejects_missing_data_directory(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            missing_directory = Path(temporary_directory) / "missing"
            with self.assertRaises(NotADirectoryError):
                convert_csv_files(missing_directory)


if __name__ == "__main__":
    unittest.main()