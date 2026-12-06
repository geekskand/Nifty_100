"""Sector analysis dashboard page.

This page presents sector-wise financial comparisons and insights.
"""

import sqlite3

import pandas as pd
import plotly.express as px
import streamlit as st

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(page_title="Sector Analysis", page_icon="📊", layout="wide")

st.title("📊 Sector Analysis Dashboard")

# ============================================================
# DATABASE CONNECTION
# ============================================================

conn = sqlite3.connect("/Users/chitranjansahu/nifty100_project/Database/nifty100.db")

# ============================================================
# LOAD SECTOR DATA
# ============================================================

query = """
SELECT

    s.broad_sector,
    s.sub_sector,

    c.company_name,

    f.company_id,
    f.year,

    f.sales,
    f.net_profit,

    f.return_on_equity_pct,
    f.return_on_capital_employed_pct,

    f.pe_ratio,
    f.pb_ratio,

    f.dividend_yield,

    f.debt_to_equity,

    f.asset_turnover,

    f.interest_coverage

FROM financial_ratios f

JOIN companies c
ON f.company_id = c.id

JOIN sectors s
ON f.company_id = s.company_id

WHERE f.year='2024-03'

ORDER BY
s.broad_sector,
c.company_name
"""

df = pd.read_sql(query, conn)

# ============================================================
# CHECK DATA
# ============================================================

if df.empty:

    st.warning("No data found.")
    st.stop()

# ============================================================
# SECTOR SELECTION
# ============================================================

with st.container(border=True):

    st.markdown("### Sector Selection")

    sector = st.selectbox("Select Sector", sorted(df["broad_sector"].unique()))

sector_df = df[df["broad_sector"] == sector]
# ============================================================
# KPI CALCULATIONS
# ============================================================

total_companies = sector_df["company_name"].nunique()

avg_roe = sector_df["return_on_equity_pct"].mean()

avg_roce = sector_df["return_on_capital_employed_pct"].mean()

avg_pe = sector_df["pe_ratio"].mean()

avg_pb = sector_df["pb_ratio"].mean()

avg_dividend = sector_df["dividend_yield"].mean()

# ============================================================
# KPI CARDS
# ============================================================

st.markdown("## 📌 Sector Summary")

col1, col2, col3 = st.columns(3)

col1.metric("Total Companies", total_companies)

col2.metric("Average ROE", f"{avg_roe:.2f}%")

col3.metric("Average ROCE", f"{avg_roce:.2f}%")

col4, col5, col6 = st.columns(3)

col4.metric("Average P/E", f"{avg_pe:.2f}")

col5.metric("Average P/B", f"{avg_pb:.2f}")

col6.metric("Dividend Yield", f"{avg_dividend:.2f}%")

st.divider()


# ============================================================
# REVENUE COMPARISON
# ============================================================

st.subheader("📈 Revenue Comparison")

revenue_df = sector_df.sort_values(by="sales", ascending=False)

fig = px.bar(
    revenue_df,
    x="company_name",
    y="sales",
    color="sales",
    text="sales",
    title=f"{sector} Companies by Revenue",
)

fig.update_layout(
    xaxis_title="Company",
    yaxis_title="Revenue (₹ Cr)",
    xaxis_tickangle=-45,
    height=500,
    template="plotly_white",
    coloraxis_showscale=False,
)

fig.update_traces(textposition="outside")

st.plotly_chart(fig, use_container_width=True)
# ============================================================
# NET PROFIT COMPARISON
# ============================================================

st.subheader("💰 Net Profit Comparison")

profit_df = sector_df.sort_values(by="net_profit", ascending=False)

fig = px.bar(
    profit_df,
    x="company_name",
    y="net_profit",
    color="net_profit",
    text="net_profit",
    title=f"{sector} Companies by Net Profit",
)

fig.update_layout(
    xaxis_title="Company",
    yaxis_title="Net Profit (₹ Cr)",
    xaxis_tickangle=-45,
    height=500,
    template="plotly_white",
    coloraxis_showscale=False,
)

fig.update_traces(textposition="outside")

st.plotly_chart(fig, use_container_width=True)


# ============================================================
# ROE COMPARISON
# ============================================================

st.subheader("📊 Return on Equity (ROE) Comparison")

roe_df = sector_df.sort_values(by="return_on_equity_pct", ascending=False)

fig = px.bar(
    roe_df,
    x="company_name",
    y="return_on_equity_pct",
    color="return_on_equity_pct",
    text="return_on_equity_pct",
    title=f"{sector} - ROE Comparison",
)

fig.update_layout(
    template="plotly_white",
    height=500,
    xaxis_title="Company",
    yaxis_title="ROE (%)",
    xaxis_tickangle=-45,
    coloraxis_showscale=False,
)

fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside")

st.plotly_chart(fig, use_container_width=True)


# ============================================================
# ROCE COMPARISON
# ============================================================

st.subheader("📊 Return on Capital Employed (ROCE) Comparison")

