"""Test other capital allocation pattern."""

import sys
import unittest
from pathlib import Path

# Add src folder to Python path
sys.path.append(str(Path(__file__).resolve().parents[2] / "src"))

from analytics.ratios import (
    asset_turnover,
    debt_to_equity,
    high_leverage_flag,
    icr_label,
    interest_coverage_ratio,
)


class TestLeverageRatios(unittest.TestCase):
    """Test cases for leverage ratios."""

    # Test 1
    def test_debt_to_equity_normal(self):
        """Test normal debt-to-equity ratio."""
        self.assertEqual(debt_to_equity(500, 200, 300), 1.0)

    # Test 2
    def test_debt_free_company(self):
        """Test a debt-free company."""
        self.assertEqual(debt_to_equity(0, 200, 300), 0)

    # Test 3
    def test_negative_equity(self):
        """Test debt-to-equity with negative equity."""
        self.assertIsNone(debt_to_equity(100, -200, 100))

    # Test 4
    def test_interest_coverage(self):
        """Test interest coverage ratio."""
        self.assertEqual(interest_coverage_ratio(300, 50, 50), 7.0)

    # Test 5
    def test_interest_zero(self):
        """Test interest coverage with zero interest."""
        self.assertIsNone(interest_coverage_ratio(300, 50, 0))

    # Test 6
    def test_icr_label(self):
        """Test interest coverage labels."""
        self.assertEqual(icr_label(0), "Debt Free")

    # Test 7
    def test_high_leverage_flag(self):
        """Test the high leverage flag."""
        self.assertTrue(high_leverage_flag(6.5, False))

    # Test 8
    def test_asset_turnover(self):
        """Test asset turnover ratio."""
        self.assertEqual(asset_turnover(1000, 2500), 0.4)


if __name__ == "__main__":
    unittest.main()
