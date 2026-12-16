"""Reusable message templates for Telegram notifications."""


MESSAGE_TEMPLATES = {
    "signal": (
        "📊 Tín hiệu giao dịch\n"
        "Mã: {symbol}\n"
        "Hướng: {direction}\n"
        "Giá vào: {entry_price}\n"
        "Cắt lỗ: {stop_loss}\n"
        "Chốt lời: {take_profit}"
    ),
    "trade_opened": (
        "✅ Đã mở lệnh {direction} {symbol}\n"
        "Khối lượng: {volume}\n"
        "Giá vào: {entry_price}"
    ),
    "trade_closed": (
        "🏁 Đã đóng lệnh {direction} {symbol}\n"
        "Giá đóng: {exit_price}\n"
        "Lãi/lỗ: {profit_loss}"
    ),
    "error": "⚠️ Lỗi: {message}",
}


def render_message(template_name, **values):
    """Render a named message template with the supplied values."""
    try:
        template = MESSAGE_TEMPLATES[template_name]
    except KeyError as error:
        raise ValueError("Unknown message template: {}".format(template_name)) from error

    try:
        return template.format(**values)
    except KeyError as error:
        raise ValueError("Missing template value: {}".format(error.args[0])) from error