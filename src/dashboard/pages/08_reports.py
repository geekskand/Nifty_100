"""Financial reports dashboard page.

This page generates downloadable company reports.
"""

import sqlite3

import pandas as pd
import plotly.express as px
import streamlit as st

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(page_title="Financial Report", page_icon="📄", layout="wide")

st.title("📄 Company Financial Report")

# ============================================================
# DATABASE CONNECTION
# ============================================================

DB_PATH = "/Users/chitranjansahu/nifty100_project/Database/nifty100.db"

conn = sqlite3.connect(DB_PATH)

# ============================================================
# LOAD COMPANIES
# ============================================================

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

companies["company_name"] = (
    companies["company_name"].str.replace("\n", " ", regex=False).str.strip()
)

# ============================================================
# COMPANY SELECTION
# ============================================================

st.subheader("Select Company")

company = st.selectbox("Choose Company", companies["company_name"])

company_id = companies.loc[companies["company_name"] == company, "id"].iloc[0]

# ============================================================
# YEAR SELECTION
# ============================================================

years = pd.read_sql(
    """
    SELECT DISTINCT year
    FROM financial_ratios
    WHERE company_id=?
    ORDER BY year DESC
    """,
    conn,
    params=[company_id],
)

selected_year = st.selectbox("Financial Year", years["year"])

# ============================================================
# COMPANY PROFILE
# ============================================================

company_info = pd.read_sql(
    """
    SELECT
        company_name,
        website,
        about_company,
        face_value,
        book_value,
        roe_percentage,
        roce_percentage
    FROM companies
    WHERE id=?
    """,
    conn,
    params=[company_id],
)

company_info = company_info.iloc[0]

# ============================================================
# FINANCIAL DATA
# ============================================================

financial = pd.read_sql(
    """
    SELECT *
    FROM financial_ratios
    WHERE company_id=?
    AND year=?
    """,
    conn,
    params=[company_id, selected_year],
)

if financial.empty:
    st.warning("Financial data not available.")
    st.stop()

financial = financial.iloc[0]
# Convert CAGR columns to numbers
financial["revenue_cagr_5yr"] = pd.to_numeric(
    financial["revenue_cagr_5yr"], errors="coerce"
)

financial["pat_cagr_5yr"] = pd.to_numeric(financial["pat_cagr_5yr"], errors="coerce")

financial["eps_cagr_5yr"] = pd.to_numeric(financial["eps_cagr_5yr"], errors="coerce")

# ============================================================
# PROS & CONS
# ============================================================

pros_cons = pd.read_sql(
    """
    SELECT
        pros,
        cons
    FROM prosandcons
    WHERE company_id=?
    """,
    conn,
    params=[company_id],
)

if not pros_cons.empty:
    pros_cons = pros_cons.iloc[0]


# ============================================================
# ANNUAL REPORT
# ============================================================

annual_report = pd.read_sql(
    """
    SELECT
        Annual_Report
    FROM documents
    WHERE company_id=?
    ORDER BY Year DESC
    LIMIT 1
    """,
    conn,
    params=[company_id],
)

# ============================================================
# COMPANY OVERVIEW
# ============================================================

st.divider()

st.header(f"🏢 {company_info['company_name']}")

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("About Company")

    about = company_info["about_company"]

    if pd.notna(about):
        st.write(about)
    else:
        st.info("No description available.")

with col2:
    st.subheader("Company Details")

    website = company_info["website"]

    if pd.notna(website) and str(website).strip():
        st.write(f"🌐 Website: {website}")
    else:
        st.write("🌐 Website: N/A")

    if pd.notna(company_info["book_value"]):
        st.write(f"📘 Book Value: ₹ {company_info['book_value']:.2f}")
    else:
        st.write("📘 Book Value: N/A")

    if pd.notna(company_info["face_value"]):
        st.write(f"💰 Face Value: ₹ {company_info['face_value']:.2f}")
    else:
        st.write("💰 Face Value: N/A")

