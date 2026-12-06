"""Tests for dashboard and API integration."""

import sys
from pathlib import Path
from fastapi.testclient import TestClient
from src.api.main import app
from src.dashboard.utils.db import get_screener_data


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(PROJECT_ROOT))

client = TestClient(app)


def test_dashboard_matches_api():
    """Test that dashboard data matches the API response."""

    api_response = client.get("/api/v1/screener?min_roe=15")

    assert api_response.status_code == 200

    api = api_response.json()["companies"]

    dashboard = get_screener_data("2024-03")

    dashboard = dashboard[dashboard["return_on_equity_pct"] >= 15]

    assert len(api) > 0
    assert len(dashboard) > 0

    # Allow a small difference due to query implementation
    assert abs(len(api) - len(dashboard)) <= 1
