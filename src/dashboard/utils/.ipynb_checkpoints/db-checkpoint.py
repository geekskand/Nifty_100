"""Database helper functions for the dashboard.

This module provides cached database access functions used by the
Streamlit dashboard.
"""

import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DB_PATH = PROJECT_ROOT / "Database" / "nifty100.db"


def get_connection():
    """Return a SQLite connection."""
    return sqlite3.connect(DB_PATH)


@st.cache_data(ttl=600)
def get_companies():
    """Return the list of companies."""
    
    conn = get_connection()

    df = pd.read_sql("SELECT * FROM companies", conn)

    conn.close()

    return df


@st.cache_data(ttl=600)
def get_ratios(ticker, year=None):
    """Return financial ratios for a company."""

    conn = get_connection()

    query = """
    SELECT *
    FROM financial_ratios
    WHERE company_id = ?
    """

    params = [ticker]

    if year is not None:
        query += " AND year = ?"
        params.append(year)

    df = pd.read_sql(query, conn, params=params)

    conn.close()

    return df


@st.cache_data(ttl=600)
def get_pl(ticker):
    """Return the profit and loss statement."""

    conn = get_connection()

    df = pd.read_sql(
        """
        SELECT *
        FROM profitandloss
        WHERE company_id = ?
        """,
        conn,
        params=[ticker],
    )

    conn.close()

    return df


@st.cache_data(ttl=600)
def get_bs(ticker):
    """Return the balance sheet."""

    conn = get_connection()

    df = pd.read_sql(
        """
        SELECT *
        FROM balancesheet
        WHERE company_id = ?
        """,
        conn,
        params=[ticker],
    )

    conn.close()

    return df


@st.cache_data(ttl=600)
def get_cf(ticker):
    """Return the cash flow statement."""

    conn = get_connection()

    df = pd.read_sql(
        """
        SELECT *
        FROM cashflow
        WHERE company_id = ?
        """,
        conn,
        params=[ticker],
    )

    conn.close()

    return df


@st.cache_data(ttl=600)
def get_sectors():
    """Return the available sectors."""

    conn = get_connection()

    df = pd.read_sql("SELECT * FROM sectors", conn)

    conn.close()

    return df


@st.cache_data(ttl=600)
def get_peers(group_name):
    """Return companies in the specified peer group."""

    conn = get_connection()

    df = pd.read_sql(
        """
        SELECT *
        FROM peer_groups
        WHERE peer_group_name = ?
        """,
        conn,
        params=[group_name],
    )

    conn.close()

    return df


@st.cache_data(ttl=600)
def get_valuation(ticker):
    """Return valuation metrics for a company."""

    conn = get_connection()

    df = pd.read_sql(
        """
        SELECT *
        FROM market_cap
        WHERE company_id = ?
        """,
        conn,
        params=[ticker],
    )

    conn.close()

    return df


@st.cache_data(ttl=600)
def get_available_years():
    """Return the available financial years."""

    conn = get_connection()

    df = pd.read_sql(
        """
        SELECT year
        FROM financial_ratios
        WHERE year LIKE '%-03'
        GROUP BY year
        HAVING COUNT(*) >= 50
        ORDER BY year
        """,
        conn,
    )

    conn.close()

    return df["year"].tolist()


@st.cache_data(ttl=600)
def get_home_data(year):
    """Return summary data for the dashboard home page."""

    conn = get_connection()

    query = """
    SELECT
        fr.company_id,
        c.company_name,
        fr.year,
        fr.return_on_equity_pct,
        fr.return_on_capital_employed_pct,
        fr.debt_to_equity,
        fr.interest_coverage,
        fr.asset_turnover,
        fr.net_profit_margin_pct,
        fr.operating_profit_margin_pct,
        s.broad_sector

    FROM financial_ratios fr

    LEFT JOIN companies c
        ON fr.company_id = c.id

    LEFT JOIN sectors s
        ON fr.company_id = s.company_id

    WHERE fr.year = ?
    """

    df = pd.read_sql(query, conn, params=[year])

    conn.close()

    return df


