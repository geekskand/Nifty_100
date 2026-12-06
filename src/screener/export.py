"""Screener export utilities.

This module exports stock screener results to supported file formats.
"""

import sqlite3
from pathlib import Path

import pandas as pd
from engine import apply_filters, load_config
from openpyxl.styles import Font, PatternFill

DB_PATH = Path("/Users/chitranjansahu/nifty100_project/Database/nifty100.db")

OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

# Load screener presets
config = load_config()

green_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")

red_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")

bold_font = Font(bold=True)

# Load Financial Ratios
conn = sqlite3.connect(DB_PATH)

query = """
SELECT *
FROM financial_ratios
"""

df = pd.read_sql(query, conn)

conn.close()

# Keep latest year only
df = df.sort_values("year").groupby("company_id").tail(1).reset_index(drop=True)

output_file = OUTPUT_DIR / "screener_output.xlsx"

with pd.ExcelWriter(output_file, engine="openpyxl") as writer:

    for preset_name, rules in config.items():

        result = apply_filters(df.copy(), rules)

        # Sort by Composite Score
        result = result.sort_values(by="composite_quality_score", ascending=False)

        result.to_excel(writer, sheet_name=preset_name, index=False)

        worksheet = writer.sheets[preset_name]

        # -----------------------------
        # Bold Header
        # -----------------------------
        for cell in worksheet[1]:
            cell.font = bold_font

        # -----------------------------
        # Freeze Header
        # -----------------------------
        worksheet.freeze_panes = "A2"

        # -----------------------------
        # Auto Fit Columns
        # -----------------------------
        for column_cells in worksheet.columns:

            length = max(
                len(str(cell.value)) if cell.value is not None else 0
                for cell in column_cells
            )

            worksheet.column_dimensions[column_cells[0].column_letter].width = (
                length + 2
            )

        # -----------------------------
        # Find Required Columns
        # -----------------------------
        headers = {cell.value: cell.column for cell in worksheet[1]}

        roe_col = headers.get("return_on_equity_pct")
        de_col = headers.get("debt_to_equity")

        # -----------------------------
        # Apply Cell Colours
        # -----------------------------
        for row in range(2, worksheet.max_row + 1):

            if roe_col:

                cell = worksheet.cell(row=row, column=roe_col)

                if cell.value is not None:

                    if cell.value >= 15:
                        cell.fill = green_fill
                    else:
                        cell.fill = red_fill

            if de_col:

                cell = worksheet.cell(row=row, column=de_col)

                if cell.value is not None:

                    if cell.value <= 1:
                        cell.fill = green_fill
                    else:
                        cell.fill = red_fill

        print(f"{preset_name:<25} {len(result)} companies")

print("\nWorkbook Saved Successfully!")
print(f"Location: {output_file}")
