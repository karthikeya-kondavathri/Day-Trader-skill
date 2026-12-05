import datetime
import unittest

from _load import load


entry = load("trader-entry", "entry")


class EntryMarketProfileTests(unittest.TestCase):
    def tearDown(self):
        entry.configure_market("us")

    def test_nse_preserves_suffix_and_rejects_bse_symbol(self):
        entry.configure_market("nse")
        self.assertEqual(entry.canonical_symbol("reliance"), "RELIANCE.NS")
        self.assertEqual(entry.yahoo_symbol("RELIANCE.NS"), "RELIANCE.NS")
        with self.assertRaises(entry.EntryError):
            entry.canonical_symbol("RELIANCE.BO")

    def test_bse_preserves_suffix_and_rejects_nse_symbol(self):
        entry.configure_market("bse")
        self.assertEqual(entry.canonical_symbol("500325"), "500325.BO")
        self.assertEqual(entry.yahoo_symbol("500325.BO"), "500325.BO")
        with self.assertRaises(entry.EntryError):
            entry.canonical_symbol("500325.NS")

    def test_india_uses_ist_session_and_rejects_holiday(self):
        entry.configure_market("nse")
        self.assertEqual(entry.parse_now("2026-10-21 09:15"), datetime.datetime(2026, 10, 21, 3, 45))
        self.assertEqual(entry.session(datetime.date(2026, 10, 21)),
                         (datetime.time(9, 15), datetime.time(15, 30)))
        self.assertFalse(entry.trading_day(datetime.date(2026, 10, 20))[0])
        self.assertFalse(entry.trading_day(datetime.date(2027, 1, 4))[0])


if __name__ == "__main__":
    unittest.main()
