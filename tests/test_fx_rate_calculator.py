import unittest
from datetime import datetime
from decimal import Decimal

from src.fx_rate_calculator import FxRateCalculator


class TestFxRateCalculator(unittest.TestCase):
    def test_missing_date_uses_next_published_rate_and_warns(self) -> None:
        calc = FxRateCalculator()

        # Both weekend dates use Monday, even when Friday is closer.
        for requested_date in ("2026-09-19", "2026-09-20"):
            with self.subTest(requested_date=requested_date):
                with self.assertLogs("src.fx_rate_calculator", level="WARNING") as logs:
                    rate = calc.get_rate("USD", requested_date)

                self.assertEqual(rate, Decimal("1.149"))
                self.assertEqual(
                    logs.records[0].getMessage(),
                    f"No FX rate available for USD on {requested_date}. Using the next "
                    "available rate from 2026-09-21 (1.149 USD per EUR).",
                )

    def test_dates_outside_spreadsheet_range_raise(self) -> None:
        calc = FxRateCalculator()

        for requested_date in ("2016-01-03", "2100-01-01"):
            with self.subTest(requested_date=requested_date):
                with self.assertRaisesRegex(ValueError, "No FX rate available for USD"):
                    calc.get_rate("USD", requested_date)

    def test_real_file_has_usd_decimal_rates(self) -> None:
        calc = FxRateCalculator()  # Uses the default XLS asset
        self.assertIn("USD", calc.currencies)

        # Check a few specific calendar dates where we know data exists
        cases = {
            "2016-01-04": Decimal("1.0898"),
            "2021-02-05": Decimal("1.1983"),
            "2026-03-06": Decimal("1.1561"),
        }

        for date_str, expected in cases.items():
            # String input
            rate_str = calc.get_rate("USD", date_str)
            # date and datetime inputs
            d = datetime.strptime(date_str, "%Y-%m-%d").date()
            rate_date = calc.get_rate("USD", d)
            rate_dt = calc.get_rate("USD", datetime(d.year, d.month, d.day))

            for rate in (rate_str, rate_date, rate_dt):
                self.assertIsInstance(rate, Decimal)
                self.assertEqual(rate, expected)


if __name__ == "__main__":
    unittest.main()
