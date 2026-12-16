"""Client for sending messages to and receiving updates from Telegram."""

import json
from urllib.request import Request, urlopen


class TelegramBot:
    """Small synchronous client for the Telegram Bot API."""

    API_BASE_URL = "https://api.telegram.org"

    def __init__(self, token=None, request_timeout=10):
        if token is None:
            try:
                from config.settings import TELEGRAM_BOT_TOKEN
            except ModuleNotFoundError as error:
                if error.name != "config":
                    raise
                from src.config.settings import TELEGRAM_BOT_TOKEN

            token = TELEGRAM_BOT_TOKEN

        if not token or not token.strip():
            raise ValueError("Telegram bot token is required")

        self.token = token
        self.request_timeout = request_timeout

    def send_message(self, chat_id, text):
        """Send a text message and return Telegram's message object."""
        if not text or not text.strip():
            raise ValueError("Message text must not be empty")

        return self._call_api("sendMessage", {"chat_id": chat_id, "text": text})

    def get_updates(self, offset=None, poll_timeout=0):
        """Fetch pending bot updates, optionally starting at an update offset."""
        payload = {"timeout": poll_timeout}
        if offset is not None:
            payload["offset"] = offset

        return self._call_api("getUpdates", payload)

    def _call_api(self, method, payload):
        url = "{}/bot{}/{}".format(self.API_BASE_URL, self.token, method)
        request = Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with urlopen(request, timeout=self.request_timeout) as response:
            result = json.loads(response.read().decode("utf-8"))

        if not result.get("ok"):
            raise RuntimeError(result.get("description", "Telegram API request failed"))

        return result.get("result")