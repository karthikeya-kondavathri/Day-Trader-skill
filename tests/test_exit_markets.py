import datetime
import unittest

from _load import load


exit_mod = load("trader-exit", "exit")


class ExitMarketProfileTests(unittest.TestCase):
    def tearDown(self):
        exit_mod.configure_market("us")

    def test_nse_symbol_and_ist_session(self):
        exit_mod.configure_market("nse")
        self.assertEqual(exit_mod.canonical_symbol("reliance"), "RELIANCE.NS")
        self.assertEqual(exit_mod.parse_now("2026-10-21 09:15"), datetime.datetime(2026, 10, 21, 3, 45))
        self.assertEqual(exit_mod.session(datetime.date(2026, 10, 21)),
                         (datetime.time(9, 15), datetime.time(15, 30)))
        self.assertEqual(exit_mod.money("1234.5"), "INR 1,234.50")
        self.assertIsNone(exit_mod.session(datetime.date(2026, 10, 20)))

    def test_bse_rejects_nse_suffix(self):
        exit_mod.configure_market("bse")
        self.assertEqual(exit_mod.canonical_symbol("500325"), "500325.BO")
        with self.assertRaises(exit_mod.PlanError):
            exit_mod.canonical_symbol("500325.NS")


if __name__ == "__main__":
    unittest.main()
