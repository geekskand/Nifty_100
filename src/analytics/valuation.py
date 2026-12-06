"""Valuation metric calculation utilities.

This module provides functions for calculating valuation metrics,
sector comparisons, and valuation indicators for Nifty100 companies.
"""

import os
import sqlite3

import pandas as pd

# ============================================================
# PATHS
# ============================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

DB_PATH = os.path.join(BASE_DIR, "Database", "nifty100.db")

OUTPUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ============================================================
# DATABASE CONNECTION
# ============================================================

conn = sqlite3.connect(DB_PATH)


# ============================================================
# LOAD TABLES
# ============================================================

market = pd.read_sql(
    """
SELECT
company_id,
year,
market_cap_crore,
pe_ratio,
pb_ratio,
ev_ebitda
FROM market_cap
""",
    conn,
)


companies = pd.read_sql(
    """
SELECT
id,
company_name
FROM companies
""",
    conn,
)


sectors = pd.read_sql(
    """
SELECT
company_id,
broad_sector
FROM sectors
""",
    conn,
)


ratios = pd.read_sql(
    """
SELECT
company_id,
year,
free_cash_flow_cr
FROM financial_ratios
""",
    conn,
)


# ============================================================
# Standardize Year Format
# ============================================================

market["year"] = market["year"].astype(str)

ratios["year"] = ratios["year"].astype(str).str[:4]

# ============================================================
# MERGE TABLES
# ============================================================

df = (
    market.merge(companies, left_on="company_id", right_on="id", how="left")
    .merge(sectors, on="company_id", how="left")
    .merge(ratios, on=["company_id", "year"], how="left")
)

# ============================================================
# Earnings Per Share
# ============================================================


def earnings_per_share(eps):
    """Return the earnings per share (EPS)."""
    return eps


# ============================================================
# Book Value Per Share
# ============================================================


def book_value_per_share(equity_capital, reserves):
    """Calculate the book value per share."""
    if equity_capital is None or equity_capital == 0:
        return None

    return round((equity_capital + reserves) / equity_capital, 2)


# ============================================================
# Dividend Payout Ratio
# ============================================================


def dividend_payout_ratio(dividend_payout):
    """Return the dividend payout ratio."""
    return dividend_payout


# ============================================================
# Cash From Operations
# ============================================================


def cash_from_operations(operating_activity):
    """Return the cash generated from operating activities."""
    return operating_activity


# ============================================================
# Free Cash Flow Yield
# ============================================================


def fcf_yield(free_cash_flow_cr, market_cap_crore):
    """Calculate the free cash flow yield."""
    if pd.isna(free_cash_flow_cr) or pd.isna(market_cap_crore) or market_cap_crore == 0:
        return None

    return round((free_cash_flow_cr / market_cap_crore) * 100, 2)


# ============================================================
# Sector Median PE
# ============================================================


def sector_median_pe(df):
    """Calculate the median price-to-earnings ratio for each sector."""
    median = df.groupby("broad_sector")["pe_ratio"].median().reset_index()

    median.rename(columns={"pe_ratio": "sector_median_pe"}, inplace=True)

    return median


# ============================================================
# PE vs Sector Median
# ============================================================


def pe_vs_sector(pe, sector_pe):
    """Compare a company's PE ratio with its sector median."""
    if pd.isna(pe) or pd.isna(sector_pe) or sector_pe == 0:
        return None

    return round(((pe - sector_pe) / sector_pe) * 100, 2)


# ============================================================
# Valuation Flag
# ============================================================


def valuation_flag(pe, sector_median):
    """Classify the company's valuation based on the sector median PE."""
    if pd.isna(pe) or pd.isna(sector_median):
        return "Unknown"

    if pe > sector_median * 1.5:
        return "Caution"

    elif pe < sector_median * 0.7:
        return "Discount"

    else:
        return "Fair"


# ============================================================
# Calculate FCF Yield
# ============================================================

df["FCF_yield_pct"] = df.apply(
    lambda row: fcf_yield(row["free_cash_flow_cr"], row["market_cap_crore"]), axis=1
)


# ============================================================
# Filter Latest Financial Year
# ============================================================

latest_year = df["year"].max()

latest_df = df[df["year"] == latest_year].copy()


# ============================================================
# Calculate Sector Median P/E
# ============================================================

median_df = sector_median_pe(latest_df)

latest_df = latest_df.merge(median_df, on="broad_sector", how="left")


# ============================================================
# Calculate PE vs Sector Median
# ============================================================

latest_df["PE_vs_sector_median_pct"] = latest_df.apply(
    lambda row: pe_vs_sector(row["pe_ratio"], row["sector_median_pe"]), axis=1
)


# ============================================================
# Apply Valuation Flag
# ============================================================

latest_df["flag"] = latest_df.apply(
    lambda row: valuation_flag(row["pe_ratio"], row["sector_median_pe"]), axis=1
)

# ============================================================
# Prepare Valuation Summary
# ============================================================

summary = latest_df[
    [
        "company_id",
        "company_name",
        "broad_sector",
        "pe_ratio",
        "pb_ratio",
        "ev_ebitda",
        "FCF_yield_pct",
        "sector_median_pe",
        "PE_vs_sector_median_pct",
        "flag",
    ]
].copy()

summary.rename(
    columns={
        "broad_sector": "sector",
        "pe_ratio": "P/E",
        "pb_ratio": "P/B",
        "ev_ebitda": "EV/EBITDA",
        "sector_median_pe": "5yr_median_PE",
    },
    inplace=True,
)

# ============================================================
# Save Valuation Summary
# ============================================================

summary_path = os.path.join(OUTPUT_DIR, "valuation_summary.xlsx")

summary.to_excel(summary_path, index=False)

# ============================================================
# Create Flagged Companies Report
# ============================================================

flags = summary[summary["flag"].isin(["Caution", "Discount"])].copy()

# ============================================================
# Save Flagged Companies
# ============================================================

flags_path = os.path.join(OUTPUT_DIR, "valuation_flags.csv")

flags.to_csv(flags_path, index=False)

# ============================================================
# Close Database
# ============================================================

conn.close()

# ============================================================
# Execution Summary
# ============================================================

print("=" * 60)
print("        VALUATION MODULE COMPLETED")
print("=" * 60)

print(f"Latest Year            : {latest_year}")
print(f"Companies Processed    : {len(summary)}")
print(f"Flagged Companies      : {len(flags)}")

print()
print("Output Files Generated")

print(f"✓ {summary_path}")
print(f"✓ {flags_path}")

print("=" * 60)
