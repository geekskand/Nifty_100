"""Stock screener API endpoints.

This module provides endpoints for screening companies based on
financial ratios and user-defined filtering criteria.
"""

import sqlite3
from typing import Optional

from fastapi import APIRouter, Query

router = APIRouter()


DATABASE = "Database/nifty100.db"


def get_db():
    """Create and return a database connection."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


@router.get("/screener")
def stock_screener(
    min_roe: Optional[float] = Query(None, ge=0),
    max_de: Optional[float] = Query(None, ge=0),
    min_fcf: Optional[float] = Query(None),
    sector: Optional[str] = None,
    min_rev_cagr_5yr: Optional[float] = Query(None),
    min_pat_cagr_5yr: Optional[float] = Query(None),
    max_pe: Optional[float] = Query(None, gt=0),
):
    """Return companies that satisfy the specified screening criteria."""
    conn = get_db()
    cursor = conn.cursor()

    query = """
    SELECT
        fr.company_id,
        c.company_name,
        s.broad_sector,
        fr.year,
        fr.return_on_equity_pct,
        fr.debt_to_equity,
        fr.free_cash_flow_cr,
        fr.revenue_cagr_5yr,
        fr.pat_cagr_5yr,
        fr.pe_ratio,
        fr.pb_ratio,
        fr.dividend_yield,
        fr.composite_quality_score
    FROM financial_ratios fr
    JOIN companies c
        ON fr.company_id = c.id
    LEFT JOIN sectors s
        ON fr.company_id = s.company_id
    WHERE fr.year = (
        SELECT MAX(year)
        FROM financial_ratios f2
        WHERE f2.company_id = fr.company_id
    )
    """

    params = []

    if min_roe is not None:
        query += " AND fr.return_on_equity_pct >= ?"
        params.append(min_roe)

    if max_de is not None:
        query += " AND fr.debt_to_equity <= ?"
        params.append(max_de)

    if min_fcf is not None:
        query += " AND fr.free_cash_flow_cr >= ?"
        params.append(min_fcf)

    if sector:
        sector_alias = {
            "IT": "Information Technology",
            "TECH": "Information Technology",
            "FIN": "Financials",
            "BANK": "Financials",
        }

        sector = sector_alias.get(sector.upper(), sector)

        query += " AND LOWER(s.broad_sector)LIKE LOWER (?)"
        params.append(f"%{sector}%")

    if min_rev_cagr_5yr is not None:
        query += " AND fr.revenue_cagr_5yr >= ?"
        params.append(min_rev_cagr_5yr)

    if min_pat_cagr_5yr is not None:
        query += " AND fr.pat_cagr_5yr >= ?"
        params.append(min_pat_cagr_5yr)

    if max_pe is not None:
        query += " AND fr.pe_ratio <= ?"
        params.append(max_pe)

    query += """
    ORDER BY
        fr.composite_quality_score DESC,
        fr.return_on_equity_pct DESC
    """

    cursor.execute(query, params)

    rows = cursor.fetchall()

    conn.close()

    return {"count": len(rows), "companies": [dict(r) for r in rows]}
