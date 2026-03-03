# CLAUDE.md — Project Intelligence for invest-bot

## What This Project Does
Daily swing-trading digest bot. Runs once per day, collects market signals from 3 sources,
feeds them to Claude, and pushes a structured HTML briefing to a Telegram chat.
It is push-only — it does NOT respond to Telegram messages.

## Architecture
- Entry point: `scheduler.py` → `main()` (blocks forever, fires `run_pipeline()` daily)
- Pipeline order: collect → analyse → format → send
- All config in `config.py` via environment variables (never hardcode keys)
- Collectors are independent and return [] / {} on failure — pipeline always continues

## Key Patterns

### Adding a new data source
1. Create `collectors/your_collector.py` with a top-level `fetch_X() -> list[dict] | dict` function
2. Wrap the entire function body in `try/except Exception`; log and return empty on failure
3. Add a `logger = logging.getLogger(__name__)` at module level
4. Import and call it in `scheduler.py`'s `run_pipeline()`, log the count
5. Pass the data into `analyser.build_prompt()` and add a new labelled block to the prompt

### Adding a new ticker
Set the `TICKERS` env var: `TICKERS=SPY,QQQ,AAPL,TSLA,NVDA`
No code changes needed.

### Changing the Claude model
Set `CLAUDE_MODEL=claude-sonnet-4-6` (or any valid model ID).
If switching to a cheaper/smaller model, also lower `CLAUDE_MAX_TOKENS` to match its limits.

### Adjusting confidence threshold
Set `MIN_CONFIDENCE_SIGNALS=2` to get more plays, `4` for maximum strictness.
4 is the maximum (all signals must fire).

### Testing without waiting for the scheduler
```bash
python -c "from scheduler import run_pipeline; run_pipeline()"
```

## Telegram Bot Limitations
- `python-telegram-bot` v20+ is fully async; all bot calls must be inside `async` functions
- Messages are capped at 4096 characters — `bot.py` splits on `\n\n` paragraph boundaries
- Uses HTML parse mode (not MarkdownV2) — MarkdownV2 breaks on `$`, `%`, `(`, `)` in ticker output
- `html.escape()` is called on the raw briefing BEFORE adding `<b>` tags

## Railway Deployment Notes
- `railway.toml` sets start command to `python scheduler.py` with restart-on-failure (×3)
- Railway containers run **UTC**. `DAILY_RUN_TIME=07:00` = 7 AM UTC.
  For 7 AM EST set `DAILY_RUN_TIME=12:00`; for 7 AM PST set `DAILY_RUN_TIME=15:00`
- Set all env vars in Railway's Variables panel — never commit `.env` to git
- No Dockerfile needed; Nixpacks auto-detects Python and installs `requirements.txt`

## Known Gotchas

### yfinance multi-ticker downloads
`yf.download()` returns a DataFrame with a MultiIndex when downloading multiple tickers at once.
The current code downloads one ticker at a time to avoid this complexity.
Use `.squeeze()` on the resulting Series to get a plain Series from a single-column DataFrame.

### Reddit ticker extraction false positives
`_extract_tickers()` uppercases all text and regex-matches 1-5 letter words.
This catches common English words not in the stopword list (US, UK, CEO, IPO, ETF, AI).
The stopword set is in `collectors/reddit_collector.py` as `_TICKER_STOPWORDS`.
Expand it if you see noise in the ticker mention counts.

### PRAW read-only mode
Reddit client is initialised with `read_only=True` — no authentication needed beyond
client_id + client_secret. Use a "script" type app on reddit.com/prefs/apps.

### Claude max_tokens
Default is 4096. The output schema has 4 sections; with 4-6 plays × 7 fields each,
lower values can cause truncation. Bump `CLAUDE_MAX_TOKENS` further if briefings get cut off.

### schedule library timezone
The `schedule` library uses the Python process's local clock with no timezone support.
On Railway (UTC), you must manually offset `DAILY_RUN_TIME`.

## Required Environment Variables
See `.env.example` for the full list. The 5 that are mandatory (no defaults):
- `ANTHROPIC_API_KEY`
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`
- `NEWS_API_KEY`
- `REDDIT_CLIENT_ID` + `REDDIT_CLIENT_SECRET`

## File Layout
```
invest-bot/
├── config.py                    # all env vars + defaults
├── analyser.py                  # Claude prompt builder + API caller
├── bot.py                       # Telegram HTML formatter + sender
├── scheduler.py                 # entry point + daily scheduler
├── collectors/
│   ├── __init__.py
│   ├── news_collector.py        # NewsAPI headlines
│   ├── reddit_collector.py      # Reddit posts + ticker extraction
│   └── stock_data.py            # yfinance price history + options
├── requirements.txt
├── .env.example                 # template — copy to .env and fill in
├── railway.toml                 # Railway deployment config
└── CLAUDE.md                    # this file
```
