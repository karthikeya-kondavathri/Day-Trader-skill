import datetime
import unittest

from _load import load


check = load("trader-risk", "check")


def indian_config():
    return {
        "market": "nse", "currency": "INR", "paper": True, "budget": 100000,
        "max_order_inr": 25000, "min_order_inr": 500,
        "max_loss_per_trade_inr": 1000, "max_daily_loss_inr": 3000,
        "max_position_pct": 25, "max_trades_per_day": 3, "max_orders_per_day": 10,
        "require_stop": True, "min_reward_risk": 1, "no_entries_before": "09:30",
        "no_entries_after": "15:00", "allow_short": False,
    }


def reliance_order(currency="INR"):
    return {
        "symbol": "RELIANCE.NS", "side": "buy", "qty": "10", "type": "market",
        "time_in_force": "day", "order_class": "bracket", "currency": currency,
        "take_profit_limit_price": "130.00", "stop_loss_stop_price": "110.00",
        "plan": {"entry": 120.00, "stop": 110.00, "target": 130.00, "currency": currency},
    }


class IndiaRisk(unittest.TestCase):
    def test_inr_order_uses_ist_session_and_inr_limits(self):
        result = check.check([reliance_order()], indian_config(), prices={"RELIANCE.NS": 120},
                             now=datetime.datetime(2026, 10, 21, 4, 30))
        self.assertEqual(result["results"][0]["verdict"], "PASS")

    def test_currency_cannot_cross_market_boundary(self):
        with self.assertRaises(check.RiskError):
            check.check([reliance_order("USD")], indian_config(), prices={"RELIANCE.NS": 120},
                        now=datetime.datetime(2026, 10, 21, 4, 30))

    def test_indian_holiday_blocks_entry(self):
        result = check.check([reliance_order()], indian_config(), prices={"RELIANCE.NS": 120},
                             now=datetime.datetime(2026, 10, 20, 4, 30))
        self.assertEqual(result["results"][0]["verdict"], "BLOCK")
        self.assertIn("market is closed", " ".join(result["results"][0]["reasons"]))
