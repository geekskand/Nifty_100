"""Financial ratio calculation utilities.

This module provides functions to calculate profitability, leverage,
coverage, and efficiency ratios used by the Nifty100 Financial
Intelligence Platform.
"""

from pathlib import Path
from datetime import datetime


OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)


# Log ratio calculation issues
def log_issue(company_id, year, ratio_name, message):
    """Log ratio calculation issues to the edge-case log file."""
    
    log_file = OUTPUT_DIR / "ratio_edge_cases.log"

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(log_file, "a") as file:
        file.write(
            f"{timestamp}," f"{company_id}," f"{year}," f"{ratio_name}," f"{message}\n"
        )


# Net Profit Margin
def net_profit_margin(net_profit, sales):
    """Calculate the net profit margin percentage."""

    if sales == 0:
        return None

    return round((net_profit / sales) * 100, 2)


# Operating Profit Margin
def operating_profit_margin(operating_profit, sales):
    """Calculate the operating profit margin percentage."""

    if sales == 0:
        return None

    return round((operating_profit / sales) * 100, 2)


# OPM Cross Check
def check_opm_difference(company_id, year, operating_profit, sales, stored_opm):
    """Compare the calculated and stored operating profit margin values."""

    calculated = operating_profit_margin(operating_profit, sales)

    if calculated is None:
        return None

    if stored_opm is not None and abs(calculated - stored_opm) > 1:

        log_issue(company_id, year, "OPM", "Difference greater than 1%")

    return calculated


# Return on Equity (ROE)
def return_on_equity(net_profit, equity_capital, reserves):
    """Calculate the return on equity (ROE)."""

    equity = equity_capital + reserves

    if equity <= 0:
        return None

    return round((net_profit / equity) * 100, 2)


# Return on Capital Employed (ROCE)
# EBIT = Operating Profit + Other Income
def return_on_capital_employed(
    operating_profit, other_income, equity_capital, reserves, borrowings
):
    """Calculate the return on capital employed (ROCE)."""

    capital = equity_capital + reserves + borrowings

    if capital <= 0:
        return None

    ebit = operating_profit + other_income

    return round((ebit / capital) * 100, 2)


# Return on Assets (ROA)
def return_on_assets(net_profit, total_assets):
    """Calculate the return on assets (ROA)."""

    if total_assets == 0:
        return None

    return round((net_profit / total_assets) * 100, 2)


# Sector Check
def is_financial_company(company_id, sectors_df):
    """Determine whether a company belongs to the financial sector."""

    row = sectors_df[sectors_df["company_id"] == company_id]

    if row.empty:
        return False

    return row.iloc[0]["broad_sector"] == "Financials"


# Debt to Equity Ratio
def debt_to_equity(borrowings, equity_capital, reserves):
    """Calculate the debt-to-equity ratio."""

    if borrowings == 0:
        return 0

    equity = equity_capital + reserves

    if equity <= 0:
        return None

    return round(borrowings / equity, 2)


# High Leverage Flag
def high_leverage_flag(debt_equity, is_financial):
    """Determine whether a company has high leverage."""

    if debt_equity is None:
        return False

    return debt_equity > 5 and not is_financial


# Interest Coverage Ratio
def interest_coverage_ratio(operating_profit, other_income, interest):
    """Calculate the interest coverage ratio."""

    if interest == 0:
        return None

    ebit = operating_profit + other_income

    return round(ebit / interest, 2)


# ICR Label
def icr_label(interest):
    """Return a label based on the company's interest obligations."""

    if interest == 0:
        return "Debt Free"

    return ""


# ICR Warning
def icr_warning(icr):
    """Return a warning level based on the interest coverage ratio."""

    if icr is None:
        return False

    return icr < 1.5


# Net Debt
def net_debt(borrowings, investments):
    """Calculate the net debt."""

    return round(borrowings - investments, 2)


# Asset Turnover
def asset_turnover(sales, total_assets):
    """Calculate the asset turnover ratio."""

    if total_assets == 0:
        return None

    return round(sales / total_assets, 2)
