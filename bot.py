"""
bot.py - Telegram formatter and sender.
Formats the Claude briefing and pushes it to the configured chat.
"""

import asyncio
import html
from datetime import date

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

_SECTION_HEADERS = [
    "MARKET OVERVIEW",
    "HIGH CONFIDENCE PLAYS",
    "KEY LEVELS",
    "RISKS TO WATCH",
]

_FIELD_LABELS = [
    "TICKER:",
    "DIRECTION:",
    "ENTRY ZONE:",
    "STOP LOSS:",
    "TARGET:",
    "SIGNALS:",
    "THESIS:",
]


def format_message(briefing: str) -> str:
    """
    Wrap the raw briefing in Telegram-friendly HTML formatting.

    Args:
        briefing: Plain text output from analyser.analyse()

    Returns:
        HTML-formatted string ready to send via Telegram.
    """
    safe = html.escape(briefing)

    for header in _SECTION_HEADERS:
        safe = safe.replace(html.escape(header), f"<b>{html.escape(header)}</b>")

    for label in _FIELD_LABELS:
        safe = safe.replace(html.escape(label), f"<b>{html.escape(label)}</b>")

    today = date.today().strftime("%Y-%m-%d")
    header_line = f"<b>Daily Swing-Trading Digest — {today}</b>\n\n"
    footer_line = f"\n\n<i>Powered by Claude ({CLAUDE_MODEL_TAG()})</i>"

    return header_line + safe + footer_line


def CLAUDE_MODEL_TAG() -> str:
    try:
        from config import CLAUDE_MODEL
        return CLAUDE_MODEL
    except Exception:
        return "Claude"


def send_message(text: str) -> None:
    """
    Send a message to TELEGRAM_CHAT_ID via the bot.
    Splits messages longer than 4096 characters on paragraph boundaries.

    Args:
        text: Formatted HTML message string.
    """
    from telegram import Bot
    from telegram.constants import ParseMode

    MAX_LEN = 4096

    if len(text) <= MAX_LEN:
        chunks = [text]
    else:
        paragraphs = text.split("\n\n")
        chunks = []
        current = ""
        for para in paragraphs:
            candidate = current + ("\n\n" if current else "") + para
            if len(candidate) <= MAX_LEN:
                current = candidate
            else:
                if current:
                    chunks.append(current)
                # If a single paragraph exceeds MAX_LEN, force-split it
                if len(para) > MAX_LEN:
                    for i in range(0, len(para), MAX_LEN):
                        chunks.append(para[i:i + MAX_LEN])
                    current = ""
                else:
                    current = para
        if current:
            chunks.append(current)

    async def _send_all():
        async with Bot(token=TELEGRAM_BOT_TOKEN) as bot:
            for chunk in chunks:
                await bot.send_message(
                    chat_id=TELEGRAM_CHAT_ID,
                    text=chunk,
                    parse_mode=ParseMode.HTML,
                )

    asyncio.run(_send_all())
