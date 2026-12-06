"""Portfolio analytics utilities.

This module calculates portfolio-level financial
performance metrics.
"""

import sqlite3
from pathlib import Path

import pandas as pd

# ----------------------------------------
# Database Path
# ----------------------------------------

DB_PATH = Path("/Users/chitranjansahu/nifty100_project/Database/nifty100.db")

print("Loading ranking data...")

conn = sqlite3.connect(DB_PATH)

query = """
SELECT
    sr.company_id,
    sr.year,
    sr.overall_score,
    sr.overall_rank,

    fr.revenue_cagr_5yr,
    fr.pat_cagr_5yr,
    fr.eps_cagr_5yr,

    fr.return_on_equity_pct,
    fr.return_on_capital_employed_pct,

    fr.pe_ratio,
    fr.pb_ratio,
    fr.dividend_yield,

    fr.debt_to_equity,
    fr.composite_quality_score

FROM stock_rankings sr

JOIN financial_ratios fr

ON sr.company_id = fr.company_id
AND sr.year = fr.year
"""

df = pd.read_sql(query, conn)

conn.close()

print("Ranking data loaded.")

print("\nRows:")
print(len(df))

print("\nColumns:")
print(df.columns.tolist())

print("\nSample:")
print(df.head())

print("\nMerged Portfolio Data")

print(df.head())

print("\nColumns")

print(df.columns.tolist())

print("\nRows")

print(len(df))

# -------------------------------------------------
# Portfolio Generation
# -------------------------------------------------

print("\nGenerating Portfolios...")

portfolios = []

# -------------------------------
# 1. Growth Portfolio
# -------------------------------

growth = df.sort_values(["revenue_cagr_5yr", "pat_cagr_5yr"], ascending=False).head(10)

growth["portfolio_name"] = "Growth"

portfolios.append(growth)

# -------------------------------
# 2. Value Portfolio
# -------------------------------

value = df.sort_values(["pe_ratio", "pb_ratio"], ascending=True).head(10)

value["portfolio_name"] = "Value"

portfolios.append(value)

# -------------------------------
# 3. Dividend Portfolio
# -------------------------------

dividend = df.sort_values("dividend_yield", ascending=False).head(10)

dividend["portfolio_name"] = "Dividend"

portfolios.append(dividend)

# -------------------------------
# 4. Quality Portfolio
# -------------------------------

quality = df.sort_values("composite_quality_score", ascending=False).head(10)

quality["portfolio_name"] = "Quality"

portfolios.append(quality)

# -------------------------------
# 5. Low Risk Portfolio
# -------------------------------

low_risk = df.sort_values(
    ["debt_to_equity", "return_on_equity_pct"], ascending=[True, False]
).head(10)

low_risk["portfolio_name"] = "Low Risk"

portfolios.append(low_risk)

# -------------------------------
# 6. Top Ranked Portfolio
# -------------------------------

top_ranked = df.sort_values("overall_rank").head(20)

top_ranked["portfolio_name"] = "Top Ranked"

portfolios.append(top_ranked)

portfolio_df = pd.concat(portfolios, ignore_index=True)

print("Portfolio Generation Completed.")

# -------------------------------------------------
# Save Portfolio Recommendations
# -------------------------------------------------

print("\nSaving Portfolio Recommendations...")

conn = sqlite3.connect(DB_PATH)

portfolio_df[
    ["portfolio_name", "company_id", "year", "overall_rank", "overall_score"]
].to_sql("portfolio_recommendations", conn, if_exists="replace", index=False)

rows = pd.read_sql(
    """
    SELECT COUNT(*) AS total_rows
    FROM portfolio_recommendations
    """,
    conn,
)

print("\nPortfolio Recommendation Table")
print(rows)

conn.close()
# -------------------------------------------------
# Display Portfolio Summary
# -------------------------------------------------

print("\nPortfolio Summary")

for name in portfolio_df["portfolio_name"].unique():

    print(f"\n{name} Portfolio")

    print(
        portfolio_df[portfolio_df["portfolio_name"] == name][
            ["company_id", "overall_rank", "overall_score"]
        ].head()
    )

print("\n Portfolio Engine Completed Successfully.")
