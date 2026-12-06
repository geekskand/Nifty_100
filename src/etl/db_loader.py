"""Database loading utilities.

This module loads processed financial datasets into the SQLite
database used by the Nifty100 Financial Intelligence platform.
"""

import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = "/Users/chitranjansahu/nifty100_project/Databasetabase/nifty100.db"

conn = sqlite3.connect("/Users/chitranjansahu/nifty100_project/Database/nifty100.db")

processed_path = Path("/Users/chitranjansahu/nifty100_project/data/processed")

files = [
    "analysis",
    "companies",
    "profitandloss",
    "balancesheet",
    "cashflow",
    "documents",
    "prosandcons",
    "financial_ratios",
    "market_cap",
    "peer_groups",
    "sectors",
    "stock_price",
]

for file_name in files:

    file_path = processed_path / f"{file_name}.csv"

    df = pd.read_csv(file_path)

    if file_name == "market_cap":
        print("\nMarket Cap CSV columns:")
        print(df.columns.tolist())

    df.to_sql(file_name, conn, if_exists="replace", index=False)

    print(f"Loaded {file_name} " f"({df.shape[0]} rows)")

conn.close()

print("\nDatabase loading completed.")
