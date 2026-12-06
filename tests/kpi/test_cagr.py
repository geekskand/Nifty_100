"""Tests for CAGR calculations."""

import sys
import unittest
from pathlib import Path

# Add src folder to Python path
sys.path.append(str(Path(__file__).resolve().parents[2] / "src"))

from analytics.cagr import (
    calculate_cagr,
    eps_cagr,
    pat_cagr,
    revenue_cagr,
    revenue_cagr_3yr,
)


class TestCAGR(unittest.TestCase):
    """Test cases for CAGR calculations."""

    # Test 1
    def test_normal_cagr(self):
        """Test CAGR for normal growth."""
        value, flag = calculate_cagr(100, 200, 5)

        self.assertIsNotNone(value)
        self.assertIsNone(flag)

    # Test 2
    def test_turnaround(self):
        """Test CAGR for turnaround scenarios."""
        value, flag = calculate_cagr(-100, 200, 5)

        self.assertIsNone(value)
        self.assertEqual(flag, "TURNAROUND")

    # Test 3
    def test_decline_to_loss(self):
        """Test CAGR for decline-to-loss scenarios."""
        value, flag = calculate_cagr(200, -100, 5)

        self.assertIsNone(value)
        self.assertEqual(flag, "DECLINE_TO_LOSS")

    # Test 4
    def test_both_negative(self):
        """Test CAGR when both values are negative."""
        value, flag = calculate_cagr(-200, -100, 5)

        self.assertIsNone(value)
        self.assertEqual(flag, "BOTH_NEGATIVE")

    # Test 5
    def test_zero_base(self):
        """Test CAGR with a zero starting value."""
        value, flag = calculate_cagr(0, 100, 5)

        self.assertIsNone(value)
        self.assertEqual(flag, "ZERO_BASE")

    # Test 6
    def test_insufficient_years(self):
        """Test CAGR with insufficient years."""
        value, flag = revenue_cagr_3yr(100, 200, 2)

        self.assertIsNone(value)
        self.assertEqual(flag, "INSUFFICIENT")

    # Test 7
    def test_revenue_cagr(self):
        """Test revenue CAGR calculation."""
        value, flag = revenue_cagr(100, 200, 5)

        self.assertIsNotNone(value)
        self.assertIsNone(flag)

    # Test 8
    def test_pat_cagr(self):
        """Test profit-after-tax CAGR calculation."""
        value, flag = pat_cagr(50, 150, 5)

        self.assertIsNotNone(value)
        self.assertIsNone(flag)

    # Test 9
    def test_eps_cagr(self):
        """Test EPS CAGR calculation."""
        value, flag = eps_cagr(5, 15, 5)

        self.assertIsNotNone(value)
        self.assertIsNone(flag)

    # Test 10
    def test_invalid_period(self):
        """Test CAGR with an invalid period."""
        value, flag = calculate_cagr(100, 200, 0)

        self.assertIsNone(value)
        self.assertEqual(flag, "INVALID_PERIOD")


if __name__ == "__main__":
    unittest.main()
