# Yield Curve Analyst

An LLM-powered fixed income research assistant that pulls live yield curve data, computes standard rates analytics, and uses Claude to generate a daily briefing in the style of a sell-side rates strategist.

---

## What it does

```
[FRED API]          US Treasury curve (full tenor), USD swap rates, breakeven inflation
[Yahoo Finance]  →  UK gilt curve (2Y, 5Y, 10Y, 30Y)
[FRED API]          GBP swap rates
        ↓
[analytics.py]      Curve slopes, butterfly spreads, swap spreads, BEI, cross-market
        ↓
[claude_analyst.py] Structured data → Claude → 500-word sell-side commentary
        ↓
[formatter.py]      Terminal briefing + optional Markdown output
```

### Analytics computed

| Category | Metrics |
|---|---|
| **Curve slopes** | 2s10s, 2s30s, 5s30s (USD & GBP), 3m10Y recession flag |
| **Butterfly spreads** | 2s5s10s, 5s10s30s (USD) |
| **Swap spreads** | USD and GBP, across 2Y/5Y/10Y/30Y |
| **Breakeven inflation** | 5Y, 10Y, and 5s10s BEI slope |
| **Cross-market** | US–UK spread at 2Y, 10Y, 30Y |
| **Momentum** | 1-month change in key yields and BEI |

---

## Quickstart

### 1. Clone

```bash
git clone https://github.com/YOUR_USERNAME/yield-curve-analyst.git
cd yield-curve-analyst
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up API keys

```bash
cp .env.example .env
# Edit .env with your keys
```

You need two free API keys:
- **Anthropic**: https://console.anthropic.com
- **FRED**: https://fred.stlouisfed.org/docs/api/api_key.html (Federal Reserve Economic Data — free, instant)

### 4. Run

```bash
# Print briefing to terminal
python main.py

# Also save a Markdown file to briefings/
python main.py --save

# Specify output path
python main.py --save --out my_briefing.md
```

---

## Example output

```
════════════════════════════════════════════════════════════════════════
  YIELD CURVE ANALYST  |  Daily Rates Briefing  |  Friday, 25 April 2025
════════════════════════════════════════════════════════════════════════

  US TREASURY CURVE
  ────────────────────────────────────────────────────────────────────────
  Tenor    Yield      1m Change
  ─────    ─────      ────────
  3M       5.25%
  2Y       4.82%      ↑+12.0bp (1m)
  5Y       4.55%
  10Y      4.48%      ↓ -3.5bp (1m)
  30Y      4.62%      ↓ -8.1bp (1m)

  US CURVE SLOPES
  ────────────────────────────────────────────────────────────────────────
  2s10s:     -34.0bp   │  2s30s:   -20.0bp
  5s30s:      +7.0bp   │  3m10Y:   -77.0bp  ← recession signal
  ...

════════════════════════════════════════════════════════════════════════
  RATES STRATEGY  |  Daily Commentary
════════════════════════════════════════════════════════════════════════

  The front end of the Treasury curve continues to bear the weight of
  repriced Fed expectations, with 2Y yields rising 12bp over the past
  month even as the long end rallied modestly on duration demand from
  pension funds and overseas buyers. The net effect has been a
  meaningful flattening impulse in 2s10s...

  [Full 500-word sell-side commentary from Claude]
```

---

## Data sources

| Data | Source | Frequency |
|---|---|---|
| US Treasuries (full curve) | [FRED](https://fred.stlouisfed.org) | Daily |
| US TIPS breakeven inflation | [FRED](https://fred.stlouisfed.org) | Daily |
| USD ICE swap rates | [FRED](https://fred.stlouisfed.org) | Daily |
| GBP ICE swap rates | [FRED](https://fred.stlouisfed.org) | Daily |
| UK gilt yields | [Yahoo Finance](https://finance.yahoo.com) | Daily |

> **Note on UK gilts**: Yahoo Finance coverage of UK gilt tickers can occasionally lag or be unavailable. For production use, the Bank of England's [IADB API](https://www.bankofengland.co.uk/boeapps/database/) provides definitive daily gilt yields.

---

## Project structure

```
yield_curve_analyst/
├── main.py              # Entry point and CLI
├── config.py            # FRED series IDs, tickers, environment
├── data_fetcher.py      # Live data retrieval (FRED + yfinance)
├── analytics.py         # Slopes, butterflies, swap spreads, BEI
├── claude_analyst.py    # Prompt engineering + Claude API call
├── formatter.py         # Terminal and Markdown rendering
├── requirements.txt
├── .env.example
└── briefings/           # Auto-created; stores Markdown briefings
```

---

## Why this tool

Standard market data terminals give you the numbers. This tool adds the interpretive layer — translating raw yield curve geometry into relative value insight. The rates analytics module encodes genuine fixed income domain knowledge (butterfly conventions, swap spread interpretation, the 3m10Y recession signal) and structures it specifically for LLM consumption, enabling Claude to focus on synthesis and trade ideation rather than arithmetic.

---

## License

MIT
