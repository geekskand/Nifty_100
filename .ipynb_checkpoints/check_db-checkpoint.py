"""Database verification script."""

import sqlite3
import pandas as pd

conn = sqlite3.connect("Database/nifty100.db")

print("Total Rows:")
print(pd.read_sql(
    "SELECT COUNT(*) AS total_rows FROM financial_ratios",
    conn
))

print("\nYears:")
print(pd.read_sql(
    "SELECT DISTINCT year FROM financial_ratios ORDER BY year",
    conn
))

conn.close()