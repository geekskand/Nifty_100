"""Tests for cash flow KPI calculations."""
import unittest
import sys
from pathlib import Path

# ==========================================================
# ADD PROJECT SRC TO PYTHON PATH
# ==========================================================

sys.path.append(str(Path(__file__).resolve().parents[2] / "src"))

# ==========================================================
# IMPORT FUNCTIONS TO TEST
# ==========================================================

from analytics.cashflow_kpis import (
    free_cash_flow,
    cfo_quality_score,
    capex_intensity,
    fcf_conversion_rate,
    calculate_cagr,
    capital_allocation_pattern,
)

# ==========================================================
# TEST CLASS
# ==========================================================


class TestCashflowKPIs(unittest.TestCase):
    """Test cases for cash flow KPI functions."""

    # ======================================================
    # FREE CASH FLOW
    # ======================================================

    def test_free_cash_flow(self):
        """Test free cash flow calculation."""

        self.assertEqual(free_cash_flow(500, -200), 300)

    def test_negative_free_cash_flow(self):
        """Test negative free cash flow."""

        self.assertEqual(free_cash_flow(100, -300), -200)

    # ======================================================
    # CFO QUALITY SCORE
    # ======================================================

    def test_cfo_quality_high(self):
        """Test high CFO quality."""

        self.assertEqual(cfo_quality_score(1.20), "High Quality")

    def test_cfo_quality_moderate(self):
        """Test moderate CFO quality."""

        self.assertEqual(cfo_quality_score(0.70), "Moderate")

    def test_cfo_quality_accrual(self):
        """Test accrual-risk CFO quality."""

        self.assertEqual(cfo_quality_score(0.30), "Accrual Risk")

    def test_cfo_quality_none(self):
        """Test CFO quality with None input."""
        
        self.assertIsNone(cfo_quality_score(None))

    # ======================================================
    # CAPEX INTENSITY
    # ======================================================

    def test_capex_asset_light(self):
        """Test asset-light CAPEX intensity."""

        value, category = capex_intensity(-20, 1000)

        self.assertEqual(value, 2.0)

        self.assertEqual(category, "Asset Light")

    def test_capex_moderate(self):
        """Test moderate CAPEX intensity."""

        value, category = capex_intensity(-100, 2000)

        self.assertEqual(value, 5.0)

        self.assertEqual(category, "Moderate")

    def test_capex_capital_intensive(self):
        """Test capital-intensive CAPEX."""

        value, category = capex_intensity(-200, 1000)

        self.assertEqual(value, 20.0)

        self.assertEqual(category, "Capital Intensive")

    def test_capex_invalid_sales(self):
        """Test CAPEX with invalid sales."""
        
        value, category = capex_intensity(-100, 0)

        self.assertIsNone(value)
        self.assertIsNone(category)

    # ======================================================
    # FCF CONVERSION
    # ======================================================

    def test_fcf_conversion(self):
        """Test free cash flow conversion rate."""

        self.assertEqual(fcf_conversion_rate(300, 500), 60.0)

    def test_fcf_conversion_above_100(self):
        """Test FCF conversion above 100 percent."""

        self.assertEqual(fcf_conversion_rate(800, 400), 200.0)

    def test_fcf_conversion_invalid(self):
        """Test FCF conversion with invalid input."""

        self.assertIsNone(fcf_conversion_rate(300, 0))

    # ======================================================
    # CAGR
    # ======================================================

    def test_calculate_cagr(self):
        """Test CAGR calculation."""

        self.assertAlmostEqual(calculate_cagr(100, 200, 5), 14.87, places=2)

    def test_calculate_cagr_invalid_start(self):
        """Test CAGR with invalid start value."""

        self.assertIsNone(calculate_cagr(0, 200, 5))

    def test_calculate_cagr_invalid_end(self):
        """Test CAGR with invalid end value."""

        self.assertIsNone(calculate_cagr(100, 0, 5))

    def test_calculate_cagr_invalid_years(self):
        """Test CAGR with invalid years."""

        self.assertIsNone(calculate_cagr(100, 200, 0))

    # ======================================================
    # CAPITAL ALLOCATION
    # ======================================================

    def test_shareholder_returns(self):
        """Test shareholder returns pattern."""

        self.assertEqual(
            capital_allocation_pattern(500, -300, -100, 1.2), "Shareholder Returns"
        )

    def test_reinvestor(self):
        """Test reinvestor pattern."""

        self.assertEqual(capital_allocation_pattern(500, -300, -100, 0.8), "Reinvestor")

    def test_liquidating_assets(self):
        """Test liquidating-assets pattern."""

        self.assertEqual(
            capital_allocation_pattern(500, 100, -50, 0.9), "Liquidating Assets"
        )

    def test_distress_signal(self):
        """Test distress signal pattern."""

        self.assertEqual(
            capital_allocation_pattern(-200, 100, 50, 0.5), "Distress Signal"
        )

    def test_growth_funded_by_debt(self):
        """Test growth funded by debt pattern."""

        self.assertEqual(
            capital_allocation_pattern(-300, -100, 200, 0.6), "Growth Funded by Debt"
        )

    def test_cash_accumulator(self):
        """Test cash accumulator pattern."""

        self.assertEqual(
            capital_allocation_pattern(100, 100, 100, 1.0), "Cash Accumulator"
        )

    def test_pre_revenue(self):
        """Test pre-revenue pattern."""

        self.assertEqual(
            capital_allocation_pattern(-100, -100, -100, 0.9), "Pre-Revenue"
        )

    def test_mixed(self):
        """Test pre-revenue pattern."""
        
        self.assertEqual(capital_allocation_pattern(100, -100, 100, 0.5), "Mixed")

    def test_other(self):
        """Test other capital allocation pattern."""

        self.assertEqual(capital_allocation_pattern(-100, 100, -100, 0.7), "Other")


# ==========================================================
# MAIN
# ==========================================================

if __name__ == "__main__":
    unittest.main(verbosity=2)
