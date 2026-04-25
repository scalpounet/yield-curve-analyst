"""
data_fetcher.py — Retrieves live market data from FRED.

Sources:
  • FRED: US Treasuries (full curve) + US breakeven inflation

Note: UK gilt data requires a paid terminal (Bloomberg/Refinitiv).
The tool focuses on the USD rates complex where free data is reliable.
"""

from __future__ import annotations

import warnings
from datetime import date, timedelta
from typing import Optional

import pandas as pd
from fredapi import Fred

from config import (
    FRED_API_KEY,
    HISTORY_DAYS,
    US_BREAKEVEN_SERIES,
    US_TREASURY_SERIES,
)

warnings.filterwarnings("ignore")


def _fred_client() -> Fred:
    if not FRED_API_KEY:
        raise EnvironmentError(
            "FRED_API_KEY not set. Get a free key at https://fred.stlouisfed.org/docs/api/api_key.html"
        )
    return Fred(api_key=FRED_API_KEY)


def _latest(series: pd.Series) -> Optional[float]:
    clean = series.dropna()
    return float(clean.iloc[-1]) if not clean.empty else None


def _fetch_fred_series(fred: Fred, series_map: dict, observation_start: str) -> dict:
    results: dict[str, Optional[float]] = {}
    for tenor, series_id in series_map.items():
        try:
            data = fred.get_series(series_id, observation_start=observation_start)
            results[tenor] = _latest(data)
        except Exception as exc:
            print(f"  [WARN] FRED series {series_id} ({tenor}): {exc}")
            results[tenor] = None
    return results


def _fetch_fred_history(fred: Fred, series_id: str, observation_start: str) -> pd.Series:
    try:
        return fred.get_series(series_id, observation_start=observation_start)
    except Exception:
        return pd.Series(dtype=float)


def fetch_all_market_data() -> dict:
    fred = _fred_client()
    obs_start = (date.today() - timedelta(days=HISTORY_DAYS + 10)).strftime("%Y-%m-%d")

    print("Fetching US Treasury curve from FRED…")
    us_treasuries = _fetch_fred_series(fred, US_TREASURY_SERIES, obs_start)

    print("Fetching US breakeven inflation from FRED…")
    us_breakevens = _fetch_fred_series(fred, US_BREAKEVEN_SERIES, obs_start)

    hist_start = (date.today() - timedelta(days=HISTORY_DAYS + 5)).strftime("%Y-%m-%d")
    history = {
        "us_2y":      _fetch_fred_history(fred, US_TREASURY_SERIES["2Y"],   hist_start),
        "us_10y":     _fetch_fred_history(fred, US_TREASURY_SERIES["10Y"],  hist_start),
        "us_30y":     _fetch_fred_history(fred, US_TREASURY_SERIES["30Y"],  hist_start),
        "us_5y_bei":  _fetch_fred_history(fred, US_BREAKEVEN_SERIES["5Y"],  hist_start),
        "us_10y_bei": _fetch_fred_history(fred, US_BREAKEVEN_SERIES["10Y"], hist_start),
    }

    return {
        "us_treasuries": us_treasuries,
        "us_breakevens": us_breakevens,
        "history":       history,
    }
