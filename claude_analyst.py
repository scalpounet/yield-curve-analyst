"""
claude_analyst.py — Feeds computed analytics to Claude for sell-side commentary.
"""

from __future__ import annotations
from datetime import date
from typing import Optional
import anthropic
from config import ANTHROPIC_API_KEY

SYSTEM_PROMPT = """You are a senior G10 rates strategist at a major sell-side bank, \
writing the daily fixed income rates commentary distributed to institutional clients.

Your output should:
1. Be written in the precise, confident register of a professional rates research note.
2. Lead with the most market-relevant observation, not a mechanical data recap.
3. Provide relative value interpretation — what spreads imply for positioning and duration risk.
4. Flag any levels that look historically stretched or compressed.
5. Address the inflation picture through the breakeven lens, including the 5s10s BEI slope.
6. Close with 2–3 concrete tactical trade ideas with clear rationale.
7. Length: 450–550 words. Flowing prose paragraphs — no bullet points.
8. Weave in 5–7 key data points rather than listing everything exhaustively.
9. Tone: authoritative, incisive, slightly opinionated. Think Morgan Stanley Rates Research.
"""


def _fmt(v: Optional[float], d: int = 2) -> str:
    return f"{v:.{d}f}" if v is not None else "n/a"


def _build_user_prompt(analytics: dict, as_of: date) -> str:
    y   = analytics["yields"]
    sl  = analytics["slopes"]
    bf  = analytics["butterflies"]
    bei = analytics["breakevens"]
    mom = analytics["momentum"]

    return f"""
DATE: {as_of.strftime("%A, %d %B %Y")}

=== US TREASURY CURVE (%) ===
  2Y: {_fmt(y.get("2Y"))}  |  5Y: {_fmt(y.get("5Y"))}  |  10Y: {_fmt(y.get("10Y"))}  |  30Y: {_fmt(y.get("30Y"))}
  [Front end]  3M: {_fmt(y.get("3M"))}  |  6M: {_fmt(y.get("6M"))}  |  1Y: {_fmt(y.get("1Y"))}

=== CURVE SLOPES (bps) ===
  2s10s: {_fmt(sl.get("2s10s_bps"), 1)}  |  2s30s: {_fmt(sl.get("2s30s_bps"), 1)}  |  5s30s: {_fmt(sl.get("5s30s_bps"), 1)}
  3m10Y (recession flag): {_fmt(sl.get("3m10y_bps"), 1)}

=== BUTTERFLY SPREADS (bps) ===
  2s5s10s: {_fmt(bf.get("2s5s10s_bps"), 1)}  |  5s10s30s: {_fmt(bf.get("5s10s30s_bps"), 1)}
  [+ve = belly cheap vs wings; -ve = belly rich]

=== BREAKEVEN INFLATION (%) ===
  5Y BEI: {_fmt(bei.get("5Y_pct"))}  |  10Y BEI: {_fmt(bei.get("10Y_pct"))}
  5s10s BEI slope: {_fmt(bei.get("5s10s_bps"), 1)} bps

=== 1-MONTH MOMENTUM (bps change) ===
  US 2Y: {_fmt(mom.get("us_2y_1m_chg_bps"), 1)}  |  US 10Y: {_fmt(mom.get("us_10y_1m_chg_bps"), 1)}  |  US 30Y: {_fmt(mom.get("us_30y_1m_chg_bps"), 1)}
  5Y BEI: {_fmt(mom.get("us_5y_bei_1m_chg_bps"), 1)}  |  10Y BEI: {_fmt(mom.get("us_10y_bei_1m_chg_bps"), 1)}

---
Please write today's USD rates strategy daily briefing.
""".strip()


def generate_commentary(analytics: dict) -> str:
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": _build_user_prompt(analytics, date.today())}],
    )
    return message.content[0].text
