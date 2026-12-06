"""Data validation utilities.

This module validates datasets before loading them into the database
by checking data quality, integrity, and business rules.
"""
import pandas as pd
import re
from src.etl.loader import load_all_datasets


class DataValidator:
    """Validate datasets and record data quality issues."""

    def __init__(self):
        """Initialize the validator."""
        self.failures = []

    def log_failure(self, company_id, field, issue, severity):
        """Record a validation failure."""

        self.failures.append(
            {
                "company_id": company_id,
                "field": field,
                "issue": issue,
                "severity": severity,
            }
        )

    def save_failures(self):
        """Save validation failures to a report."""

        df = pd.DataFrame(self.failures)

        df.to_csv("validation_failures.csv", index=False)

        print(f"\nValidation report saved " f"({len(df)} issues found)")


# Company Pk uniqueness
def check_company_uniqueness(validator, companies):
    """Check for duplicate company identifiers."""

    duplicates = companies[companies["id"].duplicated()]

    for _, row in duplicates.iterrows():

        validator.log_failure(row["id"], "id", "Duplicate company id", "CRITICAL")


# Anual pk Uniqueness
def check_annual_uniqueness(validator, df, table_name):
    """Check for duplicate company-year records."""

    duplicates = df[df.duplicated(subset=["company_id", "year"])]

    for _, row in duplicates.iterrows():

        validator.log_failure(
            row["company_id"], table_name, "Duplicate company-year", "CRITICAL"
        )


# Foreign Key integrity
def check_fk_integrity(validator, child_df, companies, table_name):
    """Validate foreign key integrity."""

    valid_ids = set(companies["id"])

    invalid_rows = child_df[~child_df["company_id"].isin(valid_ids)]

    for _, row in invalid_rows.iterrows():

        validator.log_failure(
            row["company_id"], table_name, "Foreign key violation", "CRITICAL"
        )


# Balance Sheet Check


def check_balance_sheet(validator, balancesheet):
    """Validate balance sheet consistency."""

    for _, row in balancesheet.iterrows():

        assets = row["total_assets"]
        liabilities = row["total_liabilities"]

        if assets == 0:
            continue

        diff = abs(assets - liabilities) / assets

        if diff > 0.01:

            validator.log_failure(
                row["company_id"], "balancesheet", "Assets != Liabilities", "WARNING"
            )


# 05 opm Cros check
def check_opm(validator, pl):
    """Validate operating profit margin values."""

    for _, row in pl.iterrows():

        sales = row["sales"]

        if sales == 0:
            continue

        calc_opm = (row["operating_profit"] / sales) * 100

        diff = abs(calc_opm - row["opm_percentage"])

        if diff > 1:

            validator.log_failure(
                row["company_id"], "opm_percentage", "OPM mismatch", "WARNING"
            )


# positive sales
def check_positive_sales(validator, pl):
    """Check that sales values are positive."""

    invalid = pl[pl["sales"] <= 0]

    for _, row in invalid.iterrows():

        validator.log_failure(row["company_id"], "sales", "Sales <= 0", "WARNING")


# year formate


def check_year_format(validator, df, table_name):
    """Validate the financial year format."""

    pattern = r"^\d{4}-\d{2}$"

    for _, row in df.iterrows():

        year = str(row["year"])

        if not re.match(pattern, year):

            validator.log_failure(
                row["company_id"], table_name, "Invalid year format", "CRITICAL"
            )


# main function


if __name__ == "__main__":

    data = load_all_datasets()

    validator = DataValidator()

    check_company_uniqueness(validator, data["companies"])

    check_annual_uniqueness(validator, data["profitandloss"], "profitandloss")

    check_annual_uniqueness(validator, data["balancesheet"], "balancesheet")

    check_annual_uniqueness(validator, data["cashflow"], "cashflow")

    check_fk_integrity(
        validator, data["profitandloss"], data["companies"], "profitandloss"
    )

    check_balance_sheet(validator, data["balancesheet"])

    check_opm(validator, data["profitandloss"])

    check_positive_sales(validator, data["profitandloss"])

    validator.save_failures()
