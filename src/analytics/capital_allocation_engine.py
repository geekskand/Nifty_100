"""Capital allocation analysis engine.

This module analyzes capital allocation patterns using cash flow,
investment, and financing activities.
"""

import sqlite3
from pathlib import Path

import pandas as pd
from cashflow_kpis import capital_allocation_pattern

# ---------------------------------
# Paths
# ---------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "Database" / "nifty100.db"

print("Loading financial ratios...")

conn = sqlite3.connect(DB_PATH)

query = """
SELECT
    company_id,
    year,
    operating_activity,
    investing_activity,
    financing_activity,
    net_profit
FROM financial_ratios
"""

df = pd.read_sql(query, conn)

# debug
print("\nATGL in SQL dataframe:")
print(df[df["company_id"] == "ATGL"])

print("\nSBIN in SQL dataframe:")
print(df[df["company_id"] == "SBIN"])

print("\nTotal companies:", df["company_id"].nunique())


conn.close()

print(f"Rows Loaded : {len(df)}")

records = []

for _, row in df.iterrows():

    cfo = row["operating_activity"]
    cfi = row["investing_activity"]
    cff = row["financing_activity"]

    pat = row["net_profit"]

    ratio = None

    if pat not in (None, 0):
        ratio = cfo / pat

    pattern = capital_allocation_pattern(cfo, cfi, cff, ratio)

    records.append(
        {
            "company_id": row["company_id"],
            "year": row["year"],
            "cfo_sign": "+" if cfo >= 0 else "-",
            "cfi_sign": "+" if cfi >= 0 else "-",
            "cff_sign": "+" if cff >= 0 else "-",
            "pattern_label": pattern,
        }
    )

output = pd.DataFrame(records)
# debug
print("\nATGL in output dataframe:")
print(output[output["company_id"] == "ATGL"])

print("\nUnique companies in output:", output["company_id"].nunique())


OUTPUT = PROJECT_ROOT / "output"
OUTPUT.mkdir(parents=True, exist_ok=True)

output.to_csv(OUTPUT / "capital_allocation.csv", index=False)

print("✓ capital_allocation.csv saved")
print(output.head())

print()

print("Rows Written :", len(output))
