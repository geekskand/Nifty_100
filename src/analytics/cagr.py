"""Utility functions for calculating compound annual growth rates (CAGR).

This module provides generic CAGR calculations and specialized helper
functions for revenue, profit after tax (PAT), and earnings per share (EPS)
across different time horizons.
"""

import math

"""Calculate the compound annual growth rate (CAGR).

Returns
-------
tuple
    A tuple containing the CAGR value and an optional status flag.

Flags
-----
None
ZERO_BASE
TURNAROUND
DECLINE_TO_LOSS
BOTH_NEGATIVE
INSUFFICIENT
INVALID_PERIOD
MISSING_DATA
INVALID_INPUT
"""


def calculate_cagr(start_value, end_value, years):
    """Calculate the compound annual growth rate (CAGR).

    Returns
    -------
    tuple
        A tuple containing the CAGR value and an optional status flag.

    Flags
    -----
    None
        Valid CAGR calculation.
    ZERO_BASE
        Starting value is zero.
    TURNAROUND
        Value changed from negative to positive.
    DECLINE_TO_LOSS
        Value changed from positive to negative.
    BOTH_NEGATIVE
        Both values are negative.
    INSUFFICIENT
        Insufficient historical data.
    INVALID_PERIOD
        Invalid number of years.
    MISSING_DATA
        Missing input values.
    INVALID_INPUT
        Invalid numeric input.

    """
    if years <= 0:
        return None, "INVALID_PERIOD"

    if start_value is None or end_value is None:
        return None, "MISSING_DATA"

    if isinstance(start_value, float) and math.isnan(start_value):
        return None, "MISSING_DATA"

    if isinstance(end_value, float) and math.isnan(end_value):
        return None, "MISSING_DATA"

    if start_value == 0:
        return None, "ZERO_BASE"

    if start_value > 0 and end_value > 0:

        cagr = ((end_value / start_value) ** (1 / years) - 1) * 100

        return round(cagr, 2), None

    if start_value > 0 and end_value < 0:
        return None, "DECLINE_TO_LOSS"

    if start_value < 0 and end_value > 0:
        return None, "TURNAROUND"

    if start_value < 0 and end_value < 0:
        return None, "BOTH_NEGATIVE"

    return None, "INVALID_INPUT"


def revenue_cagr(start_sales, end_sales, years):
    """Calculate revenue CAGR."""
    return calculate_cagr(start_sales, end_sales, years)


def pat_cagr(start_pat, end_pat, years):
    """Calculate profit after tax (PAT) CAGR."""
    return calculate_cagr(start_pat, end_pat, years)


def eps_cagr(start_eps, end_eps, years):
    """Calculate earnings per share (EPS) CAGR."""
    return calculate_cagr(start_eps, end_eps, years)


def validate_years(available_years, required_years):

    if available_years is None:
        return False

    if available_years < required_years:
        return False

    return True


def revenue_cagr_3yr(start, end, available_years):
    """Calculate the 3-year revenue CAGR."""
    if not validate_years(available_years, 3):
        return None, "INSUFFICIENT"

    return revenue_cagr(start, end, 3)


def revenue_cagr_5yr(start, end, available_years):
    """Calculate the 5-year revenue CAGR."""
    if not validate_years(available_years, 5):
        return None, "INSUFFICIENT"

    return revenue_cagr(start, end, 5)


def revenue_cagr_10yr(start, end, available_years):
    """Calculate the 10-year revenue CAGR."""
    if not validate_years(available_years, 10):
        return None, "INSUFFICIENT"

    return revenue_cagr(start, end, 10)


# new Line Added
# PAT CAGR - 3 Years
def pat_cagr_3yr(start, end, available_years):
    """Calculate the 3-year PAT CAGR."""
    if not validate_years(available_years, 3):
        return None, "INSUFFICIENT"

    return pat_cagr(start, end, 3)


# PAT CAGR - 5 Years
def pat_cagr_5yr(start, end, available_years):
    """Calculate the 5-year PAT CAGR."""
    if not validate_years(available_years, 5):
        return None, "INSUFFICIENT"

    return pat_cagr(start, end, 5)


# PAT CAGR - 10 Years
def pat_cagr_10yr(start, end, available_years):
    """Calculate the 10-year PAT CAGR."""
    if not validate_years(available_years, 10):
        return None, "INSUFFICIENT"

    return pat_cagr(start, end, 10)


# EPS CAGR - 3 Years
def eps_cagr_3yr(start, end, available_years):
    """Calculate the 3-year EPS CAGR."""
    if not validate_years(available_years, 3):
        return None, "INSUFFICIENT"

    return eps_cagr(start, end, 3)


# EPS CAGR - 5 Years
def eps_cagr_5yr(start, end, available_years):
    """Calculate the 5-year EPS CAGR."""
    if not validate_years(available_years, 5):
        return None, "INSUFFICIENT"

    return eps_cagr(start, end, 5)


# EPS CAGR - 10 Years
def eps_cagr_10yr(start, end, available_years):
    """Calculate the 10-year EPS CAGR."""
    if not validate_years(available_years, 10):
        return None, "INSUFFICIENT"

    return eps_cagr(start, end, 10)


if __name__ == "__main__":

    print("Revenue CAGR")
    print(revenue_cagr(100, 200, 5))

    print("PAT CAGR")
    print(pat_cagr(50, 150, 5))

    print("EPS CAGR")
    print(eps_cagr(5, 15, 5))

    print("Turnaround")
    print(calculate_cagr(-100, 200, 5))

    print("Decline to Loss")
    print(calculate_cagr(200, -50, 5))

    print("Zero Base")
    print(calculate_cagr(0, 100, 5))

    print("Both Negative")
    print(calculate_cagr(-100, -50, 5))

    print("Insufficient")
    print(revenue_cagr_10yr(100, 200, 7))

__all__ = [
    "calculate_cagr",
    "revenue_cagr",
    "revenue_cagr_3yr",
    "revenue_cagr_5yr",
    "revenue_cagr_10yr",
    "pat_cagr",
    "pat_cagr_3yr",
    "pat_cagr_5yr",
    "pat_cagr_10yr",
    "eps_cagr",
    "eps_cagr_3yr",
    "eps_cagr_5yr",
    "eps_cagr_10yr",
]
