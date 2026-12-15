import unittest
from signalcheck import summarize, read_series
from pathlib import Path
import tempfile


class SignalCheckTests(unittest.TestCase):
    def test_summary_count_and_mean(self):
        result = summarize(["a", "b", "c"], [1.0, 2.0, 3.0])
        self.assertEqual(result["count"], 3)
        self.assertAlmostEqual(result["mean"], 2.0)
        self.assertAlmostEqual(result["median"], 2.0)

    def test_requires_three_values(self):
        with self.assertRaises(ValueError):
            summarize(["a", "b"], [1.0, 2.0])

    def test_csv_missing_column(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data.csv"
            path.write_text("time,reading\\na,1\\nb,2\\nc,3\\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_series(path, "timestamp", "value")


if __name__ == "__main__":
    unittest.main()