roce_df = sector_df.sort_values(by="return_on_capital_employed_pct", ascending=False)

fig = px.bar(
    roce_df,
    x="company_name",
    y="return_on_capital_employed_pct",
    color="return_on_capital_employed_pct",
    text="return_on_capital_employed_pct",
    title=f"{sector} - ROCE Comparison",
)

fig.update_layout(
    template="plotly_white",
    height=500,
    xaxis_title="Company",
    yaxis_title="ROCE (%)",
    xaxis_tickangle=-45,
    coloraxis_showscale=False,
)

fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside")

st.plotly_chart(fig, use_container_width=True)

st.divider()

# ============================================================
# TOP PERFORMERS
# ============================================================

st.subheader("🏆 Top Performers in Sector")

highest_revenue = sector_df.loc[sector_df["sales"].idxmax()]

highest_profit = sector_df.loc[sector_df["net_profit"].idxmax()]

highest_roe = sector_df.loc[sector_df["return_on_equity_pct"].idxmax()]

highest_roce = sector_df.loc[sector_df["return_on_capital_employed_pct"].idxmax()]

highest_dividend = sector_df.loc[sector_df["dividend_yield"].idxmax()]

col1, col2 = st.columns(2)

with col1:

    st.success("💰 Highest Revenue")

    st.write(f"**Company :** {highest_revenue['company_name']}")
    st.write(f"Revenue : ₹ {highest_revenue['sales']:,.0f} Cr")

    st.success("📈 Highest ROE")

    st.write(f"**Company :** {highest_roe['company_name']}")
    st.write(f"ROE : {highest_roe['return_on_equity_pct']:.2f}%")

    st.success("💵 Highest Dividend Yield")

    st.write(f"**Company :** {highest_dividend['company_name']}")
    st.write(f"Dividend Yield : {highest_dividend['dividend_yield']:.2f}%")

with col2:

    st.success("🏦 Highest Net Profit")

    st.write(f"**Company :** {highest_profit['company_name']}")
    st.write(f"Net Profit : ₹ {highest_profit['net_profit']:,.0f} Cr")

    st.success("📊 Highest ROCE")

    st.write(f"**Company :** {highest_roce['company_name']}")
    st.write(f"ROCE : {highest_roce['return_on_capital_employed_pct']:.2f}%")


# ============================================================
# COMPANY PERFORMANCE TABLE
# ============================================================

st.divider()

st.subheader("📋 Company Performance Table")

table = sector_df[
    [
        "company_name",
        "sales",
        "net_profit",
        "return_on_equity_pct",
        "return_on_capital_employed_pct",
        "pe_ratio",
        "pb_ratio",
        "dividend_yield",
        "debt_to_equity",
        "asset_turnover",
    ]
].copy()

table.columns = [
    "Company",
    "Revenue",
    "Net Profit",
    "ROE (%)",
    "ROCE (%)",
    "P/E",
    "P/B",
    "Dividend Yield (%)",
    "Debt/Equity",
    "Asset Turnover",
]

numeric_cols = table.select_dtypes(include="number").columns
table[numeric_cols] = table[numeric_cols].round(2)

st.dataframe(table, use_container_width=True, hide_index=True)

# ============================================================
# ROE vs PE SCATTER PLOT
# ============================================================

st.divider()

st.subheader("📊 ROE vs P/E Analysis")

scatter_df = sector_df.dropna(subset=["return_on_equity_pct", "pe_ratio"])

fig = px.scatter(
    scatter_df,
    x="pe_ratio",
    y="return_on_equity_pct",
    size="sales",
    color="company_name",
    hover_name="company_name",
    title=f"{sector} : ROE vs P/E",
)

fig.update_layout(
    template="plotly_white", height=600, xaxis_title="P/E Ratio", yaxis_title="ROE (%)"
)

st.plotly_chart(fig, use_container_width=True)


# ============================================================
# TOP 5 COMPANIES
# ============================================================

st.divider()

st.subheader("🏅 Top 5 Companies by ROE")

top5 = sector_df.sort_values(by="return_on_equity_pct", ascending=False).head(5)

top5 = top5[
    [
        "company_name",
        "return_on_equity_pct",
        "return_on_capital_employed_pct",
        "sales",
        "net_profit",
    ]
]

top5.columns = ["Company", "ROE (%)", "ROCE (%)", "Revenue", "Net Profit"]

st.dataframe(top5, use_container_width=True, hide_index=True)
# ============================================================
# DOWNLOAD DATA
# ============================================================

csv = table.to_csv(index=False)

st.download_button(
    label="📥 Download Sector Data (CSV)",
    data=csv,
    file_name=f"{sector}_analysis.csv",
    mime="text/csv",
)

# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "Nifty100 Financial Intelligence Dashboard | Sector Analysis | "
    "Developed using Streamlit, Plotly and SQLite"
)
st.caption(
    "📊 Nifty100 Financial Intelligence Dashboard | " "Developed by Skand Kumar Mishra | "
)
conn.close()
