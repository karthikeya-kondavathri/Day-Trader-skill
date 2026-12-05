import datetime
import unittest
from unittest.mock import patch

from _load import load


news = load("trader-news", "news")


class _Fetcher:
    def __init__(self):
        self.urls = []

    def get(self, url, name, sec=False):
        self.urls.append((url, sec))
        return b"<rss/>"


class NewsMarketProfileTests(unittest.TestCase):
    def tearDown(self):
        news.configure_market("us")

    def test_nse_symbol_and_ist_timezone(self):
        news.configure_market("nse")
        self.assertEqual(news.canonical_symbol("reliance"), "RELIANCE.NS")
        self.assertEqual(news.yahoo_symbol("RELIANCE.NS"), "RELIANCE.NS")
        utc = datetime.datetime(2026, 10, 21, 4, 0, tzinfo=datetime.timezone.utc)
        self.assertEqual(news.to_eastern(utc), datetime.datetime(2026, 10, 21, 9, 30))
        with self.assertRaises(news.NewsError):
            news.canonical_symbol("RELIANCE.BO")

    def test_bse_skips_sec_and_labels_filings_unavailable(self):
        news.configure_market("bse")
        fetcher = _Fetcher()
        errors = []
        with patch.object(news, "parse_rss", return_value=[]):
            items = news.collect(fetcher, {"500325.BO": None}, {}, sec=True, errors=errors)
        self.assertEqual(items, [])
        self.assertTrue(any("SEC filings unavailable" in error for error in errors))
        self.assertFalse(any(is_sec for _, is_sec in fetcher.urls))


if __name__ == "__main__":
    unittest.main()
