"""Tests for ETL normalization utilities."""

from src.etl.normaliser import normalize_year, normalize_ticker

# ======================================================
# Year Normalization Tests (10)
# ======================================================


def test_year_2024():
    """Test normalization of the year 2024."""
    assert normalize_year("2024") == "2024-03"


def test_year_2023():
    """Test normalization of the year 2023."""
    assert normalize_year("2023") == "2023-03"


def test_year_fy24():
    """Test normalization of the FY24 format."""
    assert normalize_year("FY24") == "2024-03"


def test_year_fy23():
    """Test normalization of the FY23 format."""
    assert normalize_year("FY23") == "2023-03"


def test_year_spaces():
    """Test normalization of years with surrounding spaces."""
    assert normalize_year(" 2024 ") == "2024-03"


def test_year_integer():
    """Test normalization of integer year values."""
    assert normalize_year(2024) == "2024-03"


def test_year_invalid():
    """Test handling of an invalid year."""
    assert normalize_year("abcd") == "PARSE_ERROR"


def test_year_none():
    """Test handling of a None year."""
    assert normalize_year(None) == "PARSE_ERROR"


def test_year_empty():
    """Test handling of an empty year."""
    assert normalize_year("") == "PARSE_ERROR"


def test_year_fy2024():
    """Test handling of an invalid FY2024 format."""
    assert normalize_year("FY2024") == "PARSE_ERROR"


# ======================================================
# Ticker Normalization Tests (10)
# ======================================================


def test_ticker_tcs():
    """Test normalization of the TCS ticker."""
    assert normalize_ticker("tcs") == "TCS"


def test_ticker_reliance():
    """Test normalization of the Reliance ticker."""
    assert normalize_ticker("Reliance") == "RELIANCE"


def test_ticker_axisbank():
    """Test normalization of the Axis Bank ticker."""
    assert normalize_ticker("axisbank") == "AXISBANK"


def test_ticker_bajaj():
    """Test normalization of the Bajaj Auto ticker."""
    assert normalize_ticker("bajaj-auto") == "BAJAJ-AUTO"


def test_ticker_hal():
    """Test normalization of the HAL ticker."""
    assert normalize_ticker(" hal ") == "HAL"


def test_ticker_upper():
    """Test normalization of uppercase tickers."""
    assert normalize_ticker("INFY") == "INFY"


def test_ticker_numeric():
    """Test normalization of numeric tickers."""
    assert normalize_ticker("123") == "123"


def test_ticker_empty():
    """Test normalization of an empty ticker."""
    assert normalize_ticker("") == ""


def test_ticker_none():
    """Test handling of a None ticker."""
    assert normalize_ticker(None) is None


def test_ticker_ltim():
    """Test normalization of the LTIM ticker."""
    assert normalize_ticker("ltim") == "LTIM"
