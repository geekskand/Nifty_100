"""Tests for the health API endpoint."""

from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


def test_health_endpoint():
    """Test the health endpoint response."""
    
    response = client.get("/api/v1/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"

    assert "db_row_counts" in data

    expected_tables = [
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

    for table in expected_tables:
        assert table in data["db_row_counts"]
