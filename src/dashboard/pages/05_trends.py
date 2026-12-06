"""Financial trends dashboard page.

This page visualizes historical financial trends and ratios.
"""

import sqlite3

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(page_title="Trend Analysis", page_icon="📈", layout="wide")

st.title("📈 Trend Analysis")

# =====================================================
# DATABASE
# =====================================================

conn = sqlite3.connect("/Users/chitranjansahu/nifty100_project/Database/nifty100.db")

# =====================================================
# LOAD COMPANIES
# =====================================================

companies = pd.read_sql(
    """
    SELECT
        id,
        company_name
    FROM companies
    ORDER BY company_name
    """,
    conn,
)

# Clean company names
companies["company_name"] = (
    companies["company_name"].str.replace("\n", " ", regex=False).str.strip()
)

# =====================================================
# COMPANY SELECTION
# =====================================================

company = st.selectbox("Select Company", companies["company_name"])

company_id = companies.loc[companies["company_name"] == company, "id"].iloc[0]

# =====================================================
# KPI LIST
# =====================================================

metric_map = {
    "Revenue": "sales",
    "Net Profit": "net_profit",
    "Operating Profit": "operating_profit",
    "EPS": "earnings_per_share",
    "OPM (%)": "operating_profit_margin_pct",
    "NPM (%)": "net_profit_margin_pct",
    "Debt to Equity": "debt_to_equity",
    "Asset Turnover": "asset_turnover",
    "Interest Coverage": "interest_coverage",
    "Dividend Yield": "dividend_yield",
    "PE Ratio": "pe_ratio",
    "PB Ratio": "pb_ratio",
    "Free Cash Flow": "free_cash_flow_cr",
}

selected_metrics = st.multiselect(
    "Select up to 3 KPIs", list(metric_map.keys()), default=["Revenue"]
)

if len(selected_metrics) > 3:
    st.error("You can not select a maximum of 3 KPIs.")
    st.stop()

# =====================================================
# LOAD DATA
# =====================================================

query = """
SELECT
    year,
    sales,
    net_profit,
    operating_profit,
    earnings_per_share,
    operating_profit_margin_pct,
    net_profit_margin_pct,
    return_on_equity_pct,
    return_on_capital_employed_pct,
    debt_to_equity,
    asset_turnover,
    interest_coverage,
    dividend_yield,
    pe_ratio,
    pb_ratio,
    free_cash_flow_cr
FROM financial_ratios
WHERE company_id=?
ORDER BY CAST(year AS INTEGER)
"""

df = pd.read_sql(query, conn, params=[company_id])

if df.empty:
    st.warning("No financial data available.")
    st.stop()


latest = df.iloc[-1]

st.subheader("Latest Financial Ratios")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "ROE",
    (
        f"{latest['return_on_equity_pct']:.2f}%"
        if pd.notna(latest["return_on_equity_pct"])
        else "N/A"
    ),
)

col2.metric(
    "ROCE",
    (
        f"{latest['return_on_capital_employed_pct']:.2f}%"
        if pd.notna(latest["return_on_capital_employed_pct"])
        else "N/A"
    ),
)

col3.metric(
    "P/E", f"{latest['pe_ratio']:.2f}" if pd.notna(latest["pe_ratio"]) else "N/A"
)

col4.metric(
    "P/B", f"{latest['pb_ratio']:.2f}" if pd.notna(latest["pb_ratio"]) else "N/A"
)
col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Debt/Equity",
    f"{latest['debt_to_equity']:.2f}" if pd.notna(latest["debt_to_equity"]) else "N/A",
)

col2.metric(
    "Interest Coverage",
    (
        f"{latest['interest_coverage']:.2f}"
        if pd.notna(latest["interest_coverage"])
        else "N/A"
    ),
)

col3.metric(
    "Dividend Yield",
    f"{latest['dividend_yield']:.2f}%" if pd.notna(latest["dividend_yield"]) else "N/A",
)

col4.metric(
    "Asset Turnover",
    f"{latest['asset_turnover']:.2f}" if pd.notna(latest["asset_turnover"]) else "N/A",
)
# =====================================================
# CHART
# =====================================================

fig = make_subplots(specs=[[{"secondary_y": True}]])

percentage_metrics = ["OPM (%)", "NPM (%)", "Dividend Yield"]

for metric in selected_metrics:

    column = metric_map[metric]

    # -----------------------------
    # Add Line
    # -----------------------------
    fig.add_trace(
        go.Scatter(
            x=df["year"],
            y=df[column],
            line=dict(width=3),
            marker=dict(size=8),
            mode="lines+markers",
            name=metric,
        ),
        secondary_y=(metric in percentage_metrics),
    )

    # -----------------------------
    # YoY Calculation
    # -----------------------------
    yoy = df[column].pct_change() * 100

    for x, y, p in zip(df["year"], df[column], yoy):

        if pd.notna(p):

            fig.add_annotation(
                x=x,
                y=y,
                text=f"{p:.1f}%",
                showarrow=False,
                yshift=15,
                font=dict(size=10),
            )

# =====================================================
# CHART LAYOUT
# =====================================================

fig.update_layout(
    title=f"{company} Financial Trend Analysis",
    template="plotly_white",
    hovermode="x unified",
    height=650,
    legend=dict(orientation="h", y=1.08),
    xaxis_title="Financial Year",
)

fig.update_yaxes(title_text="Financial Values", secondary_y=False)

fig.update_yaxes(title_text="Percentage (%)", secondary_y=True)

st.plotly_chart(fig, use_container_width=True)


# =====================================================
# DATA TABLE
# =====================================================

st.subheader("Historical Financial Data")

cols = ["year"]

for metric in selected_metrics:
    cols.append(metric_map[metric])

# Create a copy of the selected data
table = df[cols].copy()

# Round all numeric columns
for c in table.columns:
    if c != "year":
        table[c] = table[c].round(2)

st.dataframe(table, use_container_width=True)
st.caption(
    "📊 Nifty100 Financial Intelligence Dashboard | " "Developed by Skand Kumar Mishra | "
)

conn.close()
