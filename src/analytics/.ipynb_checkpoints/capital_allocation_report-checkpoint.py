import pandas as pd
from pathlib import Path

# ---------------------------------
# Paths
# ---------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT = PROJECT_ROOT / "output"

CAPITAL_FILE = OUTPUT / "capital_allocation.csv"

CASHFLOW_FILE = OUTPUT / "cashflow_intelligence.xlsx"

print("=" * 60)
print("Capital Allocation Report")
print("=" * 60)

capital_df = pd.read_csv(CAPITAL_FILE)

cashflow_df = pd.read_excel(CASHFLOW_FILE)

print(cashflow_df[cashflow_df["company_id"] == "ATGL"])

print(cashflow_df[cashflow_df["company_id"] == "SBIN"])

print("Capital Allocation Shape :", capital_df.shape)
print("Cashflow Shape           :", cashflow_df.shape)
print()

print("=" * 60)
print("Verification")
print("=" * 60)

companies = capital_df["company_id"].nunique()

periods = capital_df["year"].nunique()

total_rows = len(capital_df)

missing_pattern = capital_df["pattern_label"].isna().sum()

duplicates = capital_df.duplicated(
    subset=["company_id", "year"]
).sum()

rows_per_company = capital_df.groupby("company_id").size()

print(f"Companies             : {companies}")
print(f"Reporting Periods     : {periods}")
print(f"Total Records         : {total_rows}")
print(f"Missing Patterns      : {missing_pattern}")
print(f"Duplicate Records     : {duplicates}")

print("\nRows Per Company")

print(rows_per_company.describe())

if missing_pattern == 0 and duplicates == 0:
    print("\nVerification Passed")
else:
    print("\nVerification Failed")


#distribution Summary

print("\n" + "=" * 60)
print("Capital Allocation Distribution")
print("=" * 60)

# --------------------------------------------------
# Latest Reporting Period
# --------------------------------------------------

print("\n" + "=" * 60)
print("Capital Allocation Distribution")
print("=" * 60)

# --------------------------------------------------
# Latest record for each company
# --------------------------------------------------

capital_df = capital_df.sort_values(
    by=["company_id", "year"]
)

latest_df = (
    capital_df
    .groupby("company_id")
    .tail(1)
)
print("\nATGL in latest_pattern:")
print(latest_df[latest_df["company_id"] == "ATGL"])
print(f"Companies Included : {len(latest_df)}")

# --------------------------------------------------
# Distribution
# --------------------------------------------------

distribution = (
    latest_df["pattern_label"]
    .value_counts()
    .reset_index()
)

distribution.columns = [
    "Pattern",
    "Company_Count"
]

print("\nDistribution Summary\n")
print(distribution)

distribution.to_csv(
    OUTPUT / "capital_allocation_distribution.csv",
    index=False
)

print("\n✓ Distribution report saved")



print("\n" + "=" * 60)
print("Updating Cashflow Intelligence Report")
print("=" * 60)

# --------------------------------------------------
# Latest pattern for each company
# --------------------------------------------------

print("ATGL in capital_df:")
print(capital_df[capital_df["company_id"] == "ATGL"])

print("\nUnique companies in capital_df:", capital_df["company_id"].nunique())



latest_pattern = (
    capital_df
    .sort_values(["company_id", "year"])
    .groupby("company_id")
    .tail(1)
)
print("\nATGL in latest_pattern:")
print(latest_pattern[latest_pattern["company_id"] == "ATGL"])
latest_pattern = latest_pattern[
    ["company_id", "pattern_label"]
].rename(
    columns={
        "pattern_label": "capital_allocation"
    }
)

# --------------------------------------------------
# Merge with cashflow report
# --------------------------------------------------
# --------------------------------------------------
# Remove old capital allocation columns
# --------------------------------------------------

columns_to_remove = [
    "capital_allocation",
    "capital_allocation_x",
    "capital_allocation_y",
    "capital_allocation_label"
]

cashflow_df = cashflow_df.drop(
    columns=[c for c in columns_to_remove if c in cashflow_df.columns],
    errors="ignore"
)

# --------------------------------------------------
# Merge latest capital allocation
# --------------------------------------------------

updated_cashflow = cashflow_df.merge(
    latest_pattern,
    on="company_id",
    how="left"
)

updated_cashflow.rename(
    columns={
        "pattern_label": "capital_allocation"
    },
    inplace=True
)

matched = updated_cashflow["capital_allocation"].notna().sum()
missing = updated_cashflow["capital_allocation"].isna().sum()

print(f"Companies Matched : {matched}")
print(f"Companies Missing : {missing}")


# --------------------------------------------------
# Companies with missing capital allocation
# --------------------------------------------------

missing_companies = updated_cashflow[
    updated_cashflow["capital_allocation"].isna()
]

if not missing_companies.empty:
    print("\nCompanies Missing Capital Allocation:\n")
    print(missing_companies["company_id"].tolist())

    missing_companies.to_csv(
        OUTPUT / "missing_capital_allocation.csv",
        index=False
    )

    print("\n✓ Missing company list saved.")

# --------------------------------------------------
# Save Updated Excel
# --------------------------------------------------

updated_cashflow.to_excel(
    CASHFLOW_FILE,
    index=False
)

print("\n✓ cashflow_intelligence.xlsx updated successfully")