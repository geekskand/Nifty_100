"""Sector analysis report generator.

This module creates PDF reports for sector-level financial analysis.
"""

import os
import sqlite3

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

styles = getSampleStyleSheet()
TITLE = styles["Heading1"]
HEAD = styles["Heading2"]
BODY = styles["BodyText"]


DB_PATH = "Database/nifty100.db"

conn = sqlite3.connect(DB_PATH)

companies = pd.read_sql("SELECT * FROM companies", conn)
sectors = pd.read_sql("SELECT * FROM sectors", conn)
ratios = pd.read_sql("SELECT * FROM financial_ratios", conn)

OUTPUT_DIR = "output/sector"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Keep only the latest year's financial ratios for each company
latest_ratios = ratios.sort_values("year").groupby("company_id", as_index=False).tail(1)

data = sectors.merge(companies, left_on="company_id", right_on="id", how="left").merge(
    latest_ratios, on="company_id", how="left"
)


def create_sector_report(sector_name):
    """Generate a PDF report for the specified sector."""
    sector_df = data[data["broad_sector"] == sector_name].copy()

    if sector_df.empty:
        return

    filename = os.path.join(OUTPUT_DIR, f"{sector_name.replace(' ', '_')}_report.pdf")

    doc = SimpleDocTemplate(filename, pagesize=A4)
    story = []

    # Title
    story.append(Paragraph(f"{sector_name} Sector Report", TITLE))
    story.append(Spacer(1, 12))

    # Summary
    story.append(Paragraph(f"<b>Total Companies:</b> {len(sector_df)}", BODY))
    story.append(Spacer(1, 12))

    # Median KPIs
    metrics = [
        ("Median ROE", "return_on_equity_pct"),
        ("Median ROCE", "return_on_capital_employed_pct"),
        ("Median Net Profit Margin", "net_profit_margin_pct"),
        ("Median Operating Margin", "operating_profit_margin_pct"),
        ("Median Revenue CAGR", "revenue_cagr_5yr"),
        ("Median PE", "pe_ratio"),
        ("Median PB", "pb_ratio"),
        ("Median Quality Score", "composite_quality_score"),
    ]

    summary = [["Metric", "Value"]]

    for label, col in metrics:
        value = sector_df[col].median()
        summary.append([label, f"{value:.2f}" if pd.notna(value) else "-"])

    summary_table = Table(summary, colWidths=[250, 120])
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (1, 1), (-1, -1), "CENTER"),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
            ]
        )
    )

    story.append(summary_table)
    story.append(Spacer(1, 20))

    # Company metrics table
    company_table = [
        ["Company", "ROE", "ROCE", "NPM", "OPM", "Rev CAGR", "PE", "Quality"]
    ]

    for _, row in sector_df.sort_values("company_name").iterrows():
        company_table.append(
            [
                row["company_name"],
                (
                    f"{row['return_on_equity_pct']:.1f}"
                    if pd.notna(row["return_on_equity_pct"])
                    else "-"
                ),
                (
                    f"{row['return_on_capital_employed_pct']:.1f}"
                    if pd.notna(row["return_on_capital_employed_pct"])
                    else "-"
                ),
                (
                    f"{row['net_profit_margin_pct']:.1f}"
                    if pd.notna(row["net_profit_margin_pct"])
                    else "-"
                ),
                (
                    f"{row['operating_profit_margin_pct']:.1f}"
                    if pd.notna(row["operating_profit_margin_pct"])
                    else "-"
                ),
                (
                    f"{row['revenue_cagr_5yr']:.1f}"
                    if pd.notna(row["revenue_cagr_5yr"])
                    else "-"
                ),
                f"{row['pe_ratio']:.1f}" if pd.notna(row["pe_ratio"]) else "-",
                (
                    f"{row['composite_quality_score']:.1f}"
                    if pd.notna(row["composite_quality_score"])
                    else "-"
                ),
            ]
        )

    table = Table(company_table, repeatRows=1)

    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
            ]
        )
    )

    story.append(table)

    doc.build(story)

    print(f"Generated: {filename}")


for sector in sorted(data["broad_sector"].dropna().unique()):
    create_sector_report(sector)

print("\nAll sector reports generated successfully.")
