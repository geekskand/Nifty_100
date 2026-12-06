"""Cash flow KPI calculation utilities.

This module calculates cash flow–based key performance indicators (KPIs),
including free cash flow, cash flow quality, capital allocation patterns,
and related financial metrics for Nifty100 companies.
"""

from pathlib import Path
import sqlite3
from datetime import datetime

import numpy as np
import pandas as pd


# ==========================================================
# PROJECT PATHS
# ==========================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "Database" / "nifty100.db"

OUTPUT_DIR = PROJECT_ROOT / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

EXCEL_FILE = OUTPUT_DIR / "cashflow_intelligence.xlsx"
DISTRESS_FILE = OUTPUT_DIR / "distress_alerts.csv"


# ==========================================================
# LOGGER
# ==========================================================


def log(message):
    """Log a timestamped message to the console."""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")


# ==========================================================
# HELPER FUNCTIONS
# ==========================================================


def free_cash_flow(operating_activity, investing_activity):
    """Calculate the free cash flow."""
    return operating_activity + investing_activity


def cfo_quality_score(cfo_pat_ratio):
    """Assign a quality score based on the CFO-to-PAT ratio."""

    if pd.isna(cfo_pat_ratio):
        return None

    if cfo_pat_ratio > 1:
        return "High Quality"

    elif cfo_pat_ratio >= 0.5:
        return "Moderate"

    return "Accrual Risk"


def capex_intensity(investing_activity, sales):
    """Calculate the capital expenditure intensity."""

    if pd.isna(sales) or sales == 0:
        return None, None

    value = abs(investing_activity) / sales * 100

    value = round(value, 2)

    if value < 3:
        label = "Asset Light"

    elif value <= 8:
        label = "Moderate"

    else:
        label = "Capital Intensive"

    return value, label


def fcf_conversion_rate(free_cashflow, net_profit):
    """Calculate the free cash flow conversion rate."""

    if pd.isna(net_profit) or net_profit == 0:
        return None

    return round((free_cashflow / net_profit) * 100, 2)


def calculate_cagr(start, end, years):
    """Calculate the compound annual growth rate (CAGR)."""

    if start is None or end is None or start <= 0 or end <= 0 or years <= 0:
        return None

    return round((((end / start) ** (1 / years)) - 1) * 100, 2)


def capital_allocation_pattern(cfo, cfi, cff, cfo_pat_ratio):
    """Classify the company's capital allocation pattern."""

    sign = (
        "+" if cfo >= 0 else "-",
        "+" if cfi >= 0 else "-",
        "+" if cff >= 0 else "-",
    )

    if sign == ("+", "-", "-"):

        if cfo_pat_ratio is not None and cfo_pat_ratio > 1:
            return "Shareholder Returns"

        return "Reinvestor"

    elif sign == ("+", "+", "-"):
        return "Liquidating Assets"

    elif sign == ("-", "+", "+"):
        return "Distress Signal"

    elif sign == ("-", "-", "+"):
        return "Growth Funded by Debt"

    elif sign == ("+", "+", "+"):
        return "Cash Accumulator"

    elif sign == ("-", "-", "-"):
        return "Pre-Revenue"

    elif sign == ("+", "-", "+"):
        return "Mixed"

    return "Other"


# ==========================================================
# LOAD DATABASE
# ==========================================================


def load_data():
    """Load data from the SQLite database."""

    log("Connecting SQLite Database...")

    conn = sqlite3.connect(DB_PATH)

    companies = pd.read_sql("SELECT * FROM companies", conn)

    profit = pd.read_sql("SELECT * FROM profitandloss", conn)

    balance = pd.read_sql("SELECT * FROM balancesheet", conn)

    cashflow = pd.read_sql("SELECT * FROM cashflow", conn)

    sectors = pd.read_sql("SELECT * FROM sectors", conn)

    log("Tables Loaded Successfully")

    return (conn, companies, profit, balance, cashflow, sectors)


# ==========================================================
# CONVERT NUMERIC COLUMNS
# ==========================================================


