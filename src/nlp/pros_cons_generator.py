"""Pros and cons generator.

This module generates financial pros and cons for each company
using rule-based natural language processing techniques.
"""

import os
import sqlite3
from datetime import datetime

# DB_PATH = "/Users/chitranjansahu/nifty100_project/Database/nifty100.db"
from pathlib import Path

import pandas as pd

# =========================================================
# PROJECT PATHS
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "Database" / "nifty100.db"

OUTPUT_DIR = PROJECT_ROOT / "output"

OUTPUT_FILE = OUTPUT_DIR / "pros_cons_generated.csv"

# =========================================================
# LOGGER
# =========================================================


def log(message):
    """Log a timestamped status message."""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")


# =========================================================
# CREATE OUTPUT DIRECTORY
# =========================================================

os.makedirs(OUTPUT_DIR, exist_ok=True)


# =========================================================
# CONNECT DATABASE
# =========================================================

log("Connecting SQLite Database...")

conn = sqlite3.connect(DB_PATH)


# =========================================================
# LOAD TABLES
# =========================================================

companies = pd.read_sql("SELECT * FROM companies", conn)

ratios = pd.read_sql("SELECT * FROM financial_ratios", conn)

profit = pd.read_sql("SELECT * FROM profitandloss", conn)

balance = pd.read_sql("SELECT * FROM balancesheet", conn)

cashflow = pd.read_sql("SELECT * FROM cashflow", conn)

log("Tables Loaded Successfully")


# =========================================================
# KEEP ONLY LATEST YEAR RATIOS
# =========================================================

latest_ratios = (
    ratios.sort_values("year").groupby("company_id").tail(1).reset_index(drop=True)
)


latest_balance = (
    balance.sort_values("year").groupby("company_id").tail(1).reset_index(drop=True)
)


latest_profit = (
    profit.sort_values("year").groupby("company_id").tail(1).reset_index(drop=True)
)


latest_cashflow = (
    cashflow.sort_values("year").groupby("company_id").tail(1).reset_index(drop=True)
)


log(f"Companies Loaded : {len(companies)}")
log(f"Financial Ratio Records : {len(latest_ratios)}")
# =========================================================
# CONVERT NUMERIC COLUMNS
# =========================================================

numeric_columns = [
    "revenue_cagr_5yr",
    "pat_cagr_5yr",
    "eps_cagr_5yr",
    "return_on_equity_pct",
    "operating_profit_margin_pct",
    "interest_coverage",
    "dividend_yield",
    "free_cash_flow_cr",
    "debt_to_equity",
    "return_on_capital_employed_pct",
    "dividend_payout_ratio_pct",
]

