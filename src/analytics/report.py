"""Financial reporting utilities.

This module generates analytical reports from
calculated financial metrics.
"""

import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path("/Users/chitranjansahu/nifty100_project/Database/nifty100.db")

print("Loading database...")

conn = sqlite3.connect(DB_PATH)

financial = pd.read_sql("SELECT * FROM financial_ratios", conn)

ranking = pd.read_sql("SELECT * FROM stock_rankings", conn)

portfolio = pd.read_sql("SELECT * FROM portfolio_recommendations", conn)

peer = pd.read_sql("SELECT * FROM peer_percentiles", conn)

conn.close()

print("Database Loaded Successfully.")

print("\nFinancial Ratios:", len(financial))
print("Rankings:", len(ranking))
print("Portfolio Recommendations:", len(portfolio))
print("Peer Percentiles:", len(peer))
print("\nFinancial Columns")
print(financial.columns.tolist())

print("\nRanking Columns")
print(ranking.columns.tolist())

print("\nPortfolio Columns")
print(portfolio.columns.tolist())

print("\nPeer Columns")
print(peer.columns.tolist())
# -------------------------------------------------
# Keep Latest Financial Record
# -------------------------------------------------

financial = (
    financial.sort_values("year").groupby("company_id").tail(1).reset_index(drop=True)
)

print("\nLatest Financial Records:")
print(len(financial))
# -------------------------------------------------
# Merge Ranking
# -------------------------------------------------

report = financial.merge(ranking, on=["company_id", "year"], how="left")

print("\nAfter Ranking Merge:")
print(report.shape)
# -------------------------------------------------
# Portfolio Membership
# -------------------------------------------------

portfolio_summary = (
    portfolio.groupby("company_id")["portfolio_name"]
    .apply(lambda x: ", ".join(sorted(x.unique())))
    .reset_index()
)

report = report.merge(portfolio_summary, on="company_id", how="left")

print("\nAfter Portfolio Merge:")
print(report.shape)
# -------------------------------------------------
# Peer Group
# -------------------------------------------------

peer_summary = peer[["company_id", "peer_group_name"]].drop_duplicates()

report = report.merge(peer_summary, on="company_id", how="left")

print("\nAfter Peer Merge:")
print(report.shape)
# -------------------------------------------------
# Final Company Report
# -------------------------------------------------

print("\nCompany Report Preview")

print(
    report[
        [
            "company_id",
            "year",
            "overall_rank",
            "overall_score",
            "portfolio_name",
            "peer_group_name",
            "composite_quality_score",
        ]
    ].head(15)
)

print("\nTotal Companies:")
print(len(report))
# -------------------------------------------------
# Export Company Report
# -------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = PROJECT_ROOT / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

excel_file = OUTPUT_DIR / "company_report.xlsx"
csv_file = OUTPUT_DIR / "company_report.csv"

report.to_excel(excel_file, index=False)

report.to_csv(csv_file, index=False)

print("\nReports Exported Successfully!")
print(f"Excel : {excel_file}")
print(f"CSV   : {csv_file}")
# -------------------------------------------------
# Company Statistics
# -------------------------------------------------

print("\n========== Company Report Statistics ==========")

print(f"Total Companies              : {len(report)}")
print(f"Companies with Peer Groups   : {report['peer_group_name'].notna().sum()}")
print(f"Companies in Portfolios      : {report['portfolio_name'].notna().sum()}")

print(f"\nAverage Overall Score        : {round(report['overall_score'].mean(), 2)}")
print(f"Highest Overall Score        : {round(report['overall_score'].max(), 2)}")
print(f"Lowest Overall Score         : {round(report['overall_score'].min(), 2)}")
# -------------------------------------------------
# Top 10 Companies
# -------------------------------------------------

print("\n========== Top 10 Companies ==========")

top10 = report.sort_values("overall_rank").head(10)

print(top10[["overall_rank", "company_id", "overall_score", "portfolio_name"]])
print("Project Root :", PROJECT_ROOT)
print("Output Folder:", OUTPUT_DIR.resolve())
print("Excel File   :", excel_file.resolve())
print("CSV File     :", csv_file.resolve())

print("\n Company Report Generator Completed Successfully.")
