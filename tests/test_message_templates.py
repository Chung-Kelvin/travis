"""Tests for reusable Telegram message templates."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from monitoring.message_templates import render_message


class MessageTemplateTests(unittest.TestCase):
    def test_renders_signal_template(self):
        message = render_message(
            "signal",
            symbol="EURUSD",
            direction="BUY",
            entry_price="1.0800",
            stop_loss="1.0750",
            take_profit="1.0900",
        )

        self.assertIn("Tín hiệu giao dịch", message)
        self.assertIn("EURUSD", message)
        self.assertIn("Chốt lời: 1.0900", message)

    def test_renders_trade_closed_template(self):
        message = render_message(
            "trade_closed",
            direction="SELL",
            symbol="EURUSD",
            exit_price="1.0700",
            profit_loss="25.50 USD",
        )

        self.assertIn("Đã đóng lệnh SELL EURUSD", message)
        self.assertIn("Lãi/lỗ: 25.50 USD", message)

    def test_unknown_template_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unknown message template"):
            render_message("not_a_template")

    def test_missing_template_value_is_reported(self):
        with self.assertRaisesRegex(ValueError, "symbol"):
            render_message("trade_opened", direction="BUY")


if __name__ == "__main__":
    unittest.main()