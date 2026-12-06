"""Company clustering utilities.

This module groups companies using financial metrics
for comparative analysis.
"""

import os
import sqlite3

import pandas as pd

import matplotlib.pyplot as plt

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

DB_PATH = "Database/nifty100.db"

conn = sqlite3.connect(DB_PATH)
cashflow = pd.read_excel(
    "/Users/chitranjansahu/nifty100_project/output/cashflow_intelligence.xlsx"
)
ratios = pd.read_sql("SELECT * FROM financial_ratios", conn)

companies = pd.read_sql("SELECT id, company_name FROM companies", conn)

sectors = pd.read_sql("SELECT company_id, broad_sector FROM sectors", conn)

data = (
    ratios.merge(companies, left_on="company_id", right_on="id", how="left")
    .merge(sectors, on="company_id", how="left")
    .merge(
        cashflow[["company_id", "fcf_cagr_5yr"]],
        on="company_id",
        how="left",
    )
)

features = [
    "return_on_equity_pct",
    "debt_to_equity",
    "revenue_cagr_5yr",
    "fcf_cagr_5yr",
    "operating_profit_margin_pct",
]

latest = data.sort_values(["company_id", "year"]).drop_duplicates(
    subset="company_id", keep="last"
)

cluster_df = latest.copy()

for col in features:

    cluster_df[col] = cluster_df.groupby("broad_sector")[col].transform(
        lambda x: x.fillna(x.median())
    )

    cluster_df[col] = cluster_df[col].fillna(cluster_df[col].median())

scaler = StandardScaler()

X = scaler.fit_transform(cluster_df[features])

inertia = []

for k in range(2, 11):

    model = KMeans(n_clusters=k, random_state=42, n_init=10)

    model.fit(X)

    inertia.append(model.inertia_)


os.makedirs("reports", exist_ok=True)

plt.figure(figsize=(8, 5))

plt.plot(range(2, 11), inertia, marker="o")

plt.xlabel("Number of Clusters")

plt.ylabel("Inertia")

plt.title("Elbow Method")

plt.grid(True)

plt.savefig("reports/elbow_plot.png", dpi=300, bbox_inches="tight")

plt.close()

kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)

cluster_df["cluster_id"] = kmeans.fit_predict(X)

distances = kmeans.transform(X)

cluster_df["distance_from_centroid"] = [
    distances[i][cluster] for i, cluster in enumerate(cluster_df["cluster_id"])
]

cluster_names = {
    0: "Core Blue-Chip Leaders",
    1: "Financial Powerhouses",
    2: "High Return Performers",
    3: "Unique Outlier",
    4: "Stable Cash Generators",
}

cluster_df["cluster_name"] = cluster_df["cluster_id"].map(cluster_names)

os.makedirs("output", exist_ok=True)

cluster_df[
    [
        "company_id",
        "cluster_id",
        "cluster_name",
        "distance_from_centroid",
    ]
].to_csv("output/cluster_labels.csv", index=False)

print("Cluster labels saved successfully.")
