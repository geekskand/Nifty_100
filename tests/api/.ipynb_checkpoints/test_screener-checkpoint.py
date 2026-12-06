"""Tests for the screener API."""

from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


def test_min_roe():
    """Test screening companies by minimum ROE."""

    response = client.get("/api/v1/screener?min_roe=15")

    assert response.status_code == 200

    data = response.json()

    for company in data["companies"]:
        assert company["return_on_equity_pct"] >= 15


def test_invalid_parameter():
    """Test invalid screener parameters."""

    response = client.get("/api/v1/screener?min_roe=abc")

    # FastAPI validation returns 422 for invalid query types
    assert response.status_code == 422