st.divider()

# ============================================================
# FINANCIAL HIGHLIGHTS
# ============================================================

st.subheader("📊 Financial Highlights")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Revenue",
        f"₹ {financial['sales']:,.2f} Cr" if pd.notna(financial["sales"]) else "N/A",
    )

with col2:
    st.metric(
        "Net Profit",
        (
            f"₹ {financial['net_profit']:,.2f} Cr"
            if pd.notna(financial["net_profit"])
            else "N/A"
        ),
    )

with col3:
    st.metric("EPS", f"{financial['eps']:.2f}" if pd.notna(financial["eps"]) else "N/A")

with col4:
    st.metric(
        "Operating Margin",
        (
            f"{financial['operating_profit_margin_pct']:.2f}%"
            if pd.notna(financial["operating_profit_margin_pct"])
            else "N/A"
        ),
    )

st.divider()

# ============================================================
# PROFITABILITY & VALUATION
# ============================================================

st.subheader("💹 Profitability & Valuation")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "ROE",
        (
            f"{financial['return_on_equity_pct']:.2f}%"
            if pd.notna(financial["return_on_equity_pct"])
            else "N/A"
        ),
    )

with col2:
    st.metric(
        "ROCE",
        (
            f"{financial['return_on_capital_employed_pct']:.2f}%"
            if pd.notna(financial["return_on_capital_employed_pct"])
            else "N/A"
        ),
    )

with col3:
    st.metric(
        "P/E Ratio",
        f"{financial['pe_ratio']:.2f}" if pd.notna(financial["pe_ratio"]) else "N/A",
    )

with col4:
    st.metric(
        "P/B Ratio",
        f"{financial['pb_ratio']:.2f}" if pd.notna(financial["pb_ratio"]) else "N/A",
    )

st.divider()

# ============================================================
# FINANCIAL HEALTH
# ============================================================

st.subheader("🏦 Financial Health")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Debt / Equity",
        (
            f"{financial['debt_to_equity']:.2f}"
            if pd.notna(financial["debt_to_equity"])
            else "N/A"
        ),
    )

with col2:
    st.metric(
        "Interest Coverage",
        (
            f"{financial['interest_coverage']:.2f}"
            if pd.notna(financial["interest_coverage"])
            else "N/A"
        ),
    )

with col3:
    st.metric(
        "Asset Turnover",
        (
            f"{financial['asset_turnover']:.2f}"
            if pd.notna(financial["asset_turnover"])
            else "N/A"
        ),
    )

with col4:
    st.metric(
        "Dividend Yield",
        (
            f"{financial['dividend_yield']:.2f}%"
            if pd.notna(financial["dividend_yield"])
            else "N/A"
        ),
    )

st.divider()

# ============================================================
# HISTORICAL FINANCIAL DATA
# ============================================================

history = pd.read_sql(
    """
    SELECT
        year,
        sales,
        net_profit,
        eps,
        return_on_equity_pct,
        return_on_capital_employed_pct
    FROM financial_ratios
    WHERE company_id=?
    ORDER BY year
    """,
    conn,
    params=[company_id],
)

# ============================================================
# GROWTH ANALYSIS
# ============================================================

st.subheader("📈 Growth Analysis")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Revenue CAGR (5Y)",
        (
            f"{financial['revenue_cagr_5yr']:.2f}%"
            if pd.notna(financial["revenue_cagr_5yr"])
            else "N/A"
        ),
    )

with col2:
    st.metric(
        "PAT CAGR (5Y)",
        (
            f"{financial['pat_cagr_5yr']:.2f}%"
            if pd.notna(financial["pat_cagr_5yr"])
            else "N/A"
        ),
    )

with col3:
    st.metric(
        "EPS CAGR (5Y)",
        (
            f"{financial['eps_cagr_5yr']:.2f}%"
            if pd.notna(financial["eps_cagr_5yr"])
            else "N/A"
        ),
    )