for col in numeric_columns:

    latest_ratios[col] = (
        latest_ratios[col]
        .astype(str)
        .str.replace("%", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
    )

    latest_ratios[col] = pd.to_numeric(latest_ratios[col], errors="coerce")

# =========================================================
# OUTPUT LIST
# =========================================================

pros_cons = []


# =========================================================
# HELPER FUNCTION
# =========================================================


def add_rule(company_id, rule_type, rule_id, text, confidence):
    """Add a generated rule to the output."""
    confidence = max(60, min(100, round(confidence)))

    pros_cons.append(
        {
            "company_id": company_id,
            "type": rule_type,
            "rule_id": rule_id,
            "text": text,
            "confidence_pct": confidence,
        }
    )


# =========================================================
# CONFIDENCE FUNCTIONS
# =========================================================


def confidence_above(value, threshold):
    """Calculate the confidence score for values above a threshold."""
    score = 60 + (value - threshold) * 2
    return min(score, 100)


def confidence_below(value, threshold):
    """Calculate the confidence score for values below a threshold."""
    score = 60 + (threshold - value) * 2
    return min(score, 100)


# =========================================================
# TREND HELPERS
# =========================================================


def increasing(series):
    """Return True if values continuously increase."""
    values = list(series)

    if len(values) < 2:
        return False

    return all(values[i] > values[i - 1] for i in range(1, len(values)))


def decreasing(series):
    """Return True if values continuously decrease."""
    values = list(series)

    if len(values) < 2:
        return False

    return all(values[i] < values[i - 1] for i in range(1, len(values)))


# =========================================================
# HISTORY HELPERS
# =========================================================


def last_n_profit(company_id, n=3):
    """Return the last N profit records for a company."""
    df = profit[profit.company_id == company_id].sort_values("year").tail(n)
    return df


def last_n_balance(company_id, n=3):
    """Return the last N balance sheet records for a company."""
    df = balance[balance.company_id == company_id].sort_values("year").tail(n)
    return df


def last_n_ratios(company_id, n=3):
    """Return the last N financial ratio records for a company."""
    df = ratios[ratios.company_id == company_id].sort_values("year").tail(n)
    return df


def last_n_cashflow(company_id, n=3):
    """Return the last N cash flow records for a company."""
    df = cashflow[cashflow.company_id == company_id].sort_values("year").tail(n)
    return df


print("=" * 60)
print("AUTO PROS & CONS GENERATOR")
print("=" * 60)
# =========================================================
# PRO RULES
# =========================================================

log("Generating PRO Rules...")

for _, row in latest_ratios.iterrows():

    company_id = row["company_id"]

    # -----------------------------------------------------
    # P01 : ROE > 20%
    # -----------------------------------------------------
    if row["return_on_equity_pct"] > 20:

        add_rule(
            company_id,
            "PRO",
            "P01",
            "ROE exceeds 20%, indicating efficient utilization of shareholders' capital.",
            confidence_above(row["return_on_equity_pct"], 20),
        )

    # -----------------------------------------------------
    # P02 : Debt Free
    # -----------------------------------------------------
    if row["debt_to_equity"] == 0:

        add_rule(
            company_id,
            "PRO",
            "P02",
            "Company is virtually debt free, reducing financial risk.",
            95,
        )

    # print(type(row["revenue_cagr_5yr"]))
    # print(row["revenue_cagr_5yr"])
    # -----------------------------------------------------
    # P03 : Revenue CAGR >15%
    # -----------------------------------------------------
    if row["revenue_cagr_5yr"] > 15:

        add_rule(
            company_id,
            "PRO",
            "P03",
            "Revenue has grown consistently over the last five years.",
            confidence_above(row["revenue_cagr_5yr"], 15),
        )

    # -----------------------------------------------------
    # P04 : PAT CAGR >20%
    # -----------------------------------------------------
    if row["pat_cagr_5yr"] > 20:

        add_rule(
            company_id,
            "PRO",
            "P04",
            "Profit after tax has delivered strong long-term growth.",
            confidence_above(row["pat_cagr_5yr"], 20),
        )

    # -----------------------------------------------------
    # P05 : Operating Margin >25%
    # -----------------------------------------------------
    if row["operating_profit_margin_pct"] > 25:

        add_rule(
            company_id,
            "PRO",
            "P05",
            "Operating profit margin is healthy, indicating operational efficiency.",
            confidence_above(row["operating_profit_margin_pct"], 25),
        )

    # -----------------------------------------------------
    # P06 : Interest Coverage >10
    # -----------------------------------------------------
    if row["interest_coverage"] > 10:

        add_rule(
            company_id,
            "PRO",
            "P06",
            "Interest coverage is very strong, indicating low debt servicing risk.",
            confidence_above(row["interest_coverage"], 10),
        )

    # -----------------------------------------------------
    # P07 : Dividend Yield >2%
    # -----------------------------------------------------
    if row["dividend_yield"] > 2:

        add_rule(
            company_id,
            "PRO",
            "P07",
            "Company offers an attractive dividend yield.",
            confidence_above(row["dividend_yield"], 2),
        )

    # -----------------------------------------------------
    # P08 : EPS CAGR >15%
    # -----------------------------------------------------
    if row["eps_cagr_5yr"] > 15:

        add_rule(
            company_id,
            "PRO",
            "P08",
            "Earnings per share have shown strong long-term growth.",
            confidence_above(row["eps_cagr_5yr"], 15),
        )

    # -----------------------------------------------------
    # P09 : Positive Free Cash Flow
    # -----------------------------------------------------
    if row["free_cash_flow_cr"] > 0:

        add_rule(
            company_id,
            "PRO",
            "P09",
            "Company is generating positive free cash flow.",
            confidence_above(row["free_cash_flow_cr"], 0),
        )

    # -----------------------------------------------------
    # P10 : ROE Improving for 3 Years
    # -----------------------------------------------------
    hist = last_n_ratios(company_id, 3)

    if len(hist) == 3:

        if increasing(hist["return_on_equity_pct"]):

            add_rule(
                company_id,
                "PRO",
                "P10",
                "Return on Equity has improved consistently during the last three years.",
                88,
            )

    # -----------------------------------------------------
    # P11 : Positive Operating Cash Flow
    # -----------------------------------------------------
    cf = last_n_cashflow(company_id, 1)

    if len(cf) > 0:

        if cf.iloc[-1]["operating_activity"] > 0:

            add_rule(
                company_id,
                "PRO",
                "P11",
                "Operating cash flow remains positive, supporting business operations.",
                86,
            )

    # -----------------------------------------------------
    # P12 : Assets Increasing & Borrowings Decreasing
    # -----------------------------------------------------
    bs = last_n_balance(company_id, 3)

    if len(bs) == 3:

        assets_up = increasing(bs["total_assets"])

        debt_down = decreasing(bs["borrowings"])

        if assets_up and debt_down:

            add_rule(
                company_id,
                "PRO",
                "P12",
                "Assets are increasing while borrowings are declining, indicating improving financial strength.",
                92,
            )

log("✓ PRO Rules Completed")

print(f"Total Rules Generated So Far : {len(pros_cons)}")


# =========================================================
# CON RULES
# =========================================================

log("Generating CON Rules...")

for _, row in latest_ratios.iterrows():

    company_id = row["company_id"]

    # -----------------------------------------------------
    # C01 : Debt to Equity > 2
    # -----------------------------------------------------
    if row["debt_to_equity"] > 2:

        add_rule(
            company_id,
            "CON",
            "C01",
            "High debt-to-equity ratio increases financial risk.",
            confidence_above(row["debt_to_equity"], 2),
        )

    # -----------------------------------------------------
    # C02 : Revenue CAGR < 5%
    # -----------------------------------------------------
    if row["revenue_cagr_5yr"] < 5:

        add_rule(
            company_id,
            "CON",
            "C02",
            "Revenue growth has remained weak over the last five years.",
            confidence_below(row["revenue_cagr_5yr"], 5),
        )

    # -----------------------------------------------------
    # C03 : PAT CAGR < 5%
    # -----------------------------------------------------
    if row["pat_cagr_5yr"] < 5:

        add_rule(
            company_id,
            "CON",
            "C03",
            "Profit growth has been weak during the last five years.",
            confidence_below(row["pat_cagr_5yr"], 5),
        )

    # -----------------------------------------------------
    # C04 : ROCE < 10%
    # -----------------------------------------------------
    if row["return_on_capital_employed_pct"] < 10:

        add_rule(
            company_id,
            "CON",
            "C04",
            "Return on Capital Employed is below the desired level.",
            confidence_below(row["return_on_capital_employed_pct"], 10),
        )

    # -----------------------------------------------------
    # C05 : Interest Coverage < 1.5
    # -----------------------------------------------------
    if row["interest_coverage"] < 1.5:

        add_rule(
            company_id,
            "CON",
            "C05",
            "Low interest coverage indicates difficulty in servicing debt.",
            confidence_below(row["interest_coverage"], 1.5),
        )

    # -----------------------------------------------------
    # C06 : Negative Free Cash Flow
    # -----------------------------------------------------
    if row["free_cash_flow_cr"] < 0:

        add_rule(
            company_id,
            "CON",
            "C06",
            "Negative free cash flow may indicate cash flow stress.",
            confidence_above(abs(row["free_cash_flow_cr"]), 0),
        )

    # -----------------------------------------------------
    # C07 : Negative Net Profit
    # -----------------------------------------------------
    latest_p = last_n_profit(company_id, 1)

    if len(latest_p):

        if latest_p.iloc[-1]["net_profit"] < 0:

            add_rule(
                company_id,
                "CON",
                "C07",
                "Company reported a net loss in the latest financial year.",
                95,
            )

    # -----------------------------------------------------
    # C08 : OPM Declining 3 Years
    # -----------------------------------------------------
    hist_profit = last_n_profit(company_id, 3)

    if len(hist_profit) == 3:

        if decreasing(hist_profit["opm_percentage"]):

            add_rule(
                company_id,
                "CON",
                "C08",
                "Operating margin has declined consistently over the last three years.",
                88,
            )

    # -----------------------------------------------------
    # C09 : Revenue Declining 2 Years
    # -----------------------------------------------------
    hist_profit = last_n_profit(company_id, 2)

    if len(hist_profit) == 2:

        sales = hist_profit["sales"].tolist()

        if sales[1] < sales[0]:

            add_rule(
                company_id,
                "CON",
                "C09",
                "Revenue has declined compared to the previous year.",
                84,
            )

    # -----------------------------------------------------
    # C10 : EPS Declining 3 Years
    # -----------------------------------------------------
    hist_profit = last_n_profit(company_id, 3)

    if len(hist_profit) == 3:

        if decreasing(hist_profit["eps"]):

            add_rule(
                company_id,
                "CON",
                "C10",
                "Earnings per share have declined continuously for three years.",
                90,
            )

    # -----------------------------------------------------
    # C11 : Borrowings Increasing 3 Years
    # -----------------------------------------------------
    hist_balance = last_n_balance(company_id, 3)

    if len(hist_balance) == 3:

        if increasing(hist_balance["borrowings"]):

            add_rule(
                company_id,
                "CON",
                "C11",
                "Borrowings have increased consistently over the last three years.",
                87,
            )

    # -----------------------------------------------------
    # C12 : Dividend Payout > 100%
    # -----------------------------------------------------
    if row["dividend_payout_ratio_pct"] > 100:

        add_rule(
            company_id,
            "CON",
            "C12",
            "Dividend payout exceeds earnings, which may not be sustainable.",
            confidence_above(row["dividend_payout_ratio_pct"], 100),
        )

log("✓ CON Rules Completed")

print(f"Total Rules Generated : {len(pros_cons)}")


# =========================================================
# CREATE DATAFRAME
# =========================================================

log("Creating Output DataFrame...")

pros_cons_df = pd.DataFrame(pros_cons)

# =========================================================
# VALIDATION
# Every company should have at least
# 1 PRO
# 1 CON
# =========================================================

log("Running Validation...")

company_ids = companies["id"].unique()

for cid in company_ids:

    company_records = pros_cons_df[pros_cons_df["company_id"] == cid]

    pro_count = len(company_records[company_records["type"] == "PRO"])

    con_count = len(company_records[company_records["type"] == "CON"])

    # ------------------------------
    # Default PRO
    # ------------------------------
    if pro_count == 0:

        pros_cons_df.loc[len(pros_cons_df)] = {
            "company_id": cid,
            "type": "PRO",
            "rule_id": "P00",
            "text": "Company maintains a stable financial profile.",
            "confidence_pct": 60,
        }

    # ------------------------------
    # Default CON
    # ------------------------------
    if con_count == 0:

        pros_cons_df.loc[len(pros_cons_df)] = {
            "company_id": cid,
            "type": "CON",
            "rule_id": "C00",
            "text": "Further improvement in financial performance is possible.",
            "confidence_pct": 60,
        }


# =========================================================
# SORT OUTPUT
# =========================================================

# Remove duplicate rules
pros_cons_df = pros_cons_df.drop_duplicates(subset=["company_id", "rule_id"])

# PRO first, then CON
pros_cons_df["type_order"] = pros_cons_df["type"].map({"PRO": 0, "CON": 1})

pros_cons_df = (
    pros_cons_df.sort_values(by=["company_id", "type_order", "rule_id"])
    .drop(columns="type_order")
    .reset_index(drop=True)
)


pros_cons_df = pros_cons_df.drop_duplicates(subset=["company_id", "rule_id"])
# =========================================================
# SAVE CSV
# =========================================================

pros_cons_df.to_csv(OUTPUT_FILE, index=False)

log("CSV Saved Successfully")


# =========================================================
# SUMMARY
# =========================================================

total_pros = len(pros_cons_df[pros_cons_df["type"] == "PRO"])

total_cons = len(pros_cons_df[pros_cons_df["type"] == "CON"])

print("\n")
print("=" * 65)
print("AUTO PROS & CONS GENERATOR COMPLETED")
print("=" * 65)

print(f"Companies Loaded          : {len(company_ids)}")
print(f"Pros Generated           : {total_pros}")
print(f"Cons Generated           : {total_cons}")
print(f"Total Statements         : {len(pros_cons_df)}")

print("\nOutput File")
print(OUTPUT_FILE)

print("=" * 65)
print("Validation Passed")
print("Each company has at least 1 PRO and 1 CON")
print("=" * 65)


# =========================================================
# SAMPLE OUTPUT
# =========================================================

print("\nSample Output\n")

print(pros_cons_df.head(20))


# =========================================================
# CLOSE DATABASE
# =========================================================

conn.close()

log("SQLite Connection Closed.")
