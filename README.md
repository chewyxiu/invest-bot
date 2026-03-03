# market-bot

Daily AI-powered market briefing delivered to Telegram. Collects headlines, Reddit sentiment, and stock/options data, then synthesises it with Claude into a concise report.

## Architecture

```
scheduler.py        ← entry point, runs pipeline daily via schedule
├── collectors/
│   ├── news_collector.py    ← NewsAPI headlines
│   ├── reddit_collector.py  ← WSB + subreddit sentiment
│   └── stock_data.py        ← yfinance price + options data
├── analyser.py     ← Claude API synthesis engine
├── bot.py          ← Telegram formatter + sender
└── config.py       ← all settings loaded from .env
```

## Setup

### 1. Clone and install

```bash
git clone <repo-url>
cd market-bot
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and fill in all keys (see table below).

| Variable | Where to get it |
|---|---|
| `ANTHROPIC_API_KEY` | https://console.anthropic.com |
| `TELEGRAM_BOT_TOKEN` | Create a bot via [@BotFather](https://t.me/BotFather) |
| `TELEGRAM_CHAT_ID` | Send a message to your bot, then call `https://api.telegram.org/bot<TOKEN>/getUpdates` |
| `NEWS_API_KEY` | https://newsapi.org |
| `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` | https://www.reddit.com/prefs/apps → create a "script" app |

### 3. Run locally

```bash
# Run on schedule (blocks, fires at DAILY_RUN_TIME)
python scheduler.py

# Run the pipeline immediately (for testing)
python -c "from scheduler import run_pipeline; run_pipeline()"
```

## Deploy to Railway

1. Push this repo to GitHub.
2. Create a new Railway project → **Deploy from GitHub repo**.
3. Add all variables from `.env` under **Settings → Variables**.
4. Railway will use `railway.toml` to start the scheduler automatically.

## Configuration reference

All tuneable values live in `.env` (see `.env.example`). Key ones:

| Variable | Default | Description |
|---|---|---|
| `TICKERS` | `SPY,QQQ,AAPL,TSLA` | Comma-separated tickers to track |
| `REDDIT_SUBREDDITS` | `wallstreetbets,stocks,investing` | Subreddits to scrape |
| `DAILY_RUN_TIME` | `07:00` | When to fire the pipeline (server local time, 24h) |
| `CLAUDE_MODEL` | `claude-opus-4-6` | Claude model to use for analysis |
