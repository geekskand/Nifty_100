"""Peer comparison analytics.

This module provides peer comparison metrics
for companies within the same sector.
"""

import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path("/Users/chitranjansahu/nifty100_project/Database/nifty100.db")

PEER_FILE = Path(
    "/Users/chitranjansahu/nifty100_project/data/Supporting Data Set/peer_groups.xlsx"
)

# ----------------------------------------------------
# Load Financial Ratios
# ----------------------------------------------------

conn = sqlite3.connect(DB_PATH)

financial = pd.read_sql("SELECT * FROM financial_ratios", conn)

conn.close()

financial = (
    financial.sort_values("year").groupby("company_id").tail(1).reset_index(drop=True)
)

# ----------------------------------------------------
# Load Peer Groups
# ----------------------------------------------------

peer = pd.read_excel(
    PEER_FILE, usecols=["company_id", "peer_group_name", "is_benchmark"]
)

# ----------------------------------------------------
# Merge
# ----------------------------------------------------

df = financial.merge(peer, on="company_id", how="left")

# ----------------------------------------------------
# Metrics
# ----------------------------------------------------

metrics = [
    "return_on_equity_pct",
    "return_on_capital_employed_pct",
    "net_profit_margin_pct",
    "interest_coverage",
    "asset_turnover",
    "debt_to_equity",
    "free_cash_flow_cr",
    "revenue_cagr_5yr",
    "pat_cagr_5yr",
    "eps_cagr_5yr",
]

records = []

# ----------------------------------------------------
# Percentile Ranking
# ----------------------------------------------------

for group_name, group_df in df.groupby("peer_group_name"):

    if pd.isna(group_name):
        continue

    for metric in metrics:

        temp = group_df.copy()

        # Lower Debt-to-Equity is better
        if metric == "debt_to_equity":

            temp["percentile_rank"] = ((1 - temp[metric].rank(pct=True)) * 100).round(2)

        else:

            temp["percentile_rank"] = (temp[metric].rank(pct=True) * 100).round(2)

        for _, row in temp.iterrows():

            records.append(
                {
                    "company_id": row["company_id"],
                    "peer_group_name": group_name,
                    "metric": metric,
                    "value": row[metric],
                    "percentile_rank": row["percentile_rank"],
                    "year": row["year"],
                }
            )

# ----------------------------------------------------
# Create DataFrame
# ----------------------------------------------------

peer_percentiles = pd.DataFrame(records)

# ----------------------------------------------------
# Save to SQLite
# ----------------------------------------------------

conn = sqlite3.connect(DB_PATH)

peer_percentiles.to_sql("peer_percentiles", conn, if_exists="replace", index=False)

rows = pd.read_sql("SELECT COUNT(*) FROM peer_percentiles", conn)

print("\nPeer Percentiles Table")
print(rows)

conn.close()

# ----------------------------------------------------
# Companies without Peer Group
# ----------------------------------------------------

print("\nCompanies Without Peer Group")

no_peer = df[df["peer_group_name"].isna()]

for company in no_peer["company_id"]:

    print(f"{company} : No peer group assigned")

# ----------------------------------------------------
# Summary
# ----------------------------------------------------

print("\nPeer Percentiles")
print(peer_percentiles.head())

print("\nTotal Records:")
print(len(peer_percentiles))

print("\nMerged Shape:")
print(df.shape)

print("\nCompanies with Peer Groups:")
print(df["peer_group_name"].notna().sum())

print("\nCompanies without Peer Groups:")
print(df["peer_group_name"].isna().sum())

print("\nSample:")

print(df[["company_id", "peer_group_name", "is_benchmark"]].head(15))
