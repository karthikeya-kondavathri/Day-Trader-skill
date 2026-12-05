import datetime
import unittest

from _load import load


tm = load("trader-timemachine", "timemachine")


class TimeMachineMarketProfileTests(unittest.TestCase):
    def tearDown(self):
        tm.configure_market("us")

    def test_nse_symbol_timezone_and_session_length(self):
        tm.configure_market("nse")
        self.assertEqual(tm.canonical_symbol("reliance"), "RELIANCE.NS")
        self.assertEqual(tm.parse_now("2026-10-21 09:15"), datetime.datetime(2026, 10, 21, 3, 45))
        self.assertEqual(tm.OPEN_MIN, 9 * 60 + 15)
        self.assertEqual(tm.CLOSE_MIN, 15 * 60 + 30)
        self.assertEqual(tm.SESSION_BARS, 75)

    def test_bse_suffix_and_plan_metadata_validation(self):
        tm.configure_market("bse")
        self.assertEqual(tm.canonical_symbol("500325"), "500325.BO")
        with self.assertRaises(tm.TMError):
            tm.canonical_symbol("500325.NS")
        bad = {"symbol": "500325.BO", "market": "nse", "currency": "INR", "side": "buy",
               "date": "2026-10-21", "entry": 100, "stop": 99, "target": 102,
               "entry_time": "09:30", "interval": "5m"}
        with self.assertRaises(tm.TMError):
            tm.normalize_plan(bad)

    def test_india_holiday_plan_is_rejected(self):
        tm.configure_market("nse")
        plan = {"symbol": "RELIANCE.NS", "market": "nse", "currency": "INR", "side": "buy",
                "date": "2026-10-20", "entry": 100, "stop": 99, "target": 102,
                "entry_time": "09:30", "interval": "5m"}
        with self.assertRaises(tm.TMError):
            tm.normalize_plan(plan)


if __name__ == "__main__":
    unittest.main()
