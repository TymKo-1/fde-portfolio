import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from salary_quality import assess, parse_salary


class TestSalaryQuality(unittest.TestCase):
    def test_decimal_formats(self):
        self.assertEqual(parse_salary(" 1200,50 "), Decimal("1200.50"))
        self.assertEqual(parse_salary("1200.50"), Decimal("1200.50"))
        self.assertIsNone(parse_salary(""))

    def test_reject_ambiguous_or_invalid(self):
        for item in ("1,200", "1.200,00", "-1", "NaN", "free", "0"):
            with self.subTest(item=item), self.assertRaises(ValueError):
                parse_salary(item)

    def test_synthetic_fixture(self):
        result = assess(Path(__file__).resolve().parents[1] / "examples/synthetic_salary.csv", "salary_usd", "age")
        self.assertEqual((result["rows"], result["columns"]), (7, 3))
        self.assertEqual(result["exact_duplicate_rows"], 1)
        self.assertEqual(result["salary_missing"], 1)
        self.assertEqual(result["salary_invalid_format_or_nonpositive"], 2)
        self.assertEqual(result["age_invalid_or_missing"], 2)
        self.assertNotIn("analyst", str(result))

    def test_malformed_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"sample.csv"
            path.write_text("age,salary_usd\n20\n21,1000,extra\n",encoding="utf-8")
            self.assertEqual(assess(path,"salary_usd","age")["malformed_rows"],2)
            with self.assertRaises(ValueError):
                assess(path,"nonexistent","age")


if __name__ == "__main__":
    unittest.main()
