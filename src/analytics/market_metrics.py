"""Market valuation metric calculation utilities.

This module provides functions for calculating common market valuation
metrics such as PE ratio, PB ratio, and dividend yield.
"""

import pandas as pd


def pe_ratio(market_price, eps):
    """Calculate the price-to-earnings (PE) ratio."""
    if pd.isna(market_price) or pd.isna(eps) or market_price <= 0 or eps <= 0:
        return None

    return round(market_price / eps, 2)


def pb_ratio(market_price, book_value):
    """Calculate the price-to-book (PB) ratio."""
    if (
        pd.isna(market_price)
        or pd.isna(book_value)
        or market_price <= 0
        or book_value <= 0
    ):
        return None

    return round(market_price / book_value, 2)


def dividend_yield(dividend_per_share, market_price):
    """Calculate the dividend yield percentage."""
    if pd.isna(dividend_per_share) or pd.isna(market_price) or market_price <= 0:
        return None

    return round((dividend_per_share / market_price) * 100, 2)
