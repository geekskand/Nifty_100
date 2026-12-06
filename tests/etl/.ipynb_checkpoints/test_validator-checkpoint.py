"""Tests for ETL data validation."""

import pandas as pd

from src.etl.validator import (
    DataValidator,
    check_company_uniqueness,
    check_annual_uniqueness,
    check_fk_integrity,
    check_balance_sheet,
    check_opm,
    check_positive_sales,
    check_year_format,
)

# -------------------------------------------------
# Company Duplicate Test
# -------------------------------------------------


def test_company_uniqueness():
    """Test company identifier uniqueness."""

    validator = DataValidator()

    companies = pd.DataFrame({"id": ["ABC", "ABC"]})

    check_company_uniqueness(validator, companies)

    assert len(validator.failures) == 1


# -------------------------------------------------
# Annual Duplicate Test
# -------------------------------------------------


def test_annual_uniqueness():
    """Test annual record uniqueness."""

    validator = DataValidator()

    df = pd.DataFrame({"company_id": ["ABC", "ABC"], "year": ["2024-03", "2024-03"]})

    check_annual_uniqueness(validator, df, "profitandloss")

    assert len(validator.failures) == 1


# -------------------------------------------------
# FK Validation
# -------------------------------------------------


def test_fk_integrity():
    """Test foreign key integrity."""

    validator = DataValidator()

    companies = pd.DataFrame({"id": ["ABC"]})

    child = pd.DataFrame({"company_id": ["XYZ"]})

    check_fk_integrity(validator, child, companies, "profitandloss")

    assert len(validator.failures) == 1


# -------------------------------------------------
# Balance Sheet OK
# -------------------------------------------------


def test_balance_sheet_valid():
    """Test a valid balance sheet."""

    validator = DataValidator()

    bs = pd.DataFrame(
        {"company_id": ["ABC"], "total_assets": [100], "total_liabilities": [100]}
    )

    check_balance_sheet(validator, bs)

    assert len(validator.failures) == 0


# -------------------------------------------------
# Balance Sheet Failure
# -------------------------------------------------


def test_balance_sheet_invalid():
    """Test an invalid balance sheet."""

    validator = DataValidator()

    bs = pd.DataFrame(
        {"company_id": ["ABC"], "total_assets": [100], "total_liabilities": [80]}
    )

    check_balance_sheet(validator, bs)

    assert len(validator.failures) == 1


# -------------------------------------------------
# Positive Sales
# -------------------------------------------------


def test_positive_sales():
    """Test validation of positive sales."""

    validator = DataValidator()

    df = pd.DataFrame({"company_id": ["ABC"], "sales": [-10]})

    check_positive_sales(validator, df)

    assert len(validator.failures) == 1


# -------------------------------------------------
# OPM Correct
# -------------------------------------------------


def test_opm_valid():
    """Test valid operating profit margins."""

    validator = DataValidator()

    df = pd.DataFrame(
        {
            "company_id": ["ABC"],
            "sales": [100],
            "operating_profit": [20],
            "opm_percentage": [20],
        }
    )

    check_opm(validator, df)

    assert len(validator.failures) == 0


# -------------------------------------------------
# OPM Failure
# -------------------------------------------------


def test_opm_invalid():
    """Test invalid operating profit margins."""

    validator = DataValidator()

    df = pd.DataFrame(
        {
            "company_id": ["ABC"],
            "sales": [100],
            "operating_profit": [20],
            "opm_percentage": [10],
        }
    )

    check_opm(validator, df)

    assert len(validator.failures) == 1


# -------------------------------------------------
# Year Valid
# -------------------------------------------------


def test_year_valid():
    """Test valid financial years."""

    validator = DataValidator()

    df = pd.DataFrame({"company_id": ["ABC"], "year": ["2024-03"]})

    check_year_format(validator, df, "profitandloss")

    assert len(validator.failures) == 0


# -------------------------------------------------
# Year Invalid
# -------------------------------------------------


def test_year_invalid():
    """Test invalid financial years."""

    validator = DataValidator()

    df = pd.DataFrame({"company_id": ["ABC"], "year": ["202403"]})

    check_year_format(validator, df, "profitandloss")

    assert len(validator.failures) == 1
