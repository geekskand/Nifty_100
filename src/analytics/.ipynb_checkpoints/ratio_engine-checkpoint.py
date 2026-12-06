"""Financial ratio engine.

This module computes financial ratios and key performance
indicators for all companies.
"""

import sqlite3
import pandas as pd
from pathlib import Path
import numpy as np

# -------------------------------------------------
# Ratio Functions
# -------------------------------------------------

from ratios import (
    net_profit_margin,
    operating_profit_margin,
    debt_to_equity,
    interest_coverage_ratio,
    asset_turnover,
    net_debt,
)

# -------------------------------------------------
# CAGR Functions
# -------------------------------------------------

from cagr import (
    revenue_cagr_5yr,
    pat_cagr_5yr,
    eps_cagr_5yr,
)

# -------------------------------------------------
# Cashflow KPIs
# -------------------------------------------------

from cashflow_kpis import (
    free_cash_flow,
    capex_intensity,
)

# -------------------------------------------------
# Valuation Functions
# -------------------------------------------------

from valuation import (
    earnings_per_share,
    dividend_payout_ratio,
    cash_from_operations,
)

# -------------------------------------------------
# Market Metrics
# -------------------------------------------------

from market_metrics import (
    pe_ratio,
    pb_ratio,
    dividend_yield,
)

# -------------------------------------------------
# Quality Score
# -------------------------------------------------

from quality import composite_quality_score

# -------------------------------------------------
# Project Paths
# -------------------------------------------------

BASE_DIR = Path("/Users/chitranjansahu/nifty100_project/data/processed")

DB_PATH = "/Users/chitranjansahu/nifty100_project/Database/nifty100.db"

# -------------------------------------------------
# Load Datasets
# -------------------------------------------------

print("=" * 60)
print("Loading datasets...")
print("=" * 60)

profit = pd.read_csv(BASE_DIR / "profitandloss.csv")
balance = pd.read_csv(BASE_DIR / "balancesheet.csv")
cashflow = pd.read_csv(BASE_DIR / "cashflow.csv")
companies = pd.read_csv(BASE_DIR / "companies.csv")
companies = companies.rename(columns={"id": "company_id"})
companies = companies.drop_duplicates(subset=["company_id"], keep="last")
stock_price = pd.read_csv(BASE_DIR / "stock_price.csv")


print("Datasets loaded successfully.\n")

# -------------------------------------------------
# Prepare Stock Price
# -------------------------------------------------

stock_price["date"] = pd.to_datetime(stock_price["date"])

stock_price["year"] = stock_price["date"].dt.year.astype(str) + "-03"

stock_price = (
    stock_price.sort_values("date")
    .groupby(["company_id", "year"], as_index=False)
    .last()
)


# -------------------------------------------------
# Merge All Tables
# -------------------------------------------------

print("=" * 60)
print("Merging datasets...")
print("=" * 60)


for df_temp in [profit, balance, cashflow]:
    df_temp["year"] = df_temp["year"].astype(str)
# -------------------------------------------------
# Merge All Tables
# -------------------------------------------------


df = (
    profit.merge(
        balance, on=["company_id", "year"], how="left", suffixes=("_pl", "_bs")
    )
    .merge(cashflow, on=["company_id", "year"], how="inner")
    .merge(
        companies[["company_id", "book_value", "roe_percentage", "roce_percentage"]],
        on="company_id",
        how="left",
    )
    .merge(
        stock_price[["company_id", "year", "close_price"]],
        on=["company_id", "year"],
        how="left",
    )
)

print(f"Merged Records : {len(df)}")
print(f"Companies      : {df['company_id'].nunique()}")

assert len(df) > 0, "Merge failed!"


# -------------------------------------------------
# Calculate 5-Year CAGR
# -------------------------------------------------

print("=" * 60)
print("Calculating CAGR Metrics...")
print("=" * 60)

df["revenue_cagr_5yr"] = np.nan
df["pat_cagr_5yr"] = np.nan
df["eps_cagr_5yr"] = np.nan

for company in df["company_id"].unique():

    company_df = (
        df[df["company_id"] == company].sort_values("year").reset_index(drop=False)
    )

    # Need at least 6 years of data
    if len(company_df) < 6:
        continue

    latest = company_df.iloc[-1]
    five_year_back = company_df.iloc[-6]

    revenue, _ = revenue_cagr_5yr(five_year_back["sales"], latest["sales"], 5)

    pat, _ = pat_cagr_5yr(five_year_back["net_profit"], latest["net_profit"], 5)

    eps, _ = eps_cagr_5yr(five_year_back["eps"], latest["eps"], 5)

    company_idx = latest["index"]

    df.loc[company_idx, "revenue_cagr_5yr"] = revenue
    df.loc[company_idx, "pat_cagr_5yr"] = pat
    df.loc[company_idx, "eps_cagr_5yr"] = eps

print("✓ CAGR Metrics Completed.\n")


# -------------------------------------------------
# Financial Ratios
# -------------------------------------------------

