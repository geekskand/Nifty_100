import streamlit as st
import plotly.express as px

from utils.db import get_home_data

st.title("🏠 Home Dashboard")

# -----------------------------
# Sidebar
# -----------------------------

year = st.sidebar.selectbox(
    "Select Year",
    [2019,2020,2021,2022,2023,2024],
    index=5
)

df = get_home_data(year)

if df.empty:

    st.warning("No data available.")

    st.stop()

# -----------------------------
# KPI Calculations
# -----------------------------

avg_roe = df["return_on_equity_pct"].mean()

median_pe = df["pe_ratio"].median()

median_de = df["debt_to_equity"].median()

total_companies = len(df)

median_cagr = df["revenue_cagr_5yr"].median()

debt_free = (df["debt_to_equity"]==0).sum()

# -----------------------------
# KPI Cards
# -----------------------------

c1,c2,c3 = st.columns(3)

with c1:
    st.metric(
        "Average ROE",
        f"{avg_roe:.2f}%"
    )

with c2:
    st.metric(
        "Median P/E",
        f"{median_pe:.2f}"
    )

with c3:
    st.metric(
        "Median D/E",
        f"{median_de:.2f}"
    )

c4,c5,c6 = st.columns(3)

with c4:
    st.metric(
        "Companies",
        total_companies
    )

with c5:
    st.metric(
        "Median Revenue CAGR",
        f"{median_cagr:.2f}%"
    )

with c6:
    st.metric(
        "Debt Free Companies",
        debt_free
    )

st.divider()

# -----------------------------
# Charts
# -----------------------------

left,right = st.columns([2,1])

with left:

    st.subheader("Sector Breakdown")

    sector_df = (
        df.groupby("broad_sector")
        .size()
        .reset_index(name="Companies")
    )

    fig = px.pie(
        sector_df,
        names="broad_sector",
        values="Companies",
        hole=0.55
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    st.subheader("Top Quality Companies")

    top5 = (
        df.sort_values(
            "composite_quality_score",
            ascending=False
        )
        .head(5)
    )

    st.dataframe(
        top5[
            [
                "company_id",
                "return_on_equity_pct",
                "composite_quality_score"
            ]
        ],
        use_container_width=True
    )