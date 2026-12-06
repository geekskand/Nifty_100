"""Stock screener analytics.

This module provides analytics functions for
screening companies using financial criteria.
"""

import sqlite3
from pathlib import Path

import pandas as pd

# -------------------------------------------------
# Project Paths
# -------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "Database" / "nifty100.db"

OUTPUT_DIR = PROJECT_ROOT / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# -------------------------------------------------
# Connect SQLite
# -------------------------------------------------

conn = sqlite3.connect(DB_PATH)

# -------------------------------------------------
# Read Financial Ratios
# -------------------------------------------------

query = """
SELECT
    company_id,
    year,
    return_on_equity_pct,
    debt_to_equity,
    net_profit_margin_pct,
    asset_turnover,
    composite_quality_score
FROM financial_ratios
"""

df = pd.read_sql(query, conn)

conn.close()

# -------------------------------------------------
# Keep Latest Financial Record
# -------------------------------------------------

latest = df.sort_values("year").groupby("company_id").tail(1).reset_index(drop=True)

# -------------------------------------------------
# Stock Screener
# -------------------------------------------------

screened = latest[
    (latest["return_on_equity_pct"] > 15) & (latest["debt_to_equity"] < 1)
]

# -------------------------------------------------
# Sort Results
# -------------------------------------------------

screened = screened.sort_values(by="return_on_equity_pct", ascending=False)

# -------------------------------------------------
# Save Results
# -------------------------------------------------

output_file = OUTPUT_DIR / "screener_results.csv"

screened.to_csv(output_file, index=False)

# -------------------------------------------------
# Display Results
# -------------------------------------------------

print("\nStock Screener Results")
print(screened.head(20))

print("\nUnique Companies Found:")
print(len(screened))

print(f"\nSaved to: {output_file.resolve()}")
