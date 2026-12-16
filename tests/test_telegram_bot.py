"""Tests for the Telegram Bot API client."""

import json
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from monitoring.telegram_bot import TelegramBot


class TelegramBotTests(unittest.TestCase):
    def make_response(self, payload):
        response = Mock()
        response.read.return_value = json.dumps(payload).encode("utf-8")
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        return response

    @patch("monitoring.telegram_bot.urlopen")
    def test_send_message_posts_payload_and_returns_message(self, urlopen):
        expected_message = {"message_id": 7, "text": "hello"}
        urlopen.return_value = self.make_response({"ok": True, "result": expected_message})

        result = TelegramBot("test-token").send_message(123, "hello")

        request = urlopen.call_args.args[0]
        self.assertEqual("https://api.telegram.org/bottest-token/sendMessage", request.full_url)
        self.assertEqual({"chat_id": 123, "text": "hello"}, json.loads(request.data))
        self.assertEqual(expected_message, result)

    @patch("monitoring.telegram_bot.urlopen")
    def test_get_updates_returns_updates_with_offset(self, urlopen):
        expected_updates = [{"update_id": 12}]
        urlopen.return_value = self.make_response({"ok": True, "result": expected_updates})

        result = TelegramBot("test-token").get_updates(offset=12, poll_timeout=5)

        request = urlopen.call_args.args[0]
        self.assertTrue(request.full_url.endswith("/getUpdates"))
        self.assertEqual({"timeout": 5, "offset": 12}, json.loads(request.data))
        self.assertEqual(expected_updates, result)

    def test_empty_token_is_rejected(self):
        with self.assertRaises(ValueError):
            TelegramBot("")

    @patch("monitoring.telegram_bot.urlopen")
    def test_api_error_is_raised(self, urlopen):
        urlopen.return_value = self.make_response(
            {"ok": False, "description": "Invalid chat ID"}
        )

        with self.assertRaisesRegex(RuntimeError, "Invalid chat ID"):
            TelegramBot("test-token").send_message(123, "hello")


if __name__ == "__main__":
    unittest.main()