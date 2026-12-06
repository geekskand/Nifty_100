"""Stock screener dashboard page.

This page allows users to filter companies using financial metrics.
"""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st
from utils.db import get_available_years, get_screener_data

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

st.set_page_config(page_title="Stock Screener", layout="wide")

st.title("🔍 Stock Screener")

# =====================================
# Sidebar
# =====================================

st.sidebar.header("📊 Screener Filters")

# =====================================
# Initialize Session State
# =====================================

defaults = {
    "roe": 15.0,
    "de": 1.0,
    "fcf": 0.0,
    "rev_cagr": 10.0,
    "pat_cagr": 10.0,
    "opm": 15.0,
    "pe": 30.0,
    "pb": 5.0,
    "dividend": 0.0,
    "icr": 2.0,
}

for key, value in defaults.items():
    st.session_state.setdefault(key, value)

# =====================================
# Preset Buttons
# =====================================

st.sidebar.subheader("🎯 Presets")

col1, col2 = st.sidebar.columns(2)

with col1:

    if col1.button("⭐ Quality", use_container_width=True):
        st.session_state.update(
            {
                "roe": 20.0,
                "de": 0.5,
                "fcf": 0.0,
                "rev_cagr": 10.0,
                "pat_cagr": 10.0,
                "opm": 20.0,
                "pe": 100.0,
                "pb": 20.0,
                "dividend": 0.0,
                "icr": 3.0,
            }
        )
        st.rerun()

    if col1.button("🚀 Growth", use_container_width=True):
        st.session_state.update(
            {
                "roe": 15.0,
                "de": 2.0,
                "fcf": 0.0,
                "rev_cagr": 15.0,
                "pat_cagr": 15.0,
                "opm": 15.0,
                "pe": 100.0,
                "pb": 20.0,
                "dividend": 0.0,
                "icr": 2.0,
            }
        )
        st.rerun()

    if col1.button("🟢 Debt-Free", use_container_width=True):
        st.session_state.update(
            {
                "roe": 10.0,
                "de": 0.0,
                "fcf": 0.0,
                "rev_cagr": 0.0,
                "pat_cagr": 0.0,
                "opm": 10.0,
                "pe": 100.0,
                "pb": 20.0,
                "dividend": 0.0,
                "icr": 2.0,
            }
        )
        st.rerun()

with col2:

    if col2.button("💰 Value", use_container_width=True):
        st.session_state.update(
            {
                "roe": 10.0,
                "de": 2.0,
                "fcf": 0.0,
                "rev_cagr": 0.0,
                "pat_cagr": 0.0,
                "opm": 10.0,
                "pe": 20.0,
                "pb": 3.0,
                "dividend": 1.5,
                "icr": 2.0,
            }
        )
        st.rerun()

    if col2.button("💵 Dividend", use_container_width=True):
        st.session_state.update(
            {
                "roe": 10.0,
                "de": 2.0,
                "fcf": 0.0,
                "rev_cagr": 0.0,
                "pat_cagr": 0.0,
                "opm": 10.0,
                "pe": 100.0,
                "pb": 20.0,
                "dividend": 2.0,
                "icr": 2.0,
            }
        )
        st.rerun()

    if col2.button("🔄 Turnaround", use_container_width=True):
        st.session_state.update(
            {
                "roe": 5.0,
                "de": 3.0,
                "fcf": 0.0,
                "rev_cagr": 5.0,
                "pat_cagr": 5.0,
                "opm": 5.0,
                "pe": 100.0,
                "pb": 20.0,
                "dividend": 0.0,
                "icr": 1.0,
            }
        )
        st.rerun()

# =====================================
# Financial Year
# =====================================

years = get_available_years()

year = st.sidebar.selectbox("Financial Year", years, index=len(years) - 1)

# =====================================
# Load Data
# =====================================

df = get_screener_data(year)

if df.empty:
    st.warning("No data available.")
    st.stop()

