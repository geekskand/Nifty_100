"""Home dashboard page.

This page displays the overall Nifty100 market summary and key metrics.
"""

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from utils.db import (
    get_available_years,
    get_company_list,
    get_home_data,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

# Sidebar Filters
st.sidebar.header("Filters")

years = get_available_years()

year = st.sidebar.selectbox("Financial Year", years, index=len(years) - 1)

companies = get_company_list()

company = st.sidebar.selectbox("Company", ["All"] + companies["company_name"].tolist())

# -----------------------------
# Load Data
# -----------------------------

df = get_home_data(year)
sectors = sorted(df["broad_sector"].dropna().unique())

sector = st.sidebar.selectbox("Sector", ["All"] + sectors)
if st.sidebar.button("Open Company Profile"):

    st.session_state["selected_company"] = company

    st.switch_page("pages/02_profile.py")

if sector != "All":
    df = df[df["broad_sector"] == sector]

if company != "All":
    df = df[df["company_name"] == company]

# Apply Company Filter
if company != "All":
    df = df[df["company_name"] == company]

st.title("🏠 Home Dashboard")

numeric_cols = [
    "return_on_equity_pct",
    "debt_to_equity",
    "interest_coverage",
    "asset_turnover",
    "net_profit_margin_pct",
    "operating_profit_margin_pct",
]

for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")


if df.empty:

    st.warning("No data available.")

    st.stop()

# -----------------------------
# KPI Calculations
# -----------------------------

roe = df["return_on_equity_pct"]

roe = roe[(roe > -100) & (roe < 100)]

avg_roe = roe.mean()

median_de = df["debt_to_equity"].median()

avg_interest = df["interest_coverage"].median()

avg_asset_turnover = df["asset_turnover"].median()

total_companies = len(df)

debt_free = (df["debt_to_equity"] == 0).sum()


# -----------------------------
# KPI Cards
# -----------------------------

# -----------------------------
# KPI Cards
# -----------------------------

c1, c2, c3, c4, c5, c6 = st.columns(6)

with c1:
    st.metric("Companies", total_companies)

with c2:
    st.metric("Avg ROE", f"{avg_roe:.1f}%")

with c3:
    st.metric("Debt/Equity", f"{median_de:.2f}")

with c4:
    st.metric("Interest Cov.", f"{avg_interest:.2f}")

with c5:
    st.metric("Asset Turn.", f"{avg_asset_turnover:.2f}")

with c6:
    st.metric("Debt Free", debt_free)

st.divider()

# -----------------------------
# Charts
# -----------------------------

left, right = st.columns([2, 1])

with left:

    st.subheader("Sector Breakdown")

    sector_df = df.groupby("broad_sector").size().reset_index(name="Companies")

    fig = px.pie(sector_df, names="broad_sector", values="Companies", hole=0.55)

    st.plotly_chart(fig, use_container_width=True)

with right:

    st.subheader("Top Quality Companies")

    top5 = df.sort_values("return_on_equity_pct", ascending=False).head(5)

    st.dataframe(
        top5[
            [
                "company_name",
                "return_on_equity_pct",
                "debt_to_equity",
                "interest_coverage",
            ]
        ].rename(
            columns={
                "company_name": "Company",
                "return_on_equity_pct": "ROE (%)",
                "debt_to_equity": "Debt/Equity",
                "interest_coverage": "Interest Coverage",
            }
        ),
        use_container_width=True,
    )


st.caption(
    "📊 Nifty100 Financial Intelligence Dashboard | " "Developed by Skand Kumar Mishra | "
)
