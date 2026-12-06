"""Company ranking utilities.

This module ranks companies using financial
performance indicators.
"""

import sqlite3
from pathlib import Path

import pandas as pd

# ----------------------------------------
# Paths
# ----------------------------------------

DB_PATH = Path("/Users/chitranjansahu/nifty100_project/Database/nifty100.db")

print("Loading financial ratios...")

conn = sqlite3.connect(DB_PATH)

df = pd.read_sql("SELECT * FROM financial_ratios", conn)

conn.close()

print("Financial Ratios Loaded.")

# ----------------------------------------
# Keep Latest Year Only
# ----------------------------------------

df = df.sort_values("year").groupby("company_id").tail(1).reset_index(drop=True)

print("\nLatest Financial Records")

print(df.head())

print("\nRows:")
print(len(df))

# -------------------------------------------------
# Calculate Percentile Scores
# -------------------------------------------------

print("\nCalculating Percentile Scores...")

metrics = [
    "return_on_equity_pct",
    "return_on_capital_employed_pct",
    "revenue_cagr_5yr",
    "pat_cagr_5yr",
    "eps_cagr_5yr",
    "net_profit_margin_pct",
    "debt_to_equity",
    "composite_quality_score",
]

for metric in metrics:

    if metric == "debt_to_equity":

        df[f"{metric}_score"] = ((1 - df[metric].rank(pct=True)) * 100).round(2)

    else:

        df[f"{metric}_score"] = (df[metric].rank(pct=True) * 100).round(2)

print("Percentile Scores Completed.")

print("\nSample Scores")

print(
    df[
        [
            "company_id",
            "return_on_equity_pct_score",
            "return_on_capital_employed_pct_score",
            "revenue_cagr_5yr_score",
            "debt_to_equity_score",
        ]
    ].head()
)
# -------------------------------------------------
# Calculate Overall Weighted Score
# -------------------------------------------------

print("\nCalculating Overall Scores...")

score_columns = [
    "return_on_equity_pct_score",
    "return_on_capital_employed_pct_score",
    "revenue_cagr_5yr_score",
    "pat_cagr_5yr_score",
    "eps_cagr_5yr_score",
    "net_profit_margin_pct_score",
    "debt_to_equity_score",
    "composite_quality_score_score",
]

print("\nMissing Values Before Fill:")
print(df[score_columns].isna().sum())

# Replace missing scores with 0
df[score_columns] = df[score_columns].fillna(0)

df["overall_score"] = (
    df["return_on_equity_pct_score"] * 0.20
    + df["return_on_capital_employed_pct_score"] * 0.15
    + df["revenue_cagr_5yr_score"] * 0.15
    + df["pat_cagr_5yr_score"] * 0.15
    + df["eps_cagr_5yr_score"] * 0.10
    + df["net_profit_margin_pct_score"] * 0.10
    + df["debt_to_equity_score"] * 0.10
    + df["composite_quality_score_score"] * 0.05
).round(2)

print("Overall Score Calculation Completed.")
df[score_columns] = df[score_columns].fillna(0)
print("Overall Score Calculation Completed.")

# -------------------------------------------------
# Company Ranking
# -------------------------------------------------

print("\nGenerating Company Rankings...")

df = df.sort_values("overall_score", ascending=False)

df["overall_rank"] = range(1, len(df) + 1)

print("Ranking Completed.")

# -------------------------------------------------
# Save Rankings
# -------------------------------------------------

print("\nSaving Rankings to SQLite...")

conn = sqlite3.connect(DB_PATH)

df[["company_id", "year", "overall_score", "overall_rank"]].to_sql(
    "stock_rankings", conn, if_exists="replace", index=False
)

rows = pd.read_sql("SELECT COUNT(*) AS total_rows FROM stock_rankings", conn)

print("\nStock Rankings Table")
print(rows)

print("\nTop 10 Companies")

print(df[["overall_rank", "company_id", "overall_score"]].head(10))

conn.close()

print("\n Ranking Engine Completed Successfully.")
