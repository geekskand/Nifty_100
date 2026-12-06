import streamlit as st
import pandas as pd
import plotly.express as px

from utils.db import (
    get_available_years,
    get_peer_groups,
    get_peer_comparison
)

st.set_page_config(
    page_title="Peer Comparison",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Peer Comparison")

st.markdown("""
Compare companies within the same peer group using
financial ratios and performance metrics.
""")
st.sidebar.header("Filters")

years = get_available_years()

selected_year = st.sidebar.selectbox(
    "Financial Year",
    years,
    index=len(years) - 1
)
peer_groups = get_peer_groups()

selected_group = st.sidebar.selectbox(
    "Peer Group",
    peer_groups["peer_group_name"]
)

df = get_peer_comparison(
    selected_group,
    selected_year
)

# Debug output
if df.empty:
    st.warning("No data available.")
    st.stop()

st.subheader(f"Peer Group: {selected_group}")


# Benchmark Company
benchmark = df[df["is_benchmark"] == 1]

if not benchmark.empty:
    st.success(
        f"🏆 Benchmark Company: {benchmark.iloc[0]['company_name']}"
    )

# KPI Cards
col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Companies",
    len(df)
)

col2.metric(
    "Average ROE",
    f"{df['return_on_equity_pct'].fillna(0).mean():.2f}%"
)

col3.metric(
    "Average OPM",
    f"{df['operating_profit_margin_pct'].fillna(0).mean():.2f}%"
)

col4.metric(
    "Average P/E",
    f"{df['pe_ratio'].fillna(0).mean():.2f}"
)
display_df = df.copy()
display_df.rename(columns={
    "company_name": "Company",
    "return_on_equity_pct": "ROE %",
    "operating_profit_margin_pct": "OPM %",
    "debt_to_equity": "Debt/Equity",
    "pe_ratio": "P/E",
    "pb_ratio": "P/B",
    "revenue_cagr_5yr": "Revenue CAGR (5Y)",
    "pat_cagr_5yr": "PAT CAGR (5Y)",
    "interest_coverage": "Interest Coverage",
    "composite_quality_score": "Quality Score",
    "is_benchmark": "Benchmark",
    "year":"Financial Year"
}, inplace=True)

display_df = display_df[
    [
        "Company",
        "Financial Year",
        "ROE %",
        "OPM %",
        "Debt/Equity",
        "P/E",
        "P/B",
        "Revenue CAGR (5Y)",
        "PAT CAGR (5Y)",
        "Interest Coverage",
        "Quality Score"
    ]
]
numeric_cols = [
    "ROE %",
    "OPM %",
    "Debt/Equity",
    "P/E",
    "P/B",
    "Revenue CAGR (5Y)",
    "PAT CAGR (5Y)",
    "Interest Coverage"
]

for col in numeric_cols:
    display_df[col] = pd.to_numeric(
        display_df[col],
        errors="coerce"
    ).round(2)

display_df = display_df.sort_values(
    by="Quality Score",
    ascending=False
)

display_df = display_df.fillna("-")
# Highlight benchmark company
if not benchmark.empty:
    display_df.loc[
        display_df["Company"] == benchmark.iloc[0]["company_name"],
        "Company"
    ] = "⭐ " + benchmark.iloc[0]["company_name"]

# ==========================================
# Peer Comparison Table
# ==========================================

st.markdown("## 📋 Peer Comparison Table")

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True
)

# ==========================================
# Interactive Charts
# ==========================================

st.markdown("---")
st.subheader("📊 Interactive Comparison Charts")

tab1, tab2, tab3 = st.tabs([
    "📈 ROE",
    "📊 P/E",
    "📈 Revenue CAGR"
])

# ---------------- ROE ----------------
roe_df = display_df.copy()
roe_df = roe_df[roe_df["ROE %"] != "-"]
roe_df = roe_df.sort_values(by="ROE %", ascending=False)

fig_roe = px.bar(
    roe_df,
    x="ROE %",
    y="Company",
    orientation="h",
    title="Return on Equity Comparison",
    text="ROE %"
)

fig_roe.update_layout(height=450)

with tab1:
    st.plotly_chart(fig_roe, use_container_width=True)

# ---------------- P/E ----------------
pe_df = display_df.copy()
pe_df = pe_df[pe_df["P/E"] != "-"]
pe_df = pe_df.sort_values(by="P/E", ascending=False)

fig_pe = px.bar(
    pe_df,
    x="P/E",
    y="Company",
    orientation="h",
    title="P/E Ratio Comparison",
    text="P/E"
)

fig_pe.update_layout(height=450)

with tab2:
    st.plotly_chart(fig_pe, use_container_width=True)

# ---------------- Revenue CAGR ----------------
rev_df = display_df.copy()
rev_df = rev_df[rev_df["Revenue CAGR (5Y)"] != "-"]
rev_df = rev_df.sort_values(
    by="Revenue CAGR (5Y)",
    ascending=False
)

fig_rev = px.bar(
    rev_df,
    x="Revenue CAGR (5Y)",
    y="Company",
    orientation="h",
    title="Revenue CAGR (5Y)",
    text="Revenue CAGR (5Y)"
)

fig_rev.update_layout(height=450)

with tab3:
    st.plotly_chart(fig_rev, use_container_width=True)

st.caption(
    "Financial ratios are calculated using annual reports and the latest available financial year."
)

st.caption(
    "📊 Nifty100 Financial Intelligence Dashboard | "
    "Developed by Chitranjan Sahu | "
)