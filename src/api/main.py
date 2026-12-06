"""Main FastAPI application.

This module initializes the FastAPI application, configures middleware,
and registers all API routes for the Nifty100 Financial Intelligence platform.
"""

import sqlite3
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routers import (
    companies,
    documents,
    health,
    market_cap,
    peers,
    portfolio,
    screener,
    sectors,
    valuation,
)

app = FastAPI(title="Nifty100 Financial Intelligence API", version="1.0.0")


def get_db():
    """Create and return a database connection."""
    conn = sqlite3.connect("Database/nifty100.db")
    conn.row_factory = sqlite3.Row
    return conn


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request, call_next):
    """Log incoming HTTP requests and response times."""
    start = time.time()

    response = await call_next(request)

    process_time = time.time() - start

    print(f"{request.method} " f"{request.url.path} " f"{process_time:.4f} sec")

    return response


app.include_router(health.router, prefix="/api/v1", tags=["Health"])

app.include_router(companies.router, prefix="/api/v1", tags=["Companies"])

app.include_router(market_cap.router, prefix="/api/v1", tags=["Market_Cap"])
app.include_router(screener.router, prefix="/api/v1", tags=["Screener"])

app.include_router(sectors.router, prefix="/api/v1", tags=["Sectors"])

app.include_router(peers.router, prefix="/api/v1", tags=["Peers"])

app.include_router(valuation.router, prefix="/api/v1", tags=["Valuation"])

app.include_router(portfolio.router, prefix="/api/v1", tags=["Portfolio"])

app.include_router(documents.router, prefix="/api/v1", tags=["Documents"])


@app.get("/")
def root():
    """Return the API welcome message."""
    return {
        "message": "Welcome to the Nifty100 Financial Intelligence API",
        "docs": "/docs",
        "version": "1.0.0",
    }
