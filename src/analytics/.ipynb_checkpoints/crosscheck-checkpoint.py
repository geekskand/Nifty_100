"""Financial ratio cross-check utilities.

This module compares calculated financial ratios with source values
and records significant differences.
"""

from pathlib import Path
from datetime import datetime

# ----------------------------------------
# Output Folder
# ----------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = PROJECT_ROOT / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = OUTPUT_DIR / "ratio_edge_cases.log"


def log_difference(company_id, year, ratio, calculated, source):
    """Log significant differences between calculated and source values."""

    difference = abs(calculated - source)

    if difference <= 5:
        return

    with open(LOG_FILE, "a") as file:

        file.write(
            f"{datetime.now()},"
            f"{company_id},"
            f"{year},"
            f"{ratio},"
            f"Calculated={calculated},"
            f"Source={source},"
            f"Difference={difference:.2f}\n"
        )
