"""Data cleaning utilities.

This module provides functions for cleaning and preprocessing datasets
before loading them into the database.
"""

from loader import load_all_datasets


def clean_data(df, name, subset_cols=None):
    """Clean and preprocess a dataset."""

    print(f"\nCleaning {name}")
    print("Before:", len(df))

    if subset_cols:

        duplicate_count = df.duplicated(subset=subset_cols).sum()

        print("Duplicate Rows:", duplicate_count)

        # Display first few rows
        print("\nFirst 10 Company-Year Rows:")
        print(df[subset_cols].head(10))

        # Display duplicate groups
        print("\nTop Duplicate Groups:")
        print(df.groupby(subset_cols).size().sort_values(ascending=False).head(10))

        # Remove duplicate rows
        df = df.drop_duplicates(subset=subset_cols)

    else:

        duplicate_count = df.duplicated().sum()

        print("Duplicate Rows:", duplicate_count)

        df = df.drop_duplicates()

    # ---------------------------------
    # Remove TTM rows
    # ---------------------------------
    if "year" in df.columns:
        df = df[df["year"] != "TTM"]

    print("After:", len(df))

    return df


if __name__ == "__main__":

    data = load_all_datasets()

    processed_path = "/Users/chitranjansahu/nifty100_project/data/processed"

    # Specify duplicate keys
    duplicate_keys = {
        "companies": ["id"],
        "profitandloss": ["company_id", "year"],
        "balancesheet": ["company_id", "year"],
        "cashflow": ["company_id", "year"],
        "market_cap": ["company_id", "year"],
    }

    # Clean datasets
    for dataset_name, keys in duplicate_keys.items():

        if dataset_name in data:

            data[dataset_name] = clean_data(data[dataset_name], dataset_name, keys)

    # Save cleaned datasets
    for name, df in data.items():

        output_file = f"{processed_path}/{name}.csv"

        df.to_csv(output_file, index=False)

        print(f"Saved {name} -> {output_file}")
