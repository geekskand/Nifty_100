"""Stock screener engine.

This module loads financial ratios, applies screening rules,
and returns companies that satisfy the selected criteria.
"""

import sqlite3
from pathlib import Path

import pandas as pd
import yaml

# ======================================================
# Paths
# ======================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "Database" / "nifty100.db"
CONFIG_PATH = PROJECT_ROOT / "config" / "screener_config.yaml"


# ======================================================
# Load Financial Ratios
# ======================================================


def load_financial_ratios():
    """Load financial ratios from the database."""

    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql("SELECT * FROM financial_ratios", conn)

    conn.close()

    print(f"\nLoaded {len(df)} rows")

    # Keep latest year for each company
    df = df.sort_values("year").groupby("company_id").tail(1).reset_index(drop=True)

    # Convert numeric columns
    numeric_columns = [
        "sales",
        "revenue_cagr_5yr",
        "pat_cagr_5yr",
        "eps_cagr_5yr",
        "return_on_equity_pct",
        "operating_profit_margin_pct",
        "debt_to_equity",
        "interest_coverage",
        "asset_turnover",
        "free_cash_flow_cr",
        "pe_ratio",
        "pb_ratio",
        "dividend_yield",
        "dividend_payout_ratio_pct",
        "composite_quality_score",
    ]

    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    print(f"Latest Companies : {len(df)}")
    return df


# ======================================================
# Load YAML Configuration
# ======================================================


def load_config():
    """Load the screener configuration."""

    with open(CONFIG_PATH, "r") as file:
        config = yaml.safe_load(file)

    return config


# ======================================================
# Screener Engine
# ======================================================


def apply_filters(df, rules):
    """Apply screening rules to the financial dataset."""

    print("\nApplying Filters...\n")

    # ROE
    if "roe_min" in rules:
        before = len(df)
        df = df[df["return_on_equity_pct"] >= rules["roe_min"]]
        print(f"ROE Filter: {before} -> {len(df)}")

    # Debt to Equity
    if "debt_to_equity_max" in rules:
        before = len(df)
        df = df[df["debt_to_equity"] <= rules["debt_to_equity_max"]]
        print(f"Debt/Equity Filter: {before} -> {len(df)}")

    # Free Cash Flow
    if "free_cash_flow_min" in rules:
        before = len(df)
        df = df[df["free_cash_flow_cr"] >= rules["free_cash_flow_min"]]
        print(f"Free Cash Flow Filter: {before} -> {len(df)}")

    # Revenue CAGR (5Y)
    if "revenue_cagr_5yr_min" in rules:
        before = len(df)
        df = df[df["revenue_cagr_5yr"] >= rules["revenue_cagr_5yr_min"]]
        print(f"Revenue CAGR (5Y): {before} -> {len(df)}")

    # Revenue CAGR (3Y)
    if "revenue_cagr_3yr_min" in rules and "revenue_cagr_3yr" in df.columns:
        before = len(df)
        df = df[df["revenue_cagr_3yr"] >= rules["revenue_cagr_3yr_min"]]
        print(f"Revenue CAGR (3Y): {before} -> {len(df)}")

    # PAT CAGR (5Y)
    if "pat_cagr_5yr_min" in rules:
        before = len(df)
        df = df[df["pat_cagr_5yr"] >= rules["pat_cagr_5yr_min"]]
        print(f"PAT CAGR (5Y): {before} -> {len(df)}")

    # Operating Profit Margin
    if "opm_min" in rules:
        before = len(df)
        df = df[df["operating_profit_margin_pct"] >= rules["opm_min"]]
        print(f"OPM Filter: {before} -> {len(df)}")

    # PE Ratio
    if "pe_max" in rules:
        before = len(df)
        df = df[df["pe_ratio"] <= rules["pe_max"]]
        print(f"PE Filter: {before} -> {len(df)}")

    # PB Ratio
    if "pb_max" in rules:
        before = len(df)
        df = df[df["pb_ratio"] <= rules["pb_max"]]
        print(f"PB Filter: {before} -> {len(df)}")

    # Dividend Yield
    if "dividend_yield_min" in rules:
        before = len(df)
        df = df[df["dividend_yield"] >= rules["dividend_yield_min"]]
        print(f"Dividend Yield Filter: {before} -> {len(df)}")

    # Dividend Payout Ratio
    if "dividend_payout_ratio_max" in rules:
        before = len(df)
        df = df[df["dividend_payout_ratio_pct"] <= rules["dividend_payout_ratio_max"]]
        print(f"Dividend Payout Filter: {before} -> {len(df)}")

    # Interest Coverage
    if "interest_coverage_min" in rules:
        before = len(df)
        df = df[df["interest_coverage"] >= rules["interest_coverage_min"]]
        print(f"Interest Coverage Filter: {before} -> {len(df)}")

    # Sales
    if "sales_min" in rules:
        before = len(df)
        df = df[df["sales"] >= rules["sales_min"]]
        print(f"Sales Filter: {before} -> {len(df)}")

    # Asset Turnover
    if "asset_turnover_min" in rules:
        before = len(df)
        df = df[df["asset_turnover"] >= rules["asset_turnover_min"]]
        print(f"Asset Turnover Filter: {before} -> {len(df)}")

    # Composite Quality Score
    if "composite_quality_score_min" in rules:
        before = len(df)
        df = df[df["composite_quality_score"] >= rules["composite_quality_score_min"]]
        print(f"Composite Score Filter: {before} -> {len(df)}")

    # Sort by quality score
    df = df.sort_values(by="composite_quality_score", ascending=False).reset_index(
        drop=True
    )

    return df


# ======================================================
# Display Result
# ======================================================


def display_result(df):
    """Display the filtered screening results."""

    if df.empty:
        print("\nNo companies matched the screener.")
        return

    columns = [
        "company_id",
        "return_on_equity_pct",
        "debt_to_equity",
        "free_cash_flow_cr",
        "revenue_cagr_5yr",
        "pat_cagr_5yr",
        "pe_ratio",
        "pb_ratio",
        "dividend_yield",
        "composite_quality_score",
    ]

    available_columns = [col for col in columns if col in df.columns]

    print("\nScreening Result\n")

    print(df[available_columns].to_string(index=False))


# ======================================================
# Main
# ======================================================

if __name__ == "__main__":

    df = load_financial_ratios()

    config = load_config()

    # Change this preset whenever required
    preset = "quality_compounder"

    print(f"\nUsing Preset : {preset}")

    rules = config[preset]

    result = apply_filters(df, rules)

    print(f"\nCompanies Found : {len(result)}")

    display_result(result)
