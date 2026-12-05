import datetime
import types
import unittest

from _load import load


scan = load("trader-scanner", "scan")


class ScannerMarketProfileTests(unittest.TestCase):
    def tearDown(self):
        scan.configure_market("us")

    def test_nse_symbols_keep_yahoo_suffix_and_reject_bse_suffix(self):
        scan.configure_market("nse")
        self.assertEqual(scan.to_yahoo("reliance"), "RELIANCE.NS")
        self.assertEqual(scan.to_yahoo("RELIANCE.NS"), "RELIANCE.NS")
        with self.assertRaises(scan.ScanError):
            scan.to_yahoo("RELIANCE.BO")

    def test_bse_symbols_keep_yahoo_suffix_and_reject_nse_suffix(self):
        scan.configure_market("bse")
        self.assertEqual(scan.to_yahoo("500325"), "500325.BO")
        self.assertEqual(scan.to_yahoo("500325.BO"), "500325.BO")
        with self.assertRaises(scan.ScanError):
            scan.to_yahoo("500325.NS")

    def test_symbol_lists_are_validated_against_selected_market(self):
        scan.configure_market("nse")
        args = types.SimpleNamespace(symbols="RELIANCE.BO", watchlist=None, universe=None, limit=None)
        with self.assertRaises(scan.ScanError):
            scan.read_symbols(args)

    def test_india_uses_ist_regular_session_and_fail_closed_holidays(self):
        scan.configure_market("nse")
        self.assertEqual(scan.parse_now("2026-10-21 09:30"), datetime.datetime(2026, 10, 21, 4, 0))
        self.assertEqual(scan.session(datetime.date(2026, 10, 21)),
                         (datetime.time(9, 15), datetime.time(15, 30)))
        self.assertFalse(scan.trading_day(datetime.date(2026, 10, 20))[0])
        self.assertFalse(scan.trading_day(datetime.date(2027, 1, 4))[0])
        self.assertEqual(scan.money(1234.5), "INR 1,234.50")


if __name__ == "__main__":
    unittest.main()