def convert_numeric(df, columns):
    """Convert the specified DataFrame columns to numeric values."""

    for col in columns:

        if col in df.columns:

            df[col] = (
                df[col]
                .astype(str)
                .str.replace(",", "", regex=False)
                .str.replace("%", "", regex=False)
                .str.strip()
            )

            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


# ==========================================================
# FILTER COMPANY DATA
# ==========================================================


def company_profit(df, company_id):
    """Return the profit records for a company."""

    return df[df["company_id"] == company_id].copy()


def company_cash(df, company_id):
    """Return the cash flow records for a company."""
    return df[df["company_id"] == company_id].copy()


def company_balance(df, company_id):
    """Return the balance sheet records for a company."""
    return df[df["company_id"] == company_id].copy()


def company_sector(df, company_id):
    """Return the sector information for a company."""

    row = df[df["company_id"] == company_id]

    if row.empty:
        return "Unknown"

    return row.iloc[0]["broad_sector"]


# ==========================================================
# PREPARE DATA
# ==========================================================


def prepare_data():
    """Load and preprocess the datasets required for cash flow analysis."""

    (conn, companies, profit, balance, cashflow, sectors) = load_data()

    profit = convert_numeric(profit, ["sales", "operating_profit", "net_profit"])

    balance = convert_numeric(balance, ["borrowings", "total_assets"])

    cashflow = convert_numeric(
        cashflow,
        [
            "operating_activity",
            "investing_activity",
            "financing_activity",
            "net_cash_flow",
        ],
    )

    return (conn, companies, profit, balance, cashflow, sectors)


# ==========================================================
# CASH FLOW INTELLIGENCE ENGINE
# ==========================================================


