"""Company profile dashboard page.

This page displays detailed company information and financial highlights.
"""

import time

import pandas as pd
import plotly.express as px
import streamlit as st
from utils.db import (
    get_companies,
    get_company_details,
    get_pros_cons,
    get_ratios,
    get_revenue_profit,
)

st.title("🏢 Company Profile")

# ======================================================
# Company Selection
# ======================================================
start_time = time.time()
companies = get_companies()

default_company = st.session_state.get(
    "selected_company", companies["company_name"].iloc[0]
)

company = st.selectbox(
    "Select Company",
    companies["company_name"],
    index=(
        companies["company_name"].tolist().index(default_company)
        if default_company in companies["company_name"].tolist()
        else 0
    ),
)

# Save selection so other pages can use it
st.session_state["selected_company"] = company

ticker = companies.loc[companies["company_name"] == company, "id"].iloc[0]

# ======================================================
# Load Data
# ======================================================

company_info = get_company_details(ticker).iloc[0]

ratio_df = get_ratios(ticker)

pros_df = get_pros_cons(ticker)

revenue_df = get_revenue_profit(ticker)

if ratio_df.empty:
    st.warning("No financial data found.")
    st.stop()

latest = ratio_df.sort_values("year").iloc[-1]

# ======================================================
# Convert Numeric Columns
# ======================================================

numeric_cols = [
    "return_on_equity_pct",
    "debt_to_equity",
    "interest_coverage",
    "asset_turnover",
    "net_profit_margin_pct",
    "operating_profit_margin_pct",
]

for col in numeric_cols:
    if col in latest.index:
        latest[col] = pd.to_numeric(latest[col], errors="coerce")

revenue_df["sales"] = pd.to_numeric(revenue_df["sales"], errors="coerce")

revenue_df["net_profit"] = pd.to_numeric(revenue_df["net_profit"], errors="coerce")

# ======================================================
# Company Information
# ======================================================

st.divider()
st.subheader("🏢 Company Information")

col1, col2 = st.columns(2)

with col1:
    with st.container(border=True):
        st.write("**Company:**", company_info["company_name"])
        st.write("**Website:**", company_info["website"])
        st.write("**Face Value:**", company_info["face_value"])

with col2:
    with st.container(border=True):
        st.write("**Book Value:**", company_info["book_value"])
        st.write("**ROE:**", company_info["roe_percentage"])
        st.write("**ROCE:**", company_info["roce_percentage"])

# ======================================================
# Financial KPIs
# ======================================================

st.divider()
st.subheader("📊 Financial KPIs")

c1, c2, c3, c4, c5, c6 = st.columns(6)

c1.metric("ROE", f"{latest['return_on_equity_pct']:.2f}%")
c2.metric("Debt/Equity", f"{latest['debt_to_equity']:.2f}")
c3.metric("Interest", f"{latest['interest_coverage']:.2f}")
c4.metric("Asset Turnover", f"{latest['asset_turnover']:.2f}")
c5.metric("Net Margin", f"{latest['net_profit_margin_pct']:.2f}%")
c6.metric("OPM", f"{latest['operating_profit_margin_pct']:.2f}%")

# ======================================================
# Revenue & Profit Charts
# ======================================================

st.divider()

left, right = st.columns(2)

# Revenue Chart
fig_revenue = px.line(
    revenue_df, x="year", y="sales", markers=True, title="Revenue Trend"
)

fig_revenue.update_traces(line=dict(width=3), marker=dict(size=8))

fig_revenue.update_layout(
    template="plotly_white", xaxis_title="Financial Year", yaxis_title="Revenue (₹ Cr)"
)

# Net Profit Chart
fig_profit = px.line(
    revenue_df, x="year", y="net_profit", markers=True, title="Net Profit Trend"
)

fig_profit.update_traces(line=dict(width=3), marker=dict(size=8))

fig_profit.update_layout(
    template="plotly_white",
    xaxis_title="Financial Year",
    yaxis_title="Net Profit (₹ Cr)",
)

with left:
    st.plotly_chart(fig_revenue, use_container_width=True)

with right:
    st.plotly_chart(fig_profit, use_container_width=True)

# ======================================================
# Pros & Cons
# ======================================================

st.divider()

pros_col, cons_col = st.columns(2)

with pros_col:
    st.subheader("👍 Pros")

    if pros_df.empty:
        st.info("No Pros Available")

    else:
        for _, row in pros_df.iterrows():

            if pd.notna(row["pros"]):
                st.success(row["pros"])

with cons_col:
    st.subheader("👎 Cons")

    if pros_df.empty:
        st.info("No Cons Available")

    else:
        for _, row in pros_df.iterrows():

            if pd.notna(row["cons"]):
                st.error(row["cons"])

st.caption(
    "📊 Nifty100 Financial Intelligence Dashboard | " "Developed by Skand Kumar Mishra | "
)
