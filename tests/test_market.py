import datetime
import unittest

from trader_common import market


class MarketProfiles(unittest.TestCase):
    def test_indian_yahoo_symbols_keep_their_exchange_suffix(self):
        self.assertEqual(market.yahoo_symbol("reliance", "nse"), "RELIANCE.NS")
        self.assertEqual(market.yahoo_symbol("500325", "bse"), "500325.BO")
        self.assertEqual(market.yahoo_symbol("BRK.B", "us"), "BRK-B")

    def test_wrong_exchange_and_invalid_symbol_are_rejected(self):
        with self.assertRaises(market.MarketError):
            market.normalize_symbol("RELIANCE.BO", "nse")
        with self.assertRaises(market.MarketError):
            market.normalize_symbol("BAD SYMBOL", "bse")

    def test_currency_cannot_be_overridden(self):
        with self.assertRaises(market.MarketError):
            market.profile_from_config({"market": "nse", "currency": "USD"})

    def test_india_session_and_calendar(self):
        self.assertEqual(market.session("nse"), (datetime.time(9, 15), datetime.time(15, 30)))
        self.assertFalse(market.trading_day(datetime.date(2026, 10, 20), "nse")[0])
        self.assertTrue(market.trading_day(datetime.date(2026, 10, 21), "bse")[0])
        self.assertFalse(market.trading_day(datetime.date(2027, 1, 4), "nse")[0])

    def test_ist_conversion_is_fixed_offset(self):
        utc = datetime.datetime(2026, 6, 1, 4, 0)
        self.assertEqual(market.to_local(utc, "nse"), datetime.datetime(2026, 6, 1, 9, 30))
        self.assertEqual(market.local_to_utc(market.to_local(utc, "bse"), "bse"), utc)