@st.cache_data(ttl=600)
def get_pros_cons(ticker):
    """Return the generated pros and cons for a company."""

    conn = get_connection()

    df = pd.read_sql(
        """
        SELECT *
        FROM prosandcons
        WHERE company_id = ?
        """,
        conn,
        params=[ticker],
    )

    conn.close()

    return df


@st.cache_data(ttl=600)
def get_company_details(ticker):
    """Return detailed company information."""

    conn = get_connection()

    df = pd.read_sql(
        """
        SELECT *
        FROM companies
        WHERE id = ?
        """,
        conn,
        params=[ticker],
    )

    conn.close()

    return df


@st.cache_data(ttl=600)
def get_revenue_profit(ticker):
    """Return revenue and profit history."""

    conn = get_connection()

    df = pd.read_sql(
        """
        SELECT
            year,
            sales,
            net_profit
        FROM profitandloss
        WHERE company_id = ?
        ORDER BY year
        """,
        conn,
        params=[ticker],
    )

    conn.close()

    return df


@st.cache_data(ttl=600)
def get_all_ratios():
    """Return financial ratios for all companies."""

    conn = get_connection()

    df = pd.read_sql("SELECT * FROM financial_ratios", conn)

    conn.close()

    return df


@st.cache_data(ttl=600)
def get_company_list():
    """Return the company list."""

    conn = get_connection()

    df = pd.read_sql(
        """
        SELECT
            id,
            company_name
        FROM companies
        ORDER BY company_name
        """,
        conn,
    )

    conn.close()

    return df


@st.cache_data(ttl=600)
def get_screener_data(year):
    """Return data used by the stock screener."""

    conn = get_connection()

    query = """
    SELECT

        c.id,
        c.company_name,

        s.broad_sector,

        fr.year,

        fr.return_on_equity_pct,
        fr.debt_to_equity,
        fr.interest_coverage,
        fr.operating_profit_margin_pct,
        fr.revenue_cagr_5yr,
        fr.pat_cagr_5yr,

        cf.operating_activity AS free_cash_flow,

        mc.pe_ratio AS stock_pe,
        mc.pb_ratio AS price_to_book_value,
        mc.dividend_yield_pct AS dividend_yield,

        fr.composite_quality_score

    FROM financial_ratios fr

    LEFT JOIN companies c
        ON fr.company_id = c.id

    LEFT JOIN sectors s
        ON fr.company_id = s.company_id

    LEFT JOIN cashflow cf
        ON fr.company_id = cf.company_id
       AND fr.year = cf.year

    LEFT JOIN market_cap mc
        ON fr.company_id = mc.company_id
        AND fr.year = mc.year

    WHERE fr.year = ?
    """

    df = pd.read_sql(query, conn, params=[year])

    conn.close()

    return df


@st.cache_data(ttl=600)
def get_peer_groups():
    """Return the available peer groups."""

    conn = get_connection()

    df = pd.read_sql(
        """
        SELECT DISTINCT peer_group_name
        FROM peer_groups
        ORDER BY peer_group_name
        """,
        conn,
    )

    conn.close()

    return df


@st.cache_data(ttl=600)
def get_peer_comparison(group_name, year):
    """Return peer comparison data."""

    conn = get_connection()

    query = """
    SELECT

        pg.company_id,
        c.company_name,

        fr.return_on_equity_pct,
        fr.operating_profit_margin_pct,
        fr.debt_to_equity,
        fr.pe_ratio,
        fr.pb_ratio,
        fr.revenue_cagr_5yr,
        fr.pat_cagr_5yr,
        fr.interest_coverage,
        fr.composite_quality_score,

        pg.is_benchmark

    FROM peer_groups pg

    LEFT JOIN companies c
        ON pg.company_id = c.company_id

    LEFT JOIN financial_ratios fr
        ON pg.company_id = fr.company_id

    WHERE
        pg.peer_group_name = ?
        AND fr.year = ?

    ORDER BY
        pg.is_benchmark DESC,
        c.company_name
    """

    df = pd.read_sql(query, conn, params=[group_name, year])

    conn.close()

    return df
