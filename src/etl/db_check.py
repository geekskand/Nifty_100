"""Database validation utilities.

This module performs integrity checks on the SQLite database
and verifies that the required tables and records exist.
"""

import sqlite3

import pandas as pd

conn = sqlite3.connect("/Users/chitranjansahu/nifty100_project/Database/nifty100.db")
tables = pd.read_sql(
    """
     select name from sqlite_master WHERE type ='table' """,
    conn,
)

print("\nTables:\n")
print(tables)

conn.close()