print("=" * 60)
print("Calculating Financial Ratios...")
print("=" * 60)

# -------------------------------------------------
# Net Profit Margin
# -------------------------------------------------

df["net_profit_margin_pct"] = df.apply(
    lambda x: net_profit_margin(x["net_profit"], x["sales"]), axis=1
)

# -------------------------------------------------
# Operating Profit Margin
# -------------------------------------------------

df["operating_profit_margin_pct"] = df.apply(
    lambda x: operating_profit_margin(x["operating_profit"], x["sales"]), axis=1
)


# -------------------------------------------------
# Return on Equity / ROCE (Provider Values)
# -------------------------------------------------

# NOTE:
# ROE and ROCE are taken from the Provider dataset.
# The supplied balance-sheet values are not in compatible
# units with the Profit & Loss dataset, which produces
# unrealistic calculated ROE/ROCE values.
# Therefore, Provider values are used for reporting.

df["return_on_equity_pct"] = pd.to_numeric(df["roe_percentage"], errors="coerce")

df["return_on_capital_employed_pct"] = pd.to_numeric(
    df["roce_percentage"], errors="coerce"
)

# Clean invalid values
df["return_on_equity_pct"] = (
    df["return_on_equity_pct"].replace([float("inf"), float("-inf")], pd.NA).round(2)
)

df["return_on_capital_employed_pct"] = (
    df["return_on_capital_employed_pct"]
    .replace([float("inf"), float("-inf")], pd.NA)
    .round(2)
)

# Source Information
df["roe_source"] = "Provider"
df["roce_source"] = "Provider"
# -------------------------------------------------
# Debt to Equity
# -------------------------------------------------

df["debt_to_equity"] = df.apply(
    lambda x: debt_to_equity(x["borrowings"], x["equity_capital"], x["reserves"]),
    axis=1,
)

# -------------------------------------------------
# Interest Coverage Ratio
# -------------------------------------------------

df["interest_coverage"] = df.apply(
    lambda x: interest_coverage_ratio(
        x["operating_profit"], x["other_income"], x["interest"]
    ),
    axis=1,
)

# -------------------------------------------------
# Asset Turnover Ratio
# -------------------------------------------------

df["asset_turnover"] = df.apply(
    lambda x: asset_turnover(x["sales"], x["total_assets"]), axis=1
)

print("✓ Financial Ratios Completed.\n")
# -------------------------------------------------
# Cashflow KPI Calculations
# -------------------------------------------------

print("=" * 60)
print("Calculating Cashflow KPIs...")
print("=" * 60)

# -------------------------------------------------
# Free Cash Flow
# -------------------------------------------------

df["free_cash_flow_cr"] = df.apply(
    lambda x: free_cash_flow(x["operating_activity"], x["investing_activity"]), axis=1
)

# -------------------------------------------------
# Total Debt
# -------------------------------------------------

df["total_debt_cr"] = df.apply(
    lambda x: net_debt(x["borrowings"], x["investments"]), axis=1
)

# -------------------------------------------------
# CapEx
# -------------------------------------------------

df["capex_cr"] = df.apply(
    lambda x: capex_intensity(x["investing_activity"], x["sales"])[0], axis=1
)

print("✓ Cashflow KPIs Completed.\n")

# -------------------------------------------------
# Valuation Metrics
# -------------------------------------------------

print("=" * 60)
print("Calculating Valuation Metrics...")
print("=" * 60)

# -------------------------------------------------
# Earnings Per Share
# -------------------------------------------------

df["earnings_per_share"] = df.apply(lambda x: earnings_per_share(x["eps"]), axis=1)
# -------------------------------------------------
# Book Value Per Share
# -------------------------------------------------

# Using Provider's Book Value from companies.csv
df["book_value_per_share"] = df["book_value"]

# -------------------------------------------------
# Price to Earnings Ratio
# -------------------------------------------------

df["pe_ratio"] = df.apply(
    lambda x: pe_ratio(x["close_price"], x["earnings_per_share"]), axis=1
)

# -------------------------------------------------
# Price to Book Ratio
# -------------------------------------------------

df["pb_ratio"] = df.apply(
    lambda x: pb_ratio(x["close_price"], x["book_value_per_share"]), axis=1
)

# -------------------------------------------------
# dividend Yield
# -------------------------------------------------

# Replace 10 with actual dividend amount if available.

df["dividend_yield"] = df.apply(
    lambda x: dividend_yield(x["dividend_payout"], x["close_price"]), axis=1
)

# -------------------------------------------------
# dividend Payout Ratio
# -------------------------------------------------

df["dividend_payout_ratio_pct"] = df.apply(
    lambda x: dividend_payout_ratio(x["dividend_payout"]), axis=1
)

# -------------------------------------------------
# Cash From Operations
# -------------------------------------------------

df["cash_from_operations_cr"] = df.apply(
    lambda x: cash_from_operations(x["operating_activity"]), axis=1
)

