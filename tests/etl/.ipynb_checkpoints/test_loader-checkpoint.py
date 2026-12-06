"""Tests for the ETL loader."""

import pandas as pd

from src.etl.loader import (
    BASE_DIR,
    CORE_FILES,
    SUPPORTING_FILES,
    load_core_dataset,
    load_supporting_dataset,
    load_all_datasets,
)

# -------------------------------------------------
# Folder Exists
# -------------------------------------------------


def test_base_directory_exists():
    """Test that the base directory exists."""
    assert BASE_DIR.exists()


# -------------------------------------------------
# Core File Count
# -------------------------------------------------


def test_core_file_count():
    """Test the number of supporting dataset files."""
    assert len(CORE_FILES) == 7


# -------------------------------------------------
# Supporting File Count
# -------------------------------------------------


def test_supporting_file_count():
    """Test the number of supporting dataset files."""
    assert len(SUPPORTING_FILES) == 5


# -------------------------------------------------
# Load Companies Dataset
# -------------------------------------------------


def test_load_companies():
    """Test loading the company dataset."""

    df = load_core_dataset(CORE_FILES["companies"])

    assert isinstance(df, pd.DataFrame)
    assert not df.empty


# -------------------------------------------------
# Load Profit & Loss
# -------------------------------------------------


def test_load_profitandloss():
    """Test loading the profit and loss dataset."""

    df = load_core_dataset(CORE_FILES["profitandloss"])

    assert not df.empty


# -------------------------------------------------
# Load Balance Sheet
# -------------------------------------------------


def test_load_balancesheet():
    """Test loading the balance sheet dataset."""

    df = load_core_dataset(CORE_FILES["balancesheet"])

    assert not df.empty


# -------------------------------------------------
# Load Cash Flow
# -------------------------------------------------


def test_load_cashflow():
    """Test loading the cash flow dataset."""

    df = load_core_dataset(CORE_FILES["cashflow"])

    assert not df.empty


# -------------------------------------------------
# Load Stock Prices
# -------------------------------------------------


def test_load_stock_price():
    """Test loading the stock price dataset."""

    df = load_supporting_dataset(SUPPORTING_FILES["stock_price"])

    assert not df.empty


# -------------------------------------------------
# Load All Datasets
# -------------------------------------------------


def test_load_all_datasets():
    """Test loading all datasets."""

    datasets = load_all_datasets()

    assert isinstance(datasets, dict)

    assert len(datasets) == (len(CORE_FILES) + len(SUPPORTING_FILES))


# -------------------------------------------------
# Dataset Type Check
# -------------------------------------------------


def test_dataset_types():
    """Test the data types of loaded datasets."""

    datasets = load_all_datasets()

    for df in datasets.values():

        assert isinstance(df, pd.DataFrame)