st.divider()


# ============================================================
# REVENUE & PROFIT TREND
# ============================================================

st.subheader("📊 Revenue and Net Profit Trend")

col1, col2 = st.columns(2)

with col1:

    fig = px.line(history, x="year", y="sales", markers=True, title="Revenue Trend")

    fig.update_layout(
        template="plotly_white", xaxis_title="Year", yaxis_title="Revenue (₹ Cr)"
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.line(
        history, x="year", y="net_profit", markers=True, title="Net Profit Trend"
    )

    fig.update_layout(
        template="plotly_white", xaxis_title="Year", yaxis_title="Net Profit (₹ Cr)"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ============================================================
# EPS & ROE TREND
# ============================================================

st.subheader("📉 EPS and ROE Trend")

col1, col2 = st.columns(2)

with col1:

    fig = px.line(history, x="year", y="eps", markers=True, title="EPS Trend")

    fig.update_layout(template="plotly_white", xaxis_title="Year", yaxis_title="EPS")

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.line(
        history, x="year", y="return_on_equity_pct", markers=True, title="ROE Trend"
    )

    fig.update_layout(
        template="plotly_white", xaxis_title="Year", yaxis_title="ROE (%)"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()


# ============================================================
# PROS & CONS
# ============================================================

st.subheader("✅ Pros & ❌ Cons")

col1, col2 = st.columns(2)

with col1:
    st.subheader("✅ Strengths")

    if not pros_cons.empty:
        pros = pros_cons.iloc[0]["pros"]

        if pd.notna(pros):
            for item in str(pros).split("\n"):
                if item.strip():
                    st.success(item.strip())
        else:
            st.info("No strengths available.")
    else:
        st.info("No strengths available.")

with col2:
    st.subheader("❌ Weaknesses")

    if not pros_cons.empty:
        cons = pros_cons.iloc[0]["cons"]

        if pd.notna(cons):
            for item in str(cons).split("\n"):
                if item.strip():
                    st.error(item.strip())
        else:
            st.info("No weaknesses available.")
    else:
        st.info("No weaknesses available.")

st.divider()

# ============================================================
# ANNUAL REPORT
# ============================================================

st.subheader("📄 Latest Annual Report")

if not annual_report.empty:

    report_link = annual_report.iloc[0]["Annual_Report"]

    if pd.notna(report_link) and str(report_link).strip():

        st.markdown(f"[📄 Open Latest Annual Report]({report_link})")

    else:
        st.info("Annual report link not available.")

else:
    st.info("Annual report not found.")

st.divider()

# ============================================================
# HISTORICAL FINANCIAL SUMMARY
# ============================================================

st.subheader("📋 Historical Financial Summary")

history_table = history.copy()

history_table = history_table.rename(
    columns={
        "year": "Year",
        "sales": "Revenue",
        "net_profit": "Net Profit",
        "eps": "EPS",
        "return_on_equity_pct": "ROE (%)",
        "return_on_capital_employed_pct": "ROCE (%)",
    }
)

numeric_cols = history_table.select_dtypes(include="number").columns
history_table[numeric_cols] = history_table[numeric_cols].round(2)

st.dataframe(history_table, use_container_width=True, hide_index=True)

st.divider()


# ============================================================
# DOWNLOAD REPORT
# ============================================================

csv = history_table.to_csv(index=False)

st.download_button(
    label="📥 Download Financial Report (CSV)",
    data=csv,
    file_name=f"{company}_financial_report.csv",
    mime="text/csv",
)

# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "📊 Nifty100 Financial Intelligence Dashboard | "
    "Company Financial Report | "
    "Powered by Streamlit • SQLite • Plotly"
)
st.caption(
    "📊 Nifty100 Financial Intelligence Dashboard | " "Developed by Skand Kumar Mishra | "
)

conn.close()


st.divider()
