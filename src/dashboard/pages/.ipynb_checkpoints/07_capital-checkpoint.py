import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Market Capitalization Analysis",
    page_icon="💹",
    layout="wide"
)

st.title("💹 Market Capitalization Dashboard")

# ============================================================
# DATABASE CONNECTION
# ============================================================

conn = sqlite3.connect(
    "/Users/chitranjansahu/nifty100_project/Database/nifty100.db"
)

# ============================================================
# LOAD DATA
# ============================================================

query = """
SELECT

    c.company_name,

    m.company_id,
    m.year,

    m.market_cap_crore,
    m.enterprise_value_crore,

    m.pe_ratio,
    m.pb_ratio,
    m.ev_ebitda,
    m.dividend_yield_pct

FROM market_cap m

JOIN companies c
ON m.company_id = c.id

ORDER BY
m.year,
m.market_cap_crore DESC
"""

df = pd.read_sql(query, conn)

if df.empty:
    st.error("No Market Capitalization data found.")
    st.stop()

# ============================================================
# YEAR FILTER
# ============================================================

st.subheader("📅 Select Financial Year")

years = sorted(df["year"].unique(), reverse=True)

selected_year = st.selectbox(
    "Choose Year",
    years
)

market_df = df[df["year"] == selected_year]

# ============================================================
# KPI CARDS
# ============================================================

total_companies = market_df["company_name"].nunique()

total_market_cap = market_df["market_cap_crore"].sum()

avg_market_cap = market_df["market_cap_crore"].mean()

avg_ev = market_df["enterprise_value_crore"].mean()

col1, col2 = st.columns(2)

with col1:

    st.metric(
        "Total Companies",
        total_companies
    )

    st.metric(
        "Average Market Cap",
        f"₹ {avg_market_cap:,.2f} Cr"
    )

with col2:

    st.metric(
        "Total Market Cap",
        f"₹ {total_market_cap:,.2f} Cr"
    )

    st.metric(
        "Average Enterprise Value",
        f"₹ {avg_ev:,.2f} Cr"
    )

st.divider()

# ============================================================
# MARKET CAP COMPARISON
# ============================================================

st.subheader("📊 Market Capitalization Comparison")

market_sorted = market_df.sort_values(
    by="market_cap_crore",
    ascending=False
)

fig = px.bar(
    market_sorted,
    x="company_name",
    y="market_cap_crore",
    color="market_cap_crore",
    text="market_cap_crore",
    title=f"Market Capitalization ({selected_year})"
)

fig.update_layout(
    template="plotly_white",
    height=550,
    xaxis_title="Company",
    yaxis_title="Market Cap (₹ Cr)",
    xaxis_tickangle=-45,
    coloraxis_showscale=False
)

