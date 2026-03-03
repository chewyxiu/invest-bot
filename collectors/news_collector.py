"""
news_collector.py - Fetch top market headlines from NewsAPI.
Returns a list of article dicts for downstream analysis.
"""

import logging

from config import NEWS_API_KEY, NEWS_QUERY, NEWS_MAX_RESULTS

logger = logging.getLogger(__name__)


def fetch_headlines() -> list[dict]:
    """
    Fetch top headlines matching NEWS_QUERY.

    Returns:
        List of dicts with keys: title, description, url, publishedAt, source
    """
    try:
        from newsapi import NewsApiClient

        client = NewsApiClient(api_key=NEWS_API_KEY)
        response = client.get_everything(
            q=NEWS_QUERY,
            language="en",
            sort_by="publishedAt",
            page_size=NEWS_MAX_RESULTS,
        )
        articles = []
        for a in response.get("articles", []):
            if a.get("title") is None:
                continue
            description = a.get("description") or ""
            articles.append(
                {
                    "title": a["title"],
                    "description": description[:300],
                    "url": a.get("url", ""),
                    "publishedAt": a.get("publishedAt", ""),
                    "source": (a.get("source") or {}).get("name", "Unknown"),
                }
            )
        logger.info("Fetched %d headlines", len(articles))
        return articles
    except Exception as e:
        logger.error("Failed to fetch headlines: %s", e)
        return []
