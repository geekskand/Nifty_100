"""Sector-specific financial rule utilities.

This module provides helper functions for applying sector-specific
financial rules and warning indicators.
"""

def is_financial_company(company_id, sectors_df):
    """Determine whether the company belongs to the financial sector."""

    row = sectors_df[sectors_df["company_id"] == company_id]

    if row.empty:
        return False

    return row.iloc[0]["broad_sector"] == "Financials"


def debt_warning(debt_to_equity, company_id, sectors_df):
    """Return the debt warning level for a company."""

    if is_financial_company(company_id, sectors_df):
        return False

    if debt_to_equity > 5:
        return True

    return False