numeric_cols = [
    "return_on_equity_pct",
    "debt_to_equity",
    "free_cash_flow_cr",
    "revenue_cagr_5yr",
    "pat_cagr_5yr",
    "operating_profit_margin_pct",
    "pe_ratio",
    "pb_ratio",
    "dividend_yield",
    "interest_coverage",
    "composite_quality_score",
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# =====================================
# Filter Sliders
# =====================================

st.sidebar.subheader("⚙️ Financial Filters")

roe = st.sidebar.slider("Minimum ROE (%)", min_value=-20.0, max_value=50.0, key="roe")

de = st.sidebar.slider("Maximum Debt/Equity", min_value=0.0, max_value=5.0, key="de")

fcf = st.sidebar.slider(
    "Minimum Free Cash Flow (₹ Cr)", min_value=-50000.0, max_value=100000.0, key="fcf"
)

rev_cagr = st.sidebar.slider(
    "Minimum Revenue CAGR (%)", min_value=-20.0, max_value=50.0, key="rev_cagr"
)

pat_cagr = st.sidebar.slider(
    "Minimum PAT CAGR (%)", min_value=-20.0, max_value=50.0, key="pat_cagr"
)

opm = st.sidebar.slider(
    "Minimum Operating Profit Margin (%)", min_value=0.0, max_value=80.0, key="opm"
)

pe = st.sidebar.slider("Maximum P/E Ratio", min_value=0.0, max_value=100.0, key="pe")

pb = st.sidebar.slider("Maximum P/B Ratio", min_value=0.0, max_value=20.0, key="pb")

dividend = st.sidebar.slider(
    "Minimum Dividend Yield (%)", min_value=0.0, max_value=10.0, key="dividend"
)

icr = st.sidebar.slider(
    "Minimum Interest Coverage", min_value=-10.0, max_value=100.0, key="icr"
)

# =====================================
# Apply Filters
# =====================================

filtered_df = df.copy()

filtered_df = filtered_df[
    (filtered_df["return_on_equity_pct"] >= roe)
    & (filtered_df["debt_to_equity"] <= de)
    & (filtered_df["free_cash_flow_cr"] >= fcf)
    & (filtered_df["revenue_cagr_5yr"] >= rev_cagr)
    & (filtered_df["pat_cagr_5yr"] >= pat_cagr)
    & (filtered_df["operating_profit_margin_pct"] >= opm)
    & (filtered_df["pe_ratio"] <= pe)
    & (filtered_df["pb_ratio"] <= pb)
    & (filtered_df["dividend_yield"] >= dividend)
    & (filtered_df["interest_coverage"] >= icr)
]

# =====================================
# Results Summary
# =====================================

st.markdown("---")
st.subheader("📈 Screening Results")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Matching Companies", len(filtered_df))

with col2:
    if len(filtered_df) > 0:
        avg_roe = filtered_df["return_on_equity_pct"].mean()
        st.metric("Average ROE", f"{avg_roe:.2f}%")
    else:
        st.metric("Average ROE", "-")

with col3:
    if len(filtered_df) > 0:
        avg_pe = filtered_df["pe_ratio"].mean()
        st.metric("Average P/E", f"{avg_pe:.2f}")
    else:
        st.metric("Average P/E", "-")

# =====================================
# Display Table
# =====================================

if filtered_df.empty:

    st.warning("No companies match the selected filters.")

else:

    display_df = filtered_df[
        [
            "company_name",
            "broad_sector",
            "return_on_equity_pct",
            "debt_to_equity",
            "free_cash_flow_cr",
            "revenue_cagr_5yr",
            "pat_cagr_5yr",
            "operating_profit_margin_pct",
            "pe_ratio",
            "pb_ratio",
            "dividend_yield",
            "interest_coverage",
            "composite_quality_score",
        ]
    ].rename(
        columns={
            "company_name": "Company",
            "broad_sector": "Sector",
            "return_on_equity_pct": "ROE (%)",
            "debt_to_equity": "Debt/Equity",
            "free_cash_flow_cr": "FCF (₹ Cr)",
            "revenue_cagr_5yr": "Revenue CAGR (%)",
            "pat_cagr_5yr": "PAT CAGR (%)",
            "operating_profit_margin_pct": "OPM (%)",
            "pe_ratio": "P/E",
            "pb_ratio": "P/B",
            "dividend_yield": "Dividend Yield (%)",
            "interest_coverage": "Interest Coverage",
            "composite_quality_score": "Quality Score",
        }
    )

    # Round numeric columns
    numeric_cols = display_df.select_dtypes(include="number").columns
    display_df[numeric_cols] = display_df[numeric_cols].round(2)

    st.dataframe(display_df, width="stretch", hide_index=True)

    # =====================================
    # Download CSV
    # =====================================

    csv = display_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Screening Results",
        data=csv,
        file_name=f"screener_{year}.csv",
        mime="text/csv",
    )

# =====================================
# Footer
# =====================================

st.caption("NIFTY100 Financial Intelligence Dashboard | Stock Screener")
st.caption(
    "📊 Nifty100 Financial Intelligence Dashboard | " "Developed by Skand Kumar Mishra | "
)
