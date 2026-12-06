"""Market capitalization API endpoints."""

from fastapi import APIRouter, HTTPException
import sqlite3
from pathlib import Path

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parents[3]
DB_PATH = BASE_DIR / "Database" / "nifty100.db"


def get_connection():
    """Create and return a database connection."""

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@router.get("/market-cap/{ticker}")
def get_market_cap(ticker: str):
    """Return the market capitalization of a company."""
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT
        c.id AS company_id,
        c.company_name,
        mc.year,
        mc.market_cap_crore,
        mc.enterprise_value_crore,
        mc.pe_ratio,
        mc.pb_ratio,
        mc.ev_ebitda,
        mc.dividend_yield_pct

    FROM market_cap mc

    JOIN companies c
        ON mc.company_id = c.id

    WHERE mc.company_id = ?

    ORDER BY mc.year DESC

    LIMIT 1;
    """

    cursor.execute(query, (ticker.upper(),))

    row = cursor.fetchone()

    conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail=f"Company '{ticker}' not found.")

    return dict(row)
