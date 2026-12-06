"""peers API endpoints."""

import sqlite3
from pathlib import Path

from fastapi import APIRouter, HTTPException

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parents[3]
DB_PATH = BASE_DIR / "Database" / "nifty100.db"


def get_connection():
    """Create and return a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@router.get("/peers/{group}")
def get_peer_group(group: str):
    """Return the peers of a company."""
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT
        pg.peer_group_name,
        c.id AS company_id,
        c.company_name,
        fr.year,
        fr.return_on_equity_pct,
        fr.pe_ratio,
        fr.pb_ratio,
        fr.composite_quality_score,
        pg.is_benchmark
    
    FROM peer_groups pg
    
    JOIN companies c
        ON pg.company_id = c.id
    
    JOIN financial_ratios fr
        ON c.id = fr.company_id
    
    WHERE LOWER(pg.peer_group_name) = LOWER(?)
    
    AND fr.year = (
        SELECT MAX(f2.year)
        FROM financial_ratios f2
        WHERE f2.company_id = fr.company_id
    )
    
    ORDER BY
        pg.is_benchmark DESC,
        fr.composite_quality_score DESC,
        fr.return_on_equity_pct DESC;
    """

    cursor.execute(query, (group,))
    rows = [dict(r) for r in cursor.fetchall()]

    conn.close()

    if not rows:
        raise HTTPException(
            status_code=404, detail=f"No companies found in peer group '{group}'"
        )

    return {
        "count": len(rows),
        "peer_group": rows[0]["peer_group_name"],
        "companies": rows,
    }


@router.get("/companies/{ticker}/peers/compare")
def compare_with_peers(ticker: str):
    """Compare a company with its peer group."""
    conn = get_connection()
    cursor = conn.cursor()

    # Find peer group
    cursor.execute(
        """
        SELECT peer_group_name
        FROM peer_groups
        WHERE company_id = ?
    """,
        (ticker.upper(),),
    )

    row = cursor.fetchone()

    if not row:
        conn.close()
        raise HTTPException(
            status_code=404, detail=f"Company '{ticker}' not found in peer groups."
        )

    peer_group = row["peer_group_name"]

    query = """
    SELECT
        pg.peer_group_name,
        pg.is_benchmark,
        c.id AS company_id,
        c.company_name,
        fr.year,
        fr.return_on_equity_pct,
        fr.pe_ratio,
        fr.pb_ratio,
        fr.composite_quality_score

    FROM peer_groups pg

    JOIN companies c
        ON pg.company_id = c.id

    JOIN financial_ratios fr
        ON pg.company_id = fr.company_id

    WHERE LOWER(pg.peer_group_name) = LOWER(?)

      AND fr.year = (
            SELECT MAX(f2.year)
            FROM financial_ratios f2
            WHERE f2.company_id = fr.company_id
      )

    ORDER BY
        pg.is_benchmark DESC,
        fr.composite_quality_score DESC,
        fr.return_on_equity_pct DESC;
    """

    cursor.execute(query, (peer_group,))
    rows = [dict(r) for r in cursor.fetchall()]

    # Highlight selected company
    for company in rows:
        company["selected_company"] = company["company_id"].upper() == ticker.upper()

    conn.close()

    return {
        "peer_group": peer_group,
        "selected_company": ticker.upper(),
        "count": len(rows),
        "companies": rows,
    }
