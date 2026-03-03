"""
stock_data.py - Fetch price history and options data via yfinance.
Returns structured dicts for each ticker.
"""

import logging

from config import TICKERS, STOCK_PERIOD

logger = logging.getLogger(__name__)


def fetch_price_history() -> dict[str, dict]:
    """
    Fetch OHLCV history for each ticker in TICKERS.

    Returns:
        Dict keyed by ticker symbol. Each value is a dict with keys:
        closes (list[float]), pct_change (float), volume_avg (float),
        volume_latest (float), volume_ratio (float)
    """
    import yfinance as yf

    result = {}
    for ticker in TICKERS:
        try:
            df = yf.download(ticker, period=STOCK_PERIOD, progress=False, auto_adjust=True)
            if df.empty:
                logger.warning("Empty dataframe for %s, skipping", ticker)
                continue
            closes = df["Close"].squeeze().tolist()
            volume_avg = float(df["Volume"].squeeze().mean())
            volume_latest = float(df["Volume"].squeeze().iloc[-1])
            volume_ratio = volume_latest / volume_avg if volume_avg > 0 else 0.0
            result[ticker] = {
                "closes": closes,
                "pct_change": (closes[-1] - closes[0]) / closes[0] * 100 if closes else 0.0,
                "volume_avg": volume_avg,
                "volume_latest": volume_latest,
                "volume_ratio": volume_ratio,
            }
        except Exception as e:
            logger.error("Failed to fetch price history for %s: %s", ticker, e)
            continue

    logger.info("Fetched price history for %d tickers", len(result))
    return result


def fetch_options_summary() -> dict[str, dict]:
    """
    Fetch nearest-expiry options chain summary for each ticker.

    Returns:
        Dict keyed by ticker. Each value contains put_call_ratio,
        most active strike prices, top_call_volume, and unusual_call_oi.
    """
    import yfinance as yf

    result = {}
    for ticker in TICKERS:
        try:
            t = yf.Ticker(ticker)
            if not t.options:
                logger.warning("No options data for %s, skipping", ticker)
                continue
            expiry = t.options[0]
            chain = t.option_chain(expiry)
            calls = chain.calls.copy()
            puts = chain.puts.copy()

            calls["volume"] = calls["volume"].fillna(0)
            calls["openInterest"] = calls["openInterest"].fillna(0)
            puts["volume"] = puts["volume"].fillna(0)
            puts["openInterest"] = puts["openInterest"].fillna(0)

            total_call_vol = float(calls["volume"].sum())
            total_put_vol = float(puts["volume"].sum())

            top_call_row = calls.nlargest(1, "volume")
            top_put_row = puts.nlargest(1, "volume")

            top_call_volume = float(top_call_row["volume"].iloc[0]) if not top_call_row.empty else 0.0
            top_call_strike = float(top_call_row["strike"].iloc[0]) if not top_call_row.empty else None
            top_put_strike = float(top_put_row["strike"].iloc[0]) if not top_put_row.empty else None

            # Unusual call OI: highest-OI strike has >2x the OI of the second highest
            oi_sorted = calls.nlargest(2, "openInterest")
            if len(oi_sorted) >= 2:
                top_oi = float(oi_sorted["openInterest"].iloc[0])
                second_oi = float(oi_sorted["openInterest"].iloc[1])
                unusual_call_oi = second_oi > 0 and top_oi > 2 * second_oi
            else:
                unusual_call_oi = False

            result[ticker] = {
                "expiry": expiry,
                "put_call_ratio": total_put_vol / total_call_vol if total_call_vol > 0 else None,
                "top_call_strike": top_call_strike,
                "top_put_strike": top_put_strike,
                "top_call_volume": top_call_volume,
                "unusual_call_oi": unusual_call_oi,
            }
        except Exception as e:
            logger.error("Failed to fetch options for %s: %s", ticker, e)
            continue

    logger.info("Fetched options summary for %d tickers", len(result))
    return result
