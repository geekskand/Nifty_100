"""Sector-related API endpoints.

This module provides endpoints for retrieving sector information
and companies grouped by sector.
"""

import sqlite3

from fastapi import APIRouter, HTTPException

router = APIRouter()


def get_connection():
    """Create and return a database connection."""
    conn = sqlite3.connect(
        "/Users/chitranjansahu/nifty100_project/Database/nifty100.db"
    )
    conn.row_factory = sqlite3.Row
    return conn


@router.get("/sectors")
def get_sectors():
    """Return the list of available sectors."""
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT
        s.broad_sector,
        COUNT(DISTINCT c.id) AS companies,
        ROUND(AVG(fr.return_on_equity_pct),2) AS avg_roe,
        ROUND(AVG(fr.pe_ratio),2) AS avg_pe,
        ROUND(AVG(fr.composite_quality_score),2) AS avg_quality_score

    FROM sectors s

    JOIN companies c
        ON s.company_id = c.id

    JOIN financial_ratios fr
        ON c.id = fr.company_id

    WHERE fr.year = (
        SELECT MAX(f2.year)
        FROM financial_ratios f2
        WHERE f2.company_id = fr.company_id
    )

    GROUP BY s.broad_sector

    ORDER BY companies DESC;
    """

    cursor.execute(query)

    rows = [dict(r) for r in cursor.fetchall()]

    conn.close()

    return {"count": len(rows), "sectors": rows}


@router.get("/sectors/{sector}/companies")
def get_sector_companies(sector: str):
    """Return all companies that belong to the specified sector."""
    conn = get_connection()
    cursor = conn.cursor()

    sector_alias = {
        "IT": "Information Technology",
        "TECH": "Information Technology",
        "FIN": "Financials",
        "BANK": "Financials",
    }

    sector = sector_alias.get(sector.upper(), sector)

    query = """
    SELECT
        c.id AS company_id,
        c.company_name,
        fr.year,
        fr.return_on_equity_pct,
        fr.pe_ratio,
        fr.pb_ratio,
        fr.composite_quality_score

    FROM companies c

    JOIN sectors s
        ON c.id = s.company_id

    JOIN financial_ratios fr
        ON c.id = fr.company_id

    WHERE LOWER(s.broad_sector) = LOWER(?)

      AND fr.year = (
            SELECT MAX(f2.year)
            FROM financial_ratios f2
            WHERE f2.company_id = fr.company_id
      )

    ORDER BY fr.composite_quality_score DESC,
             fr.return_on_equity_pct DESC;
    """

    cursor.execute(query, (sector,))
    rows = [dict(r) for r in cursor.fetchall()]

    conn.close()

    if not rows:
        raise HTTPException(
            status_code=404, detail=f"No companies found for sector '{sector}'"
        )

    return {"count": len(rows), "sector": sector, "companies": rows}
