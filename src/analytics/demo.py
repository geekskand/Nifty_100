"""Analytics demonstration module.

This module demonstrates the analytics features
of the Nifty100 Financial Intelligence platform.
"""

import sqlite3
from pathlib import Path

import pandas as pd

# Database Path
DB_PATH = Path("/Users/chitranjansahu/nifty100_project/Database/nifty100.db")

# Connect Database
conn = sqlite3.connect(DB_PATH)

query = """
SELECT
    company_id,
    year,
    net_profit_margin_pct,
    return_on_equity_pct,
    return_on_capital_employed_pct,
    debt_to_equity,
    interest_coverage,
    asset_turnover,
    composite_quality_score
FROM financial_ratios
ORDER BY company_id, year DESC
"""

df = pd.read_sql(query, conn)

conn.close()

# Keep latest financial year for each company
latest = df.sort_values("year").groupby("company_id").tail(1)

print("\n============================================")
print(" NIFTY100 FINANCIAL INTELLIGENCE PLATFORM ")
print(" Financial Ratio Engine Demo")
print("============================================\n")

print(latest.head(10))

print("\nTotal Companies:")
print(len(latest))
