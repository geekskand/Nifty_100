"""Tests for the company API endpoints."""

from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


def test_get_all_companies():
    """Test retrieving all companies."""

    response = client.get("/api/v1/companies")

    assert response.status_code == 200

    companies = response.json()

    assert len(companies) == 92


def test_get_tcs():
    """Test retrieving the TCS company profile."""

    response = client.get("/api/v1/companies/TCS")

    assert response.status_code == 200

    data = response.json()

    assert data["company"]["id"] == "TCS"

    assert "company_name" in data["company"]


def test_invalid_company():
    """Test requesting an invalid company."""

    response = client.get("/api/v1/companies/INVALID")

    assert response.status_code == 404
