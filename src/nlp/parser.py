"""NLP parsing utilities.

This module parses financial documents and extracts structured
information for downstream analysis.
"""

import os
import re
import sqlite3

import pandas as pd

# ==========================================================
# Paths
# ==========================================================

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))

DB_PATH = os.path.join(BASE_DIR, "Database", "nifty100.db")

OUTPUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ==========================================================
# Regex Pattern
# ==========================================================

pattern = re.compile(r"(\d+)\s*Years?:?\s*(-?[\d.]+)%")

# ==========================================================
# Load Analysis Table
# ==========================================================

conn = sqlite3.connect(DB_PATH)

analysis = pd.read_sql("SELECT * FROM analysis", conn)

print("Analysis rows :", len(analysis))

# ==========================================================
# Metrics
# ==========================================================

metrics = [
    "compounded_sales_growth",
    "compounded_profit_growth",
    "stock_price_cagr",
    "roe",
]

parsed_rows = []
failed_rows = []

# ==========================================================
# Parse Text
# ==========================================================

for _, row in analysis.iterrows():

    company = row["company_id"]

    for metric in metrics:

        text = str(row[metric]).strip()

        text = text.replace("Last Year", "1 Year")

        match = pattern.fullmatch(text)

        if match:

            parsed_rows.append(
                {
                    "company_id": company,
                    "metric_type": metric,
                    "period_years": int(match.group(1)),
                    "value_pct": float(match.group(2)),
                }
            )

        else:

            failed_rows.append(
                {"company_id": company, "metric_type": metric, "original_text": text}
            )

# ==========================================================
# Save Parsed CSV
# ==========================================================

parsed_df = pd.DataFrame(parsed_rows)

parsed_path = os.path.join(OUTPUT_DIR, "analysis_parsed.csv")

parsed_df.to_csv(parsed_path, index=False)

# ==========================================================
# Save Parse Failures
# ==========================================================

failure_df = pd.DataFrame(failed_rows)

failure_path = os.path.join(OUTPUT_DIR, "parse_failures.csv")

failure_df.to_csv(failure_path, index=False)

# ==========================================================
# Cross Validation
# ==========================================================

review = []

try:

    ratios = pd.read_sql(
        """
        SELECT company_id,
               year,
               revenue_cagr_5yr,
               pat_cagr_5yr
        FROM financial_ratios
        """,
        conn,
    )

    for _, row in parsed_df.iterrows():

        if row["period_years"] != 5:
            continue

        company = row["company_id"]
        metric = row["metric_type"]

        ratio = ratios[ratios["company_id"] == company]

        if ratio.empty:
            continue

        ratio = ratio.iloc[-1]

        computed = None

        if metric == "compounded_sales_growth":
            computed = ratio["revenue_cagr_5yr"]

        elif metric == "compounded_profit_growth":
            computed = ratio["pat_cagr_5yr"]

        if computed is None or pd.isna(computed):
            continue

        try:
            computed = float(computed)
        except (ValueError, TypeError):
            continue

        difference = abs(row["value_pct"] - computed)

        if difference > 5:

            review.append(
                {
                    "company_id": company,
                    "metric": metric,
                    "parsed_value": row["value_pct"],
                    "computed_value": computed,
                    "difference": difference,
                }
            )

except Exception as e:

    print("Cross Validation Skipped")
    print(e)

# ==========================================================
# Save Manual Review (Always Create File)
# ==========================================================

review_df = pd.DataFrame(review)

review_path = os.path.join(OUTPUT_DIR, "manual_review.csv")

review_df.to_csv(review_path, index=False)

print("Manual review records :", len(review_df))
print("Manual Review File Saved At :", review_path)

# ==========================================================
# Close
# ==========================================================

conn.close()

# ==========================================================
# Summary
# ==========================================================

print("=" * 60)
print("NLP PARSER COMPLETED")
print("=" * 60)
print("Parsed Rows     :", len(parsed_df))
print("Failed Rows     :", len(failure_df))
print("Manual Reviews  :", len(review_df))
print("Output Files")
print("✓ analysis_parsed.csv")
print("✓ parse_failures.csv")
print("✓ manual_review.csv")
print("=" * 60)
