"""
config.py — Central configuration for Yield Curve Analyst.
"""

import os
from dotenv import load_dotenv

load_dotenv()

FRED_API_KEY      = os.getenv("FRED_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

US_TREASURY_SERIES = {
    "1M":  "DGS1MO",
    "3M":  "DGS3MO",
    "6M":  "DGS6MO",
    "1Y":  "DGS1",
    "2Y":  "DGS2",
    "3Y":  "DGS3",
    "5Y":  "DGS5",
    "7Y":  "DGS7",
    "10Y": "DGS10",
    "20Y": "DGS20",
    "30Y": "DGS30",
}

US_BREAKEVEN_SERIES = {
    "5Y":  "T5YIE",
    "10Y": "T10YIE",
}

HISTORY_DAYS = 30
