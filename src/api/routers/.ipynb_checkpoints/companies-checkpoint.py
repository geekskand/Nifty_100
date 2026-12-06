"""Company-related API endpoints.

This module provides endpoints for retrieving company profiles,
financial statements, and related information.
"""

from fastapi import APIRouter, HTTPException, Query
import sqlite3
from typing import Optional
from fastapi.responses import FileResponse
import os


router = APIRouter()

DATABASE = "Database/nifty100.db"


def get_db():
    """Create and return a database connection."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


@router.get("/companies")
def get_companies(
    sector: Optional[str] = Query(None),
    market_cap_category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
):
    """Return a filtered list of companies."""
    conn = get_db()
    cursor = conn.cursor()

    query = """
        SELECT
            c.id,
            c.company_name,
            s.broad_sector,
            s.sub_sector,
            s.market_cap_category,
            c.roe_percentage AS roe_pct,
            c.roce_percentage AS roce_pct
        FROM companies c
        LEFT JOIN sectors s
            ON c.id = s.company_id
        WHERE 1=1
    """

    params = []

    if sector:
        query += " AND s.broad_sector = ?"
        params.append(sector)

    if market_cap_category:
        query += " AND s.market_cap_category = ?"
        params.append(market_cap_category)

    if search:
        query += """
            AND (
                c.company_name LIKE ?
                OR c.id LIKE ?
            )
        """
        keyword = f"%{search}%"
        params.extend([keyword, keyword])

    query += " ORDER BY c.company_name"

    cursor.execute(query, params)

    rows = cursor.fetchall()

    conn.close()

    return [dict(row) for row in rows]


@router.get("/companies/{ticker}")
def get_company_profile(ticker: str):
    """Return the profile of a company."""

    conn = get_db()
    cursor = conn.cursor()

    # Company Details
    cursor.execute(
        """
        SELECT *
        FROM companies
        WHERE id = ?
    """,
        (ticker.upper(),),
    )

    company = cursor.fetchone()

    if company is None:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Company '{ticker}' not found.")

    # Sector Details
    cursor.execute(
        """
        SELECT *
        FROM sectors
        WHERE company_id = ?
    """,
        (ticker.upper(),),
    )

    sector = cursor.fetchone()

    # Latest Financial Ratios
    cursor.execute(
        """
        SELECT *
        FROM financial_ratios
        WHERE company_id = ?
        ORDER BY year DESC
        LIMIT 1
    """,
        (ticker.upper(),),
    )

    ratios = cursor.fetchone()

    conn.close()

    return {
        "company": dict(company),
        "sector": dict(sector) if sector else None,
        "latest_ratios": dict(ratios) if ratios else None,
    }


@router.get("/companies/{ticker}/pl")
def get_profit_loss(
    ticker: str,
    from_year: Optional[str] = Query(None),
    to_year: Optional[str] = Query(None),
):
    """Return the profit and loss statement for a company."""

    conn = get_db()
    cursor = conn.cursor()

    # Check if company exists
    cursor.execute(
        "SELECT id, company_name FROM companies WHERE id = ?", (ticker.upper(),)
    )

    company = cursor.fetchone()

    if company is None:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Company '{ticker}' not found.")

    query = """
        SELECT *
        FROM profitandloss
        WHERE company_id = ?
    """

    params = [ticker.upper()]

    if from_year:
        query += " AND year >= ?"
        params.append(from_year)

    if to_year:
        query += " AND year <= ?"
        params.append(to_year)

    query += " ORDER BY year"

    cursor.execute(query, params)

    history = cursor.fetchall()

    conn.close()

    return {
        "ticker": ticker.upper(),
        "company_name": company["company_name"],
        "count": len(history),
        "history": [dict(row) for row in history],
    }


@router.get("/companies/{ticker}/bs")
def get_balance_sheet(
    ticker: str,
    from_year: Optional[str] = Query(None),
    to_year: Optional[str] = Query(None),
):
    """Return the balance sheet for a company."""

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, company_name FROM companies WHERE id = ?", (ticker.upper(),)
    )

    company = cursor.fetchone()

    if company is None:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Company '{ticker}' not found.")

    query = """
        SELECT *
        FROM balancesheet
        WHERE company_id = ?
    """

    params = [ticker.upper()]

    if from_year:
        query += " AND year >= ?"
        params.append(from_year)

    if to_year:
        query += " AND year <= ?"
        params.append(to_year)

    query += " ORDER BY year"

    cursor.execute(query, params)

    history = cursor.fetchall()

    conn.close()

    return {
        "ticker": ticker.upper(),
        "company_name": company["company_name"],
        "count": len(history),
        "history": [dict(row) for row in history],
    }


@router.get("/companies/{ticker}/tearsheet")
def download_tearsheet(ticker: str):
    """Generate and return the company tearsheet."""

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, company_name FROM companies WHERE id = ?", (ticker.upper(),)
    )

    company = cursor.fetchone()

    if company is None:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Company '{ticker}' not found.")

    conn.close()

    pdf_path = os.path.join("output", "tearsheets", f"{ticker.upper()}.pdf")

    if not os.path.exists(pdf_path):
        raise HTTPException(
            status_code=404, detail=f"Tearsheet PDF for '{ticker.upper()}' not found."
        )

    return FileResponse(
        path=pdf_path, media_type="application/pdf", filename=f"{ticker.upper()}.pdf"
    )
