"""Health check API endpoints."""

import sqlite3
import time

from fastapi import APIRouter

router = APIRouter()

START_TIME = time.time()

DATABASE = "Database/nifty100.db"


@router.get("/health")
def health():
    """Return the application health status."""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    tables = [
        "companies",
        "profitandloss",
        "balancesheet",
        "cashflow",
        "documents",
        "prosandcons",
        "market_cap",
        "peer_groups",
        "sectors",
        "stock_price",
        "financial_ratios",
        "peer_percentiles",
        "stock_rankings",
        "portfolio_recommendations",
        "analysis",
    ]

    row_counts = {}

    for table in tables:

        cursor.execute(f"SELECT COUNT(*) FROM {table}")

        row_counts[table] = cursor.fetchone()[0]

    conn.close()

    return {
        "status": "ok",
        "db_row_counts": row_counts,
        "uptime_seconds": round(time.time() - START_TIME, 2),
        "version": "1.0.0",
    }
