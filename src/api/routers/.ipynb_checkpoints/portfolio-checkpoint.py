
"""Portfolio API endpoints."""

from fastapi import APIRouter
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


@router.get("/portfolio/stats")
def portfolio_stats():
    """Return the portfolio statistics."""
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT

        (SELECT COUNT(*) FROM companies) AS total_companies,

        (SELECT COUNT(DISTINCT broad_sector)
         FROM sectors) AS total_sectors,

        (SELECT COUNT(DISTINCT peer_group_name)
         FROM peer_groups) AS total_peer_groups,

        ROUND(AVG(return_on_equity_pct),2) AS avg_roe,

        ROUND(AVG(pe_ratio),2) AS avg_pe,

        ROUND(AVG(composite_quality_score),2) AS avg_quality_score

    FROM financial_ratios

    WHERE year = (
        SELECT MAX(year)
        FROM financial_ratios
    );
    """

    cursor.execute(query)

    row = cursor.fetchone()

    conn.close()

    return dict(row)
