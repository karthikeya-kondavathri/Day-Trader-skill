import unittest

from _load import ROOT, load


budget = load("trader-budget", "size")


class IndiaBudgetTests(unittest.TestCase):
    def test_india_profile_uses_inr_limits_and_decimal_sizing_helpers(self):
        cfg = budget.load_config(ROOT + "/trader-budget/config.india.example.json")
        self.assertEqual(cfg["market"], "nse")
        self.assertEqual(cfg["currency"], "INR")
        self.assertEqual(cfg["max_order_usd"], 25000)
        self.assertEqual(budget.round_cent("100.005"), 100.01)
        self.assertEqual(budget.shares_for("1000.00", "333.33"), 3)


if __name__ == "__main__":
    unittest.main()
