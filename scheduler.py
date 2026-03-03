"""
scheduler.py - Entry point. Runs the full data → analyse → send pipeline on a daily schedule.
"""

import logging
import schedule
import time

from config import DAILY_RUN_TIME
from collectors.news_collector import fetch_headlines
from collectors.reddit_collector import fetch_posts
from collectors.stock_data import fetch_price_history, fetch_options_summary
from analyser import analyse
from bot import format_message, send_message

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def run_pipeline() -> None:
    """Execute the full pipeline once: collect → analyse → send."""
    logger.info("Pipeline started.")

    # 1. Collect
    headlines = fetch_headlines()
    logger.info("Headlines collected: %d", len(headlines))

    posts = fetch_posts()
    logger.info("Reddit posts collected: %d", len(posts))

    prices = fetch_price_history()
    logger.info("Price histories collected: %d tickers", len(prices))

    options = fetch_options_summary()
    logger.info("Options summaries collected: %d tickers", len(options))

    # 2. Analyse
    try:
        briefing = analyse(headlines, posts, prices, options)
    except Exception:
        logger.error("Analysis failed", exc_info=True)
        return

    # 3. Format
    try:
        message = format_message(briefing)
    except Exception:
        logger.error("Message formatting failed", exc_info=True)
        return

    # 4. Send
    try:
        send_message(message)
        logger.info("Message sent successfully.")
    except Exception:
        logger.error("Failed to send Telegram message", exc_info=True)

    logger.info("Pipeline complete.")


def main() -> None:
    """Schedule the pipeline and block forever."""
    schedule.every().day.at(DAILY_RUN_TIME).do(run_pipeline)
    logger.info("Scheduler running. Next run at %s.", DAILY_RUN_TIME)

    while True:
        schedule.run_pending()
        time.sleep(60)


if __name__ == "__main__":
    # To run the pipeline immediately (e.g. for testing), call run_pipeline() directly:
    # run_pipeline()
    main()