print("✓ Valuation Metrics Completed.\n")

# -------------------------------------------------
# Composite Quality Score
# -------------------------------------------------

print("=" * 60)
print("Calculating Composite Quality Score...")
print("=" * 60)

df["composite_quality_score"] = df.apply(
    lambda x: composite_quality_score(
        x["return_on_equity_pct"], x["debt_to_equity"], x["interest_coverage"]
    ),
    axis=1,
)

print("✓ Quality Score Completed.\n")

# -------------------------------------------------
# Preview Financial Metrics
# -------------------------------------------------

print("=" * 60)
print("Financial Ratio Preview")
print("=" * 60)

print(
    df[
        [
            "company_id",
            "year",
            "net_profit_margin_pct",
            "operating_profit_margin_pct",
            "return_on_equity_pct",
            "return_on_capital_employed_pct",
            "debt_to_equity",
            "interest_coverage",
            "asset_turnover",
        ]
    ].head()
)

print("\nCashflow KPI Preview")

print(
    df[
        [
            "company_id",
            "year",
            "free_cash_flow_cr",
            "total_debt_cr",
            "capex_cr",
        ]
    ].head()
)

print("\nValuation Metric Preview")

latest_preview = (
    df.sort_values(["company_id", "year"])
    .groupby("company_id", as_index=False)
    .tail(1)
    .head(10)
)

print(
    latest_preview[
        [
            "company_id",
            "year",
            "close_price",
            "earnings_per_share",
            "book_value_per_share",
            "pe_ratio",
            "pb_ratio",
            "dividend_yield",
        ]
    ]
)

# -------------------------------------------------
# Save Financial Ratios to SQLite
# -------------------------------------------------

print("=" * 60)
print("Saving Financial Ratios to SQLite...")
print("=" * 60)

with sqlite3.connect(DB_PATH) as conn:

    df.to_sql("financial_ratios", conn, if_exists="replace", index=False)

    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_company_year
        ON financial_ratios(company_id, year)
    """
    )

    conn.commit()

print("✓ Financial ratios saved successfully.\n")
# -------------------------------------------------
# CAGR Preview
# -------------------------------------------------

print("=" * 60)
print("CAGR Preview")
print("=" * 60)

print(
    df[
        [
            "company_id",
            "year",
            "revenue_cagr_5yr",
            "pat_cagr_5yr",
            "eps_cagr_5yr",
        ]
    ]
    .dropna()
    .sort_values(["company_id", "year"])
    .head(10)
)

# -------------------------------------------------
# Database Summary
# -------------------------------------------------

rows = pd.read_sql("SELECT COUNT(*) AS total_rows FROM financial_ratios", conn)

print("\n" + "=" * 60)
print("Financial Ratios Table")
print("=" * 60)

print(rows)
# -------------------------------------------------
# Top ROE Companies (Latest Year Only)
# -------------------------------------------------

print("\n" + "=" * 60)
print("Top 10 Companies by ROE")
print("=" * 60)

top_roe = (
    df.sort_values("year")
    .groupby("company_id", as_index=False)
    .tail(1)  # Keep only the latest record
    .dropna(subset=["return_on_equity_pct"])  # Remove missing ROE
    .sort_values("return_on_equity_pct", ascending=False)
    .head(10)
)

print(
    top_roe[
        [
            "company_id",
            "year",
            "return_on_equity_pct",
            "roe_source",
        ]
    ].to_string(index=False)
)

# -------------------------------------------------
# Top ROCE Companies
# -------------------------------------------------

print("\n" + "=" * 60)
print("Top 10 Companies by ROCE")
print("=" * 60)

top_roce = (
    df.sort_values("year")
    .groupby("company_id", as_index=False)
    .tail(1)  # Keep only the latest record
    .dropna(subset=["return_on_capital_employed_pct"])  # Remove missing ROCE
    .sort_values("return_on_capital_employed_pct", ascending=False)
    .head(10)
)

print(
    top_roce[
        [
            "company_id",
            "year",
            "return_on_capital_employed_pct",
            "roce_source",
        ]
    ].to_string(index=False)
)

# -------------------------------------------------
# Missing ROE / ROCE Summary
# -------------------------------------------------

print("\n" + "=" * 60)
print("Missing Financial Metrics")
print("=" * 60)

print(f"Missing ROE  : {df['return_on_equity_pct'].isna().sum()}")
print(f"Missing ROCE : {df['return_on_capital_employed_pct'].isna().sum()}")

# -------------------------------------------------
# Close Database
# -------------------------------------------------

conn.close()

print("\nDatabase connection closed.")

# -------------------------------------------------
# Final Status
# -------------------------------------------------

print("\n" + "=" * 60)
print("Ratio Engine Completed Successfully")
print("=" * 60)

print(f"Total Companies : {df['company_id'].nunique()}")
print(f"Total Records   : {len(df)}")
print(f"Database        : {DB_PATH}")

print("\nAll KPI calculations completed successfully.")
