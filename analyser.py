"""
analyser.py - Claude API synthesis engine.
Takes collected data and returns a structured market briefing as a string.
"""

import anthropic

from config import ANTHROPIC_API_KEY, CLAUDE_MODEL, CLAUDE_MAX_TOKENS, MIN_CONFIDENCE_SIGNALS


def build_prompt(headlines: list[dict], reddit_data: dict, prices: dict, options: dict) -> str:
    """
    Assemble all collected data into a single prompt string for Claude.

    Args:
        headlines:   Output of news_collector.fetch_headlines()
        reddit_data: Output of reddit_collector.fetch_reddit()
        prices:      Output of stock_data.fetch_price_history()
        options:     Output of stock_data.fetch_options_summary()

    Returns:
        Formatted prompt string.
    """
    # --- HEADLINES block ---
    headline_lines = []
    for article in headlines[:15]:
        source = article.get("source", "Unknown")
        title = article.get("title", "")
        headline_lines.append(f"- [{source}] {title}")
    headlines_block = "\n".join(headline_lines) if headline_lines else "No headlines available."

    # --- REDDIT BUZZ block ---
    ticker_mentions = reddit_data.get("ticker_mentions", {})
    overall_sentiment = reddit_data.get("overall_sentiment", "NEUTRAL")
    bull_count = reddit_data.get("bull_post_count", 0)
    bear_count = reddit_data.get("bear_post_count", 0)
    top_posts = reddit_data.get("top_posts", [])

    ticker_lines = [f"  {ticker}: {count} mentions" for ticker, count in list(ticker_mentions.items())[:20]]
    post_lines = [
        f"  [{p['sentiment']}] [{p['subreddit']}] {p['title']} (score={p['score']})"
        for p in top_posts[:10]
    ]

    reddit_block = f"Overall sentiment: {overall_sentiment} (bullish posts: {bull_count}, bearish posts: {bear_count})\n"
    reddit_block += "Top ticker mentions:\n" + "\n".join(ticker_lines) if ticker_lines else "No ticker mentions."
    if post_lines:
        reddit_block += "\n\nTop posts:\n" + "\n".join(post_lines)

    # --- PRICE & VOLUME block ---
    price_lines = []
    for ticker, data in prices.items():
        pct = data.get("pct_change", 0.0)
        vol_avg = data.get("volume_avg", 0)
        vol_ratio = data.get("volume_ratio", 0.0)
        flag = f"  [UNUSUAL VOLUME x{vol_ratio:.1f}]" if vol_ratio > 1.5 else ""
        price_lines.append(
            f"  {ticker}: {pct:+.2f}% | avg_vol={vol_avg:,.0f}{flag}"
        )
    price_block = "\n".join(price_lines) if price_lines else "No price data available."

    # --- OPTIONS FLOW block ---
    options_lines = []
    for ticker, data in options.items():
        pcr = data.get("put_call_ratio")
        if pcr is None:
            pcr_str = "N/A"
            skew_flag = ""
        else:
            pcr_str = f"{pcr:.2f}"
            skew_flag = "  (BULLISH SKEW)" if pcr < 0.7 else ("  (BEARISH SKEW)" if pcr > 1.3 else "")

        top_call_strike = data.get("top_call_strike")
        top_call_vol = data.get("top_call_volume", 0)
        oi_flag = "  [UNUSUAL CALL OI]" if data.get("unusual_call_oi") else ""

        call_info = f"top call: ${top_call_strike} (vol={top_call_vol:,.0f})" if top_call_strike else "no call data"
        options_lines.append(
            f"  {ticker}: P/C ratio={pcr_str}{skew_flag} | {call_info}{oi_flag}"
        )
    options_block = "\n".join(options_lines) if options_lines else "No options data available."

    # --- Assemble prompt ---
    prompt = f"""You are an expert swing trader producing a daily market briefing.

Below is today's collected market data. Analyse it and produce a structured briefing.

=== HEADLINES ===
{headlines_block}

=== REDDIT BUZZ ===
{reddit_block}

=== PRICE & VOLUME ===
{price_block}

=== OPTIONS FLOW ===
{options_block}

---

HIGH CONFIDENCE FILTER: Only include a play if at least {MIN_CONFIDENCE_SIGNALS} of these signals are present:
  1. News catalyst (ticker mentioned in headlines)
  2. Unusual options flow (P/C ratio < 0.7 or unusual OI or high call volume)
  3. Price/volume trend (significant % move AND/OR volume_ratio > 1.5)
  4. Reddit buzz (ticker appears >= 5 times in mention count)

Produce your briefing in exactly this format (no JSON, plain text with these exact section headers):

MARKET OVERVIEW
[3-4 bullet points, one per line, each starting with "- ". Cover: broad trend, key index action, volatility/macro context, sector rotation]

HIGH CONFIDENCE PLAYS
[For each qualifying play:]
TICKER: <symbol>
DIRECTION: <LONG or SHORT>
ENTRY ZONE: <price range>
STOP LOSS: <price>
TARGET: <price or range>
SIGNALS: <list which of the 4 signals triggered>
THESIS: <1-2 sentence rationale>

RISKS TO WATCH
[1-3 bullet points, one per line, each starting with "- "]
"""
    return prompt


def analyse(headlines: list[dict], reddit_data: dict, prices: dict, options: dict) -> str:
    """
    Send the assembled prompt to Claude and return its response text.

    Returns:
        Claude's market briefing as a plain string.
    """
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    prompt = build_prompt(headlines, reddit_data, prices, options)
    msg = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=CLAUDE_MAX_TOKENS,
        messages=[{"role": "user", "content": prompt}],
    )
    return msg.content[0].text
