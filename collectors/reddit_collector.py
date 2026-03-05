"""
reddit_collector.py
Scrapes WSB and other subreddits via public JSON API (no auth required).
Returns ticker mentions, sentiment signals, and top post summaries.
"""

import re
import requests
from collections import Counter
from config import REDDIT_USER_AGENT, REDDIT_SUBREDDITS, MAX_REDDIT_POSTS

# Common tickers to ignore (too generic / noise)
IGNORE_TICKERS = {
    "A", "I", "IT", "OR", "ARE", "FOR", "ALL", "BE", "AT", "GO",
    "SO", "AM", "PM", "DD", "OP", "OC", "EV", "AI", "IPO", "CEO",
    "GDP", "CPI", "FED", "ETF", "FDA", "SEC", "IMF", "WHO", "NATO",
    "EOD", "ATH", "ATL", "DCA", "YOY", "QOQ", "MOM", "US", "UK",
}

# Regex: uppercase words 1–5 chars (crude ticker detector)
TICKER_RE = re.compile(r'\b([A-Z]{1,5})\b')

BULLISH_WORDS = {"moon", "bull", "long", "calls", "buy", "🚀", "upside", "breakout", "squeeze", "rally"}
BEARISH_WORDS = {"puts", "short", "bear", "crash", "dump", "collapse", "sell", "downside", "baghold"}


def _get_posts(subreddit: str, sort: str = "hot", limit: int = 25) -> list[dict]:
    url = f"https://www.reddit.com/r/{subreddit}/{sort}.json"
    try:
        resp = requests.get(
            url,
            params={"limit": limit},
            headers={"User-Agent": REDDIT_USER_AGENT},
            timeout=10,
        )
        resp.raise_for_status()
        posts = resp.json()["data"]["children"]
        return [p["data"] for p in posts]
    except Exception as e:
        print(f"[reddit_collector] Error fetching r/{subreddit} ({sort}): {e}")
        return []


def _sentiment(text: str) -> str:
    text_lower = text.lower()
    bull = sum(1 for w in BULLISH_WORDS if w in text_lower)
    bear = sum(1 for w in BEARISH_WORDS if w in text_lower)
    if bull > bear:
        return "BULLISH"
    elif bear > bull:
        return "BEARISH"
    return "NEUTRAL"


def _extract_tickers(text: str) -> list[str]:
    found = TICKER_RE.findall(text)
    return [t for t in found if t not in IGNORE_TICKERS and len(t) >= 2]


def fetch_reddit() -> dict:
    """
    Returns:
        {
            "top_posts": [...],           # list of {title, score, sentiment, url}
            "ticker_mentions": {...},     # Counter of ticker -> mention count
            "overall_sentiment": str,     # BULLISH / BEARISH / NEUTRAL
            "hot_tickers": [...]          # top 10 most mentioned tickers
        }
    """
    all_posts = []
    ticker_counter: Counter = Counter()
    bull_count = 0
    bear_count = 0

    for sub in REDDIT_SUBREDDITS:
        posts = _get_posts(sub, sort="hot", limit=MAX_REDDIT_POSTS // len(REDDIT_SUBREDDITS))
        for p in posts:
            title    = p.get("title", "")
            selftext = p.get("selftext", "")
            score    = p.get("score", 0)
            url      = f"https://reddit.com{p.get('permalink', '')}"
            full_text = title + " " + selftext

            sent = _sentiment(full_text)
            if sent == "BULLISH":
                bull_count += 1
            elif sent == "BEARISH":
                bear_count += 1

            tickers = _extract_tickers(full_text)
            ticker_counter.update(tickers)

            all_posts.append({
                "subreddit": sub,
                "title":     title,
                "score":     score,
                "sentiment": sent,
                "url":       url,
                "tickers":   list(set(tickers)),
            })

    overall = (
        "BULLISH" if bull_count > bear_count
        else "BEARISH" if bear_count > bull_count
        else "NEUTRAL"
    )

    hot_tickers = [t for t, _ in ticker_counter.most_common(15)]

    # sort posts by score descending, take top 10 for digest
    top_posts = sorted(all_posts, key=lambda x: x["score"], reverse=True)[:10]

    result = {
        "top_posts":        top_posts,
        "ticker_mentions":  dict(ticker_counter.most_common(20)),
        "overall_sentiment": overall,
        "hot_tickers":      hot_tickers,
        "bull_post_count":  bull_count,
        "bear_post_count":  bear_count,
    }

    print(f"[reddit_collector] Processed {len(all_posts)} posts. "
          f"Overall: {overall} (🐂 {bull_count} / 🐻 {bear_count}). "
          f"Hot tickers: {hot_tickers[:5]}")
    return result


if __name__ == "__main__":
    data = fetch_reddit()
    print("\nTop posts:")
    for p in data["top_posts"][:5]:
        print(f"  [{p['sentiment']}] {p['title'][:80]} (score: {p['score']})")
    print(f"\nMost mentioned tickers: {data['ticker_mentions']}")