def run_cashflow_intelligence():
    """Run the complete cash flow intelligence pipeline."""
    (conn, companies, profit, balance, cashflow, sectors) = prepare_data()

    log("Starting Cash Flow Intelligence...")

    results = []
    distress_alerts = []
    company_ids = sorted(companies["id"].unique())
    # ==========================================================
    # PROCESS EACH COMPANY
    # ==========================================================

    for company_id in company_ids:
        profit_df = company_profit(profit, company_id)

        cash_df = company_cash(cashflow, company_id)

        balance_df = company_balance(balance, company_id)

        sector = company_sector(sectors, company_id)

        # Skip if data missing
        if profit_df.empty or cash_df.empty:
            print(
                f"Skipped {company_id}: "
                f"Profit={len(profit_df)}, "
                f"Cash={len(cash_df)}"
            )
            continue

        # Merge Profit & Cashflow
        merged = pd.merge(profit_df, cash_df, on=["company_id", "year"], how="inner")

        if merged.empty:
            print(f"Skipped {company_id}: Merge returned 0 rows")

            print("Profit years:")
            print(profit_df["year"].tolist())

            print("Cashflow years:")
            print(cash_df["year"].tolist())

            continue

        merged = merged.sort_values("year").reset_index(drop=True)
        balance_df = balance_df.sort_values("year").reset_index(drop=True)
        # Latest Year
        latest = merged.iloc[-1]

        # ======================================================
        # CFO QUALITY SCORE
        # ======================================================

        ratios = []

        for _, row in merged.iterrows():

            if pd.notna(row["net_profit"]) and row["net_profit"] != 0:

                ratios.append(row["operating_activity"] / row["net_profit"])

        if len(ratios) >= 5:
            ratios = ratios[-5:]

        if len(ratios) > 0:
            avg_ratio = round(np.mean(ratios), 2)
            cfo_label = cfo_quality_score(avg_ratio)

        else:

            avg_ratio = None
            cfo_label = None

        # ======================================================
        # CAPEX INTENSITY
        # ======================================================

        capex_pct, capex_label = capex_intensity(
            latest["investing_activity"], latest["sales"]
        )

        # ======================================================
        # FREE CASH FLOW
        # ======================================================

        latest_fcf = free_cash_flow(
            latest["operating_activity"], latest["investing_activity"]
        )

        # ======================================================
        # FCF CONVERSION
        # ======================================================

        fcf_conversion = fcf_conversion_rate(latest_fcf, latest["net_profit"])

        # ======================================================
        # FCF CAGR (5 YEARS)
        # ======================================================

        fcf_history = []

        for _, row in merged.iterrows():

            fcf = free_cash_flow(row["operating_activity"], row["investing_activity"])

            fcf_history.append(fcf)

        fcf_cagr = None

        if len(fcf_history) >= 2:
            fcf_cagr = None

            if len(fcf_history) >= 6:
                start = fcf_history[-6]
                end = fcf_history[-1]

                fcf_cagr = calculate_cagr(start, end, 5)

        # ======================================================
        # DISTRESS DETECTION
        # ======================================================

        distress_flag = "NO"

        if latest["operating_activity"] < 0 and latest["financing_activity"] > 0:

            distress_flag = "YES"

            distress_alerts.append(
                {
                    "company_id": latest["company_id"],
                    "sector": sector,
                    "operating_activity": latest["operating_activity"],
                    "financing_activity": latest["financing_activity"],
                    "net_profit": latest["net_profit"],
                    "reason": "Negative operating cash flow while raising funds through financing.",
                }
            )

        # ======================================================
        # DELEVERAGING FLAG
        # ======================================================

        deleveraging_flag = "NO"

        if len(balance_df) >= 2:

            latest_balance = balance_df.iloc[-1]

            previous_balance = balance_df.iloc[-2]

            if (
                latest["financing_activity"] < 0
                and latest_balance["borrowings"] < previous_balance["borrowings"]
            ):

                deleveraging_flag = "YES"

        # ======================================================
        # CAPITAL ALLOCATION LABEL
        # ======================================================

        capital_label = capital_allocation_pattern(
            latest["operating_activity"],
            latest["investing_activity"],
            latest["financing_activity"],
            avg_ratio,
        )

        # ======================================================
        # STORE RESULT
        # ======================================================

        results.append(
            {
                "company_id": latest["company_id"],
                "sector": sector,
                "cfo_quality_score": avg_ratio,
                "cfo_quality_label": cfo_label,
                "capex_intensity_pct": capex_pct,
                "capex_label": capex_label,
                "fcf_cagr_5yr": fcf_cagr,
                "fcf_conversion_pct": fcf_conversion,
                "distress_flag": distress_flag,
                "deleveraging_flag": deleveraging_flag,
                "capital_allocation_label": capital_label,
            }
        )

    # ==========================================================
    # CREATE OUTPUT DATAFRAMES
    # ==========================================================

    cashflow_df = pd.DataFrame(results)

    distress_df = pd.DataFrame(distress_alerts)

    # ==========================================================
    # SORT OUTPUT
    # ==========================================================

    if not cashflow_df.empty:

        cashflow_df = cashflow_df.sort_values(by=["sector", "company_id"]).reset_index(
            drop=True
        )

    print(cashflow_df.columns.tolist())
    # ==========================================================
    # SAVE EXCEL
    # ==========================================================

    cashflow_df.to_excel(EXCEL_FILE, index=False)

    # ==========================================================
    # SAVE DISTRESS CSV
    # ==========================================================

    distress_df.to_csv(DISTRESS_FILE, index=False)

    # ==========================================================
    # PRINT SUMMARY
    # ==========================================================

    print("\n")
    print("=" * 65)
    print(" CASH FLOW INTELLIGENCE MODULE COMPLETED ")
    print("=" * 65)

    print(f"Companies Loaded      : {len(company_ids)}")
    print(f"Companies Processed   : {len(cashflow_df)}")
    print(f"Distress Companies    : {len(distress_df)}")

    print("\nFiles Generated")

    print(f"Excel : {EXCEL_FILE}")
    print(f"CSV   : {DISTRESS_FILE}")

    print("=" * 65)

    conn.close()

    log("SQLite Connection Closed.")


# ==========================================================
# MAIN
# ==========================================================

if __name__ == "__main__":
    run_cashflow_intelligence()