fig.update_traces(
    textposition="outside"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ============================================================
# ENTERPRISE VALUE COMPARISON
# ============================================================

st.subheader("🏢 Enterprise Value Comparison")

ev_df = market_df.sort_values(
    by="enterprise_value_crore",
    ascending=False
)

fig = px.bar(
    ev_df,
    x="company_name",
    y="enterprise_value_crore",
    color="enterprise_value_crore",
    text="enterprise_value_crore",
    title=f"Enterprise Value ({selected_year})"
)

fig.update_layout(
    template="plotly_white",
    height=550,
    xaxis_title="Company",
    yaxis_title="Enterprise Value (₹ Cr)",
    xaxis_tickangle=-45,
    coloraxis_showscale=False
)

fig.update_traces(
    textposition="outside"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()


# ============================================================
# PE RATIO COMPARISON
# ============================================================

st.subheader("📊 P/E Ratio Comparison")

pe_df = market_df.sort_values(
    by="pe_ratio",
    ascending=False
)

fig = px.bar(
    pe_df,
    x="company_name",
    y="pe_ratio",
    color="pe_ratio",
    text="pe_ratio",
    title=f"P/E Ratio Comparison ({selected_year})"
)

fig.update_layout(
    template="plotly_white",
    height=550,
    xaxis_title="Company",
    yaxis_title="P/E Ratio",
    xaxis_tickangle=-45,
    coloraxis_showscale=False
)

fig.update_traces(
    texttemplate="%{text:.2f}",
    textposition="outside"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ============================================================
# PB RATIO COMPARISON
# ============================================================

st.subheader("📈 P/B Ratio Comparison")

pb_df = market_df.sort_values(
    by="pb_ratio",
    ascending=False
)

fig = px.bar(
    pb_df,
    x="company_name",
    y="pb_ratio",
    color="pb_ratio",
    text="pb_ratio",
    title=f"P/B Ratio Comparison ({selected_year})"
)

fig.update_layout(
    template="plotly_white",
    height=550,
    xaxis_title="Company",
    yaxis_title="P/B Ratio",
    xaxis_tickangle=-45,
    coloraxis_showscale=False
)

fig.update_traces(
    texttemplate="%{text:.2f}",
    textposition="outside"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()


# ============================================================
# EV / EBITDA COMPARISON
# ============================================================

st.subheader("💼 EV / EBITDA Comparison")

ev_ebitda_df = market_df.sort_values(
    by="ev_ebitda",
    ascending=False
)

fig = px.bar(
    ev_ebitda_df,
    x="company_name",
    y="ev_ebitda",
    color="ev_ebitda",
    text="ev_ebitda",
    title=f"EV / EBITDA Comparison ({selected_year})"
)

fig.update_layout(
    template="plotly_white",
    height=550,
    xaxis_title="Company",
    yaxis_title="EV / EBITDA",
    xaxis_tickangle=-45,
    coloraxis_showscale=False
)

fig.update_traces(
    texttemplate="%{text:.2f}",
    textposition="outside"
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# ============================================================
# DIVIDEND YIELD COMPARISON
# ============================================================

st.subheader("💰 Dividend Yield Comparison")

dividend_df = market_df.sort_values(
    by="dividend_yield_pct",
    ascending=False
)

fig = px.bar(
    dividend_df,
    x="company_name",
    y="dividend_yield_pct",
    color="dividend_yield_pct",
    text="dividend_yield_pct",
    title=f"Dividend Yield Comparison ({selected_year})"
)

fig.update_layout(
    template="plotly_white",
    height=550,
    xaxis_title="Company",
    yaxis_title="Dividend Yield (%)",
    xaxis_tickangle=-45,
    coloraxis_showscale=False
)

fig.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()

# ============================================================
# TOP 10 COMPANIES
# ============================================================

st.subheader("🏆 Top 10 Companies by Market Capitalization")

top10 = market_df.sort_values(
    by="market_cap_crore",
    ascending=False
).head(10)

top10_display = top10[
    [
        "company_name",
        "market_cap_crore",
        "enterprise_value_crore",
        "pe_ratio",
        "pb_ratio",
        "ev_ebitda",
        "dividend_yield_pct"
    ]
].copy()

top10_display.columns = [
    "Company",
    "Market Cap (₹ Cr)",
    "Enterprise Value (₹ Cr)",
    "P/E",
    "P/B",
    "EV/EBITDA",
    "Dividend Yield (%)"
]

numeric_cols = top10_display.select_dtypes(include="number").columns
top10_display[numeric_cols] = top10_display[numeric_cols].round(2)

st.dataframe(
    top10_display,
    use_container_width=True,
    hide_index=True
)

st.divider()

# ============================================================
# MARKET CAP VS PE
# ============================================================

st.subheader("📈 Market Cap vs P/E Analysis")

scatter_df = market_df.dropna(
    subset=[
        "market_cap_crore",
        "pe_ratio"
    ]
)

fig = px.scatter(
    scatter_df,
    x="market_cap_crore",
    y="pe_ratio",
    size="enterprise_value_crore",
    color="company_name",
    hover_name="company_name",
    title=f"Market Capitalization vs P/E ({selected_year})"
)

fig.update_layout(
    template="plotly_white",
    height=650,
    xaxis_title="Market Capitalization (₹ Cr)",
    yaxis_title="P/E Ratio"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()


# ============================================================
# MARKET CAP TABLE
# ============================================================

st.subheader("📋 Market Capitalization Details")

table = market_df[
    [
        "company_name",
        "market_cap_crore",
        "enterprise_value_crore",
        "pe_ratio",
        "pb_ratio",
        "ev_ebitda",
        "dividend_yield_pct"
    ]
].copy()

table.columns = [
    "Company",
    "Market Cap",
    "Enterprise Value",
    "P/E",
    "P/B",
    "EV/EBITDA",
    "Dividend Yield (%)"
]

numeric_cols = table.select_dtypes(include="number").columns
table[numeric_cols] = table[numeric_cols].round(2)

st.dataframe(
    table,
    use_container_width=True,
    hide_index=True
)

# ============================================================
# DOWNLOAD DATA
# ============================================================

csv = table.to_csv(index=False)

st.download_button(
    label="📥 Download Market Cap Data",
    data=csv,
    file_name=f"market_cap_{selected_year}.csv",
    mime="text/csv"
)

# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "📊 Nifty100 Financial Intelligence Dashboard | "
    "Market Capitalization Analysis | "
    "Developed using Streamlit • Plotly • SQLite"
)
st.caption(
    "📊 Nifty100 Financial Intelligence Dashboard | "
    "Developed by Chitranjan Sahu | "
)

conn.close()