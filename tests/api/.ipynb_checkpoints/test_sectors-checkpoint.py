"""Tests for sector API endpoints."""

from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


def test_sector_count():
    """Test retrieving the sector list."""

    response = client.get("/api/v1/sectors")

    assert response.status_code == 200

    data = response.json()

    assert data["count"] > 0
    assert len(data["sectors"]) == data["count"]


def test_it_sector():
    """Test retrieving companies in the IT sector."""

    response = client.get("/api/v1/sectors/IT/companies")

    assert response.status_code == 200

    data = response.json()

    assert data["sector"] == "Information Technology"

    assert data["count"] > 0
