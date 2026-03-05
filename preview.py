from bot import format_message

mock_briefing = """MARKET OVERVIEW
- Tech leading gains while energy and financials lag behind.
- SPY held key support at 510 with moderate volume; QQQ outperforming.
- VIX declining suggests reduced near-term fear but Fed speak tomorrow is a wildcard.
- Rotation into growth names accelerating as yields pull back from recent highs.

HIGH CONFIDENCE PLAYS
TICKER: NVDA
DIRECTION: LONG
ENTRY ZONE: 875-885
STOP LOSS: 860
TARGET: 920
SIGNALS: News catalyst, unusual options flow, Reddit buzz
THESIS: Strong earnings momentum with AI demand accelerating. Call flow unusually heavy at 900 strike.

TICKER: SPY
DIRECTION: SHORT
ENTRY ZONE: 515-517
STOP LOSS: 521
TARGET: 505
SIGNALS: Price/volume trend, options flow
THESIS: Overbought on daily with put/call ratio rising. Watch for reversal at resistance.

RISKS TO WATCH
- Fed speakers tomorrow could reprice rate expectations sharply.
- NVDA earnings revision risk if AI capex guidance disappoints.
- Thin liquidity Friday afternoon may exaggerate moves."""

messages = format_message(mock_briefing)

import re as _re

def _render(msg):
    r = msg
    r = r.replace("LONG", '<span class="long">LONG</span>')
    r = r.replace("SHORT", '<span class="short">SHORT</span>')
    r = r.replace("\n", "<br>")
    return r

bubbles_html = "\n".join(
    f'<div class="bubble">{_render(m)}<div class="timestamp">07:00 ✓✓</div></div>'
    for m in messages
)

html_page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Telegram Message Preview</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}

    body {{
      background: #0e1621;
      min-height: 100vh;
      display: flex;
      justify-content: center;
      align-items: flex-start;
      padding: 48px 16px;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 14px;
      color: #e8e8e8;
    }}

    .chat-wrap {{
      width: 100%;
      max-width: 520px;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}

    /* Fake chat header */
    .chat-header {{
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 12px 16px;
      background: #17212b;
      border-radius: 12px 12px 0 0;
      border-bottom: 1px solid #0e1621;
      margin-bottom: 8px;
    }}
    .avatar {{
      width: 38px; height: 38px;
      border-radius: 50%;
      background: linear-gradient(135deg, #2b5278, #4a90d9);
      display: flex; align-items: center; justify-content: center;
      font-size: 18px;
    }}
    .chat-name {{ font-weight: 600; font-size: 15px; }}
    .chat-sub  {{ font-size: 12px; color: #7a9cbf; margin-top: 1px; }}

    /* Message bubble */
    .bubble {{
      background: #2b5278;
      border-radius: 12px 12px 4px 12px;
      padding: 10px 14px 8px;
      line-height: 1.65;
      word-break: break-word;
      box-shadow: 0 1px 4px rgba(0,0,0,0.4);
      position: relative;
      margin-bottom: 8px;
    }}

    .bubble b  {{ font-weight: 700; color: #fff; }}
    .bubble i  {{ font-style: italic; color: #aac8e4; font-size: 12px; }}

    /* Section headers inside bubble */
    .bubble b:first-child {{ font-size: 15px; }}

    /* Timestamp */
    .timestamp {{
      font-size: 11px;
      color: #7a9cbf;
      text-align: right;
      margin-top: 4px;
      padding-right: 2px;
    }}

    /* LONG / SHORT badges */
    .long  {{ background: #1a6b3c; color: #4cde8a; padding: 1px 6px; border-radius: 4px; font-weight: 700; font-size: 12px; }}
    .short {{ background: #6b1a1a; color: #de4c4c; padding: 1px 6px; border-radius: 4px; font-weight: 700; font-size: 12px; }}
  </style>
</head>
<body>
  <div class="chat-wrap">
    <div class="chat-header">
      <div class="avatar">📈</div>
      <div>
        <div class="chat-name">Market Digest Bot</div>
        <div class="chat-sub">bot</div>
      </div>
    </div>
    {bubbles_html}
  </div>
</body>
</html>"""

with open("index.html", "w") as f:
    f.write(html_page)

print("Written to index.html — open it in your browser.")
