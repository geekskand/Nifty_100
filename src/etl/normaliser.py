"""Data normalization utilities.

This module provides helper functions for normalizing financial data,
years, and related fields.
"""

import re
from datetime import datetime

import pandas as pd

# ---------------------------------------------------
# Company ticker mapping
# ---------------------------------------------------

TICKER_MAPPING = {
    "ADANIENSOL": "ATGL",
}


def normalize_ticker(ticker):
    """Normalize company ticker symbols across all datasets."""
    if pd.isna(ticker):
        return ticker

    ticker = str(ticker).strip().upper()

    return TICKER_MAPPING.get(ticker, ticker)


def normalize_year(year):
    """Normalize a financial year value to the standard format."""
    if year is None:
        return "PARSE_ERROR"

    year = str(year).strip()

    # Skip TTM
    if year.upper() == "TTM":
        return "TTM"

    # Already YYYY-MM
    if re.match(r"^\d{4}-\d{2}$", year):
        return year

    # Only Year
    if re.match(r"^\d{4}$", year):
        return f"{year}-03"

    # FY24
    if re.match(r"^FY\d{2}$", year):
        y = 2000 + int(year[-2:])
        return f"{y}-03"

    formats = [
        "%b %Y",  # Mar 2014  ✅
        "%b %y",  # Mar 14
        "%b-%y",  # Mar-14
        "%B %Y",  # March 2014
        "%B-%Y",  # March-2014
    ]

    for fmt in formats:
        try:
            dt = datetime.strptime(year, fmt)
            return dt.strftime("%Y-%m")
        except ValueError:
            pass

    return "PARSE_ERROR"
