"""
analytics.py — Fixed income curve analytics engine (USD focus).

Computes:
  • Curve slopes  (2s10s, 2s30s, 5s30s, 3m10Y)
  • Butterfly spreads (2s5s10s, 5s10s30s)
  • Breakeven inflation levels and 5s10s BEI slope
  • 1-month momentum for key yields and breakevens

All spreads in basis points. All yields in percent.
"""

from __future__ import annotations
from typing import Optional
import pandas as pd


def spread_bps(leg1: Optional[float], leg2: Optional[float]) -> Optional[float]:
    if leg1 is None or leg2 is None:
        return None
    return round((leg1 - leg2) * 100, 1)


def butterfly_bps(wing1: Optional[float], belly: Optional[float], wing2: Optional[float]) -> Optional[float]:
    """belly − 0.5×(wing1+wing2) in bps. +ve = belly cheap vs wings."""
    if any(x is None for x in [wing1, belly, wing2]):
        return None
    return round((belly - 0.5 * (wing1 + wing2)) * 100, 1)


def _one_month_change(series: pd.Series) -> Optional[float]:
    clean = series.dropna()
    if len(clean) < 2:
        return None
    return round((clean.iloc[-1] - clean.iloc[max(0, len(clean) - 22)]) * 100, 1)


def compute_analytics(market_data: dict) -> dict:
    ust  = market_data["us_treasuries"]
    bei  = market_data["us_breakevens"]
    hist = market_data["history"]

    slopes = {
        "2s10s_bps": spread_bps(ust.get("10Y"), ust.get("2Y")),
        "2s30s_bps": spread_bps(ust.get("30Y"), ust.get("2Y")),
        "5s30s_bps": spread_bps(ust.get("30Y"), ust.get("5Y")),
        "3m10y_bps": spread_bps(ust.get("10Y"), ust.get("3M")),
    }

    butterflies = {
        "2s5s10s_bps":  butterfly_bps(ust.get("2Y"), ust.get("5Y"),  ust.get("10Y")),
        "5s10s30s_bps": butterfly_bps(ust.get("5Y"), ust.get("10Y"), ust.get("30Y")),
    }

    breakevens = {
        "5Y_pct":    bei.get("5Y"),
        "10Y_pct":   bei.get("10Y"),
        "5s10s_bps": spread_bps(bei.get("10Y"), bei.get("5Y")),
    }

    momentum = {
        "us_2y_1m_chg_bps":      _one_month_change(hist.get("us_2y",      pd.Series())),
        "us_10y_1m_chg_bps":     _one_month_change(hist.get("us_10y",     pd.Series())),
        "us_30y_1m_chg_bps":     _one_month_change(hist.get("us_30y",     pd.Series())),
        "us_5y_bei_1m_chg_bps":  _one_month_change(hist.get("us_5y_bei",  pd.Series())),
        "us_10y_bei_1m_chg_bps": _one_month_change(hist.get("us_10y_bei", pd.Series())),
    }

    return {
        "yields":      ust,
        "slopes":      slopes,
        "butterflies": butterflies,
        "breakevens":  breakevens,
        "momentum":    momentum,
    }
