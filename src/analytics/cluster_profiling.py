"""Company cluster profiling utilities.

This module profiles company clusters based on financial
characteristics and performance metrics.
"""

import os
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from scipy.stats import zscore

conn = sqlite3.connect("Database/nifty100.db")

ratios = pd.read_sql("SELECT * FROM financial_ratios", conn)
companies = pd.read_sql("SELECT id, company_name FROM companies", conn)
sectors = pd.read_sql("SELECT company_id,broad_sector FROM sectors", conn)

clusters = pd.read_csv(
    "/Users/chitranjansahu/nifty100_project/output/cluster_labels.csv"
)
cashflow = pd.read_excel(
    "/Users/chitranjansahu/nifty100_project/output/cashflow_intelligence.xlsx"
)

data = (
    ratios.merge(companies, left_on="company_id", right_on="id", how="left")
    .merge(sectors, on="company_id", how="left")
    .merge(cashflow[["company_id", "fcf_cagr_5yr"]], on="company_id", how="left")
    .merge(clusters[["company_id", "cluster_id"]], on="company_id", how="left")
)

latest = data.sort_values(["company_id", "year"]).drop_duplicates(
    "company_id", keep="last"
)

features = [
    "return_on_equity_pct",
    "debt_to_equity",
    "revenue_cagr_5yr",
    "fcf_cagr_5yr",
    "operating_profit_margin_pct",
]

mean_profile = latest.groupby("cluster_id")[features].mean()

median_profile = latest.groupby("cluster_id")[features].median()

print("\nCluster Mean Profile")
print(mean_profile)

print("\nCluster Median Profile")
print(median_profile)

print("\n" + "=" * 70)
print("COMPANIES IN EACH CLUSTER")
print("=" * 70)


corr_features = [
    "return_on_equity_pct",
    "return_on_capital_employed_pct",
    "debt_to_equity",
    "revenue_cagr_5yr",
    "fcf_cagr_5yr",
    "operating_profit_margin_pct",
    "net_profit_margin_pct",
    "pe_ratio",
    "pb_ratio",
    "composite_quality_score",
]

corr = latest[corr_features].corr(method="pearson")


plt.figure(figsize=(12, 10))

sns.heatmap(corr, annot=True, cmap="RdYlGn", fmt=".2f")

plt.title("Financial KPI Correlation")

plt.tight_layout()
os.makedirs("output", exist_ok=True)
os.makedirs("reports", exist_ok=True)
plt.savefig("reports/correlation_heatmap.png", dpi=300)

plt.close()

for col in corr_features:

    latest[col + "_z"] = latest.groupby("broad_sector")[col].transform(
        lambda x: (
            pd.Series(0, index=x.index)
            if (x.std() == 0 or len(x.dropna()) < 2)
            else pd.Series(zscore(x, nan_policy="omit"), index=x.index)
        )
    )

z_cols = [c for c in latest.columns if c.endswith("_z")]

latest["outlier"] = latest[z_cols].abs().gt(3).any(axis=1)

latest[latest["outlier"]].to_csv("output/outlier_report.csv", index=False)
print("✓ Correlation heatmap saved successfully.")

stats_features = corr_features

portfolio_stats = pd.DataFrame(
    {
        "Mean": latest[stats_features].mean(),
        "Std": latest[stats_features].std(),
        "P10": latest[stats_features].quantile(0.10),
        "P25": latest[stats_features].quantile(0.25),
        "P50": latest[stats_features].quantile(0.50),
        "P75": latest[stats_features].quantile(0.75),
        "P90": latest[stats_features].quantile(0.90),
    }
)

portfolio_stats.to_csv("output/portfolio_stats.csv")
print("✓ Outlier report saved successfully.")

print("✓ Portfolio statistics saved successfully.")
