"""Performance tests for the dashboard company profile page."""

import time

from src.dashboard.utils.db import (
    get_company_details,
    get_ratios,
)

tickers = [
    "TCS",
    "INFY",
    "RELIANCE",
    "HDFCBANK",
    "ITC",
]


def test_company_profile_speed():
    """Test the response time of the company profile page."""

    for ticker in tickers:

        start = time.perf_counter()

        get_company_details(ticker)

        get_ratios(ticker)

        elapsed = time.perf_counter() - start

        print(f"{ticker}: {elapsed:.2f}s")

        assert elapsed < 3
