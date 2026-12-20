import csv
import tempfile
import unittest
from pathlib import Path
import monitor


class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.db = monitor.connect(":memory:")
        self.addCleanup(self.db.close)
        self.demo = Path(__file__).with_name("demo.csv")

    def test_import_idempotent(self):
        self.assertEqual(monitor.import_csv(self.db, self.demo), 3)
        self.assertEqual(monitor.import_csv(self.db, self.demo), 0)

    def test_search_latest_by_price_type(self):
        monitor.import_csv(self.db, self.demo)
        rows = monitor.search(self.db, "MICHELIN")
        self.assertEqual([r["price_kopecks"] for r in rows], [2049000, 2090000])
        self.assertEqual(len(monitor.search(self.db, "unknown")), 0)

    def test_history(self):
        monitor.import_csv(self.db, self.demo)
        self.assertEqual(len(monitor.history(self.db, "OZON", "DEMO-001")), 3)

    def test_invalid_price_rolls_back(self):
        with self.demo.open(encoding="utf-8") as file:
            rows = list(csv.DictReader(file))
        rows[1]["price_rub"] = "-5"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            with path.open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=monitor.FIELDS)
                writer.writeheader()
                writer.writerows(rows)
            with self.assertRaises(ValueError):
                monitor.import_csv(self.db, path)
        self.assertEqual(len(monitor.history(self.db, "ozon", "DEMO-001")), 0)

    def test_invalid_price(self):
        with self.demo.open(encoding="utf-8") as file:
            row = next(csv.DictReader(file))
        for value in ("NaN", "Infinity", "0", "1.001", "abc"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                monitor.parse(dict(row, price_rub=value))


if __name__ == "__main__":
    unittest.main()
