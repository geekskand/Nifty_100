"""Document-related API endpoints."""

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


@router.get("/companies/{ticker}/documents")
def get_company_documents(ticker: str):
    """Return the documents for a company."""
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT
        c.id AS company_id,
        c.company_name,
        d.Year,
        d.Annual_Report

    FROM documents d

    JOIN companies c
        ON d.company_id = c.id

    WHERE d.company_id = ?

    ORDER BY d.Year DESC;
    """

    cursor.execute(query, (ticker.upper(),))

    rows = [dict(r) for r in cursor.fetchall()]

    conn.close()

    if not rows:
        raise HTTPException(
            status_code=404, detail=f"No documents found for company '{ticker}'."
        )

    return {
        "company_id": ticker.upper(),
        "company_name": rows[0]["company_name"],
        "count": len(rows),
        "documents": rows,
    }
