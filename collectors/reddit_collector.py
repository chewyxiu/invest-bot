"""
reddit_collector.py - Scrape top posts and sentiment from configured subreddits.
Returns a list of post dicts for downstream analysis.
"""

import logging
import re

from config import (
    REDDIT_CLIENT_ID,
    REDDIT_CLIENT_SECRET,
    REDDIT_USER_AGENT,
    REDDIT_SUBREDDITS,
    REDDIT_POST_LIMIT,
)

logger = logging.getLogger(__name__)

_TICKER_STOPWORDS = {
    # Articles / prepositions / conjunctions / pronouns (1-4 letters)
    "A", "AN", "AT", "BE", "BY", "DO", "GO", "IF", "IN", "IS",
    "IT", "ME", "MY", "NO", "OF", "ON", "OR", "SO", "TO", "UP",
    "WE", "I",
    # Common 3-letter words
    "THE", "AND", "FOR", "ARE", "NOT", "BUT", "ALL", "CAN", "HAS",
    "WAS", "YOU", "HIM", "HER", "ITS", "OUR", "OUT", "WHO", "HOW",
    "NOW", "NEW", "DID", "GET", "GOT", "MAY", "PUT", "SET", "USE",
    "ANY", "ONE", "TWO", "BIG", "OLD", "LET", "SEE",
    # Finance / trading jargon that isn't a ticker
    "BULL", "BEAR", "YOLO", "FOMO", "MOON", "HOLD", "SELL", "BUY",
    "NEWS", "CALL", "PUTS", "HIGH", "LOW", "LOSS", "GAIN", "CASH",
    "RATE", "OPEN", "TECH", "PLAY", "RISK", "FREE", "NEXT", "MAKE",
    "LAST", "BEST", "GOOD", "JUST", "MORE", "THAN", "THAT", "THIS",
    "WITH", "FROM", "WELL", "THEY", "BEEN", "HAVE", "WILL", "WHAT",
    "VERY", "LONG", "SHORT", "WEEK", "YEAR", "SAYS", "LIKE", "ALSO",
    # Common abbreviations / acronyms that are not tickers
    "US", "UK", "EU", "CEO", "CFO", "COO", "CTO", "IPO", "ETF",
    "AI", "ML", "VC", "PE", "DD", "EV", "OG", "PM", "PR", "RE",
    "TA", "FD", "ATH", "ATL", "AMA", "IMO", "EPS", "GDP", "CPI",
    "FED", "SEC", "IRS", "NYSE", "NASDAQ", "ETH", "BTC",
}


def _extract_tickers(text: str) -> list[str]:
    """Extract potential ticker symbols from text."""
    matches = re.findall(r"\b([A-Z]{1,5})\b", text.upper())
    return [m for m in matches if m not in _TICKER_STOPWORDS]


def _get_client():
    """Initialise and return an authenticated PRAW Reddit client."""
    import praw

    return praw.Reddit(
        client_id=REDDIT_CLIENT_ID,
        client_secret=REDDIT_CLIENT_SECRET,
        user_agent=REDDIT_USER_AGENT,
        read_only=True,
    )


def fetch_posts() -> list[dict]:
    """
    Fetch top posts from each subreddit in REDDIT_SUBREDDITS.

    Returns:
        List of dicts with keys: subreddit, title, score, upvote_ratio,
        num_comments, url, selftext (truncated to 500 chars), tickers
    """
    try:
        reddit = _get_client()
    except Exception as e:
        logger.error("Failed to initialise Reddit client: %s", e)
        return []

    posts = []
    for sub_name in REDDIT_SUBREDDITS:
        try:
            subreddit = reddit.subreddit(sub_name)
            for post in subreddit.hot(limit=REDDIT_POST_LIMIT):
                combined_text = post.title + " " + post.selftext
                tickers = _extract_tickers(combined_text)
                posts.append(
                    {
                        "subreddit": sub_name,
                        "title": post.title,
                        "score": post.score,
                        "upvote_ratio": post.upvote_ratio,
                        "num_comments": post.num_comments,
                        "url": post.url,
                        "selftext": post.selftext[:500],
                        "tickers": tickers,
                    }
                )
        except Exception as e:
            logger.error("Failed to fetch posts from r/%s: %s", sub_name, e)
            continue

    logger.info("Fetched %d reddit posts across %d subreddits", len(posts), len(REDDIT_SUBREDDITS))
    return posts
