"""Tests for profitability ratio calculations."""

import sys
from pathlib import Path

import pandas as pd

# Add src folder to Python path
sys.path.append(str(Path(__file__).resolve().parents[2] / "src"))


from analytics.ratios import (
    is_financial_company,
    net_profit_margin,
    operating_profit_margin,
    return_on_assets,
    return_on_capital_employed,
    return_on_equity,
)


def test_net_profit_margin():
    """Test net profit margin."""
    assert net_profit_margin(20, 100) == 20.0


def test_net_profit_margin_zero_sales():
    """Test net profit margin with zero sales."""
    assert net_profit_margin(20, 0) is None


def test_operating_profit_margin():
    """Test operating profit margin."""
    assert operating_profit_margin(30, 100) == 30.0


def test_return_on_equity():
    """Test return on equity."""
    assert return_on_equity(20, 40, 60) == 20.0


def test_return_on_equity_invalid():
    """Test return on equity with invalid input."""
    assert return_on_equity(20, -10, -20) is None


def test_return_on_capital_employed():
    """Test return on capital employed."""
    assert (
        return_on_capital_employed(
            80,
            20,
            100,
            200,
            100,
        )
        == 25.0
    )


def test_return_on_assets():
    """Test return on assets."""
    assert return_on_assets(50, 500) == 10.0


def test_return_on_assets_zero():
    """Test return on assets with zero assets."""
    assert return_on_assets(50, 0) is None


def test_is_financial_company():
    """Test identification of financial companies."""
    sectors = pd.DataFrame(
        {
            "company_id": ["HDFCBANK", "TCS"],
            "broad_sector": ["Financials", "Information Technology"],
        }
    )

    assert is_financial_company("HDFCBANK", sectors) is True


def test_non_financial_company():
    """Test identification of non-financial companies."""
    sectors = pd.DataFrame(
        {
            "company_id": ["HDFCBANK", "TCS"],
            "broad_sector": ["Financials", "Information Technology"],
        }
    )

    assert is_financial_company("TCS", sectors) is False
