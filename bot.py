"""
bot.py - Telegram formatter and sender.
Formats the Claude briefing and pushes it to the configured chat.
"""

import asyncio
import html
import re
from datetime import date

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

_SECTION_HEADERS = {
    "MARKET OVERVIEW":       "📊 MARKET OVERVIEW",
    "HIGH CONFIDENCE PLAYS": "🎯 HIGH CONFIDENCE PLAYS",
    "RISKS TO WATCH":        "⚠️ RISKS TO WATCH",
}

_DIVIDER = "──────────────────"

_FIELD_LABELS = [
    "TICKER:",
    "DIRECTION:",
    "ENTRY ZONE:",
    "STOP LOSS:",
    "TARGET:",
    "SIGNALS:",
    "THESIS:",
]


def format_message(briefing: str) -> list[str]:
    """
    Wrap the raw briefing in Telegram-friendly HTML formatting.
    Returns a list of messages — RISKS TO WATCH is split into a second message.

    Args:
        briefing: Plain text output from analyser.analyse()

    Returns:
        List of HTML-formatted strings ready to send via Telegram.
    """
    safe = html.escape(briefing)

    for header, styled in _SECTION_HEADERS.items():
        safe = safe.replace(html.escape(header), f"{_DIVIDER}\n<b>{styled}</b>")

    for label in _FIELD_LABELS:
        safe = safe.replace(html.escape(label), f"<b>{html.escape(label)}</b>")

    # Highlight direction
    safe = re.sub(r"(<b>DIRECTION:</b> )LONG\b",  r"\1📈 LONG",  safe)
    safe = re.sub(r"(<b>DIRECTION:</b> )SHORT\b", r"\1📉 SHORT", safe)

    # Hyperlink ticker symbols to Yahoo Finance
    safe = re.sub(
        r"(<b>TICKER:</b> )([A-Z]{1,5})\b",
        lambda m: f'{m.group(1)}<a href="https://finance.yahoo.com/quote/{m.group(2)}">{m.group(2)}</a>',
        safe,
    )

    # Style bullet points — convert then add blank line before each for spacing
    safe = re.sub(r"^- ", "• ", safe, flags=re.MULTILINE)
    safe = re.sub(r"\n(• )", r"\n\n\1", safe)

    today = date.today().strftime("%B %-d, %Y")
    header_line = f"<b>📈 Daily Swing-Trading Digest</b>\n<i>{today}</i>\n"

    # Split RISKS TO WATCH into a second message
    risks_marker = f"<b>⚠️ RISKS TO WATCH</b>"
    if risks_marker in safe:
        main_part, risks_part = safe.split(risks_marker, 1)
        return [
            header_line + main_part.rstrip(),
            risks_marker + risks_part.rstrip(),
        ]

    return [header_line + safe + footer_line]


def CLAUDE_MODEL_TAG() -> str:
    try:
        from config import CLAUDE_MODEL
        return CLAUDE_MODEL
    except Exception:
        return "Claude"


def send_message(messages: list[str]) -> None:
    """
    Send a list of messages to TELEGRAM_CHAT_ID via the bot.
    Each message is split into ≤4096-char chunks if needed.

    Args:
        messages: List of HTML-formatted strings from format_message().
    """
    from telegram import Bot
    from telegram.constants import ParseMode

    MAX_LEN = 4096

    def _chunk(text: str) -> list[str]:
        if len(text) <= MAX_LEN:
            return [text]
        paragraphs = text.split("\n\n")
        chunks, current = [], ""
        for para in paragraphs:
            candidate = current + ("\n\n" if current else "") + para
            if len(candidate) <= MAX_LEN:
                current = candidate
            else:
                if current:
                    chunks.append(current)
                if len(para) > MAX_LEN:
                    for i in range(0, len(para), MAX_LEN):
                        chunks.append(para[i:i + MAX_LEN])
                    current = ""
                else:
                    current = para
        if current:
            chunks.append(current)
        return chunks

    all_chunks = [chunk for msg in messages for chunk in _chunk(msg)]

    async def _send_all():
        async with Bot(token=TELEGRAM_BOT_TOKEN) as bot:
            for chunk in all_chunks:
                await bot.send_message(
                    chat_id=TELEGRAM_CHAT_ID,
                    text=chunk,
                    parse_mode=ParseMode.HTML,
                    disable_web_page_preview=True,
                )

    asyncio.run(_send_all())
