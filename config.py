"""
config.py - All settings and environment variables.
Load this module first; everything else imports from here.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# --- Anthropic / Claude ---
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-4-6")

# --- Telegram ---
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# --- NewsAPI ---
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
NEWS_QUERY = os.getenv("NEWS_QUERY", "stock market")
NEWS_MAX_RESULTS = int(os.getenv("NEWS_MAX_RESULTS", "10"))

# --- Reddit ---
REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT", "market-bot/1.0")
REDDIT_SUBREDDITS = os.getenv("REDDIT_SUBREDDITS", "wallstreetbets,stocks,investing,options").split(",")
REDDIT_POST_LIMIT = int(os.getenv("REDDIT_POST_LIMIT", "25"))

# --- Stock Data ---
TICKERS = os.getenv("TICKERS", "SPY,QQQ,AAPL,TSLA").split(",")
STOCK_PERIOD = os.getenv("STOCK_PERIOD", "5d")   # yfinance period string

CLAUDE_MAX_TOKENS = int(os.getenv("CLAUDE_MAX_TOKENS", "4096"))
MIN_CONFIDENCE_SIGNALS = int(os.getenv("MIN_CONFIDENCE_SIGNALS", "3"))

# --- Scheduler ---
DAILY_RUN_TIME = os.getenv("DAILY_RUN_TIME", "07:00")  # 24h HH:MM, server local time
