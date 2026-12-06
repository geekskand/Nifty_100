from fastapi import APIRouter
import sqlite3
import time

router = APIRouter()

START_TIME = time.time()


@router.get("/health")
def health():

    conn = sqlite3.connect("Database/nifty100.db")

    cursor = conn.cursor()

    tables = [
        "companies",
        "profit_loss",
        "balance_sheet",
        "cash_flow",
        "stock_price",
        "financial_ratios",
        "documents",
        "pros_cons",
        "sectors",
        "valuation_metrics"
    ]

    row_counts = {}

    for table in tables:

        try:
            cursor.execute(
                f"SELECT COUNT(*) FROM {table}"
            )

            row_counts[table] = cursor.fetchone()[0]

        except Exception:

            row_counts[table] = "Not Found"

    conn.close()

    return {
        "status": "ok",
        "db_row_counts": row_counts,
        "uptime_seconds": round(time.time() - START_TIME, 2),
        "version": "1.0.0"
    }