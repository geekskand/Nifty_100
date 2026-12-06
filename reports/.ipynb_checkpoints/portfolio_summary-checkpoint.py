"""Portfolio summary report generator.

This module generates a PDF portfolio summary containing key financial
metrics, performance trends, and company insights.
"""

import os
import sqlite3
import pandas as pd

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    Table,
    TableStyle,
)

from reportlab.lib import colors

# -----------------------------
# Styles
# -----------------------------
styles = getSampleStyleSheet()

TITLE = styles["Heading1"]
HEAD = styles["Heading2"]
BODY = styles["BodyText"]

# -----------------------------
# Database
# -----------------------------
DB_PATH = "Database/nifty100.db"

conn = sqlite3.connect(DB_PATH)

companies = pd.read_sql("SELECT * FROM companies", conn)
sectors = pd.read_sql("SELECT * FROM sectors", conn)
ratios = pd.read_sql("SELECT * FROM financial_ratios", conn)

OUTPUT_DIR = "reports/portfolio"
os.makedirs(OUTPUT_DIR, exist_ok=True)
data = (
    ratios
    .merge(
        companies,
        left_on="company_id",
        right_on="id",
        how="left",
    )
    .merge(
        sectors,
        on="company_id",
        how="left",
    )
)

print(f"Total records: {len(data)}")
print(f"Companies: {data['company_id'].nunique()}")

def trend_arrow(current, previous):
    """Return a trend indicator.

    ↑ : Improved
    ↓ : Declined
    → : Flat (within ±2%).
    """
    if pd.isna(current) or pd.isna(previous):
        return "-"

    if previous == 0:
        return "→"

    pct = ((current - previous) / abs(previous)) * 100

    if pct > 2:
        return "↑"
    elif pct < -2:
        return "↓"
    else:
        return "→"


def build_kpi_table(history):
    """Build the KPI summary table from historical financial data."""
    latest = history.iloc[-1]

    previous = history.iloc[-2] if len(history) >= 2 else latest

    rows = [
        [
            "Metric",
            "Value",
            "Trend"
        ]
    ]

    metrics = [
        ("ROE", "return_on_equity_pct"),
        ("ROCE", "return_on_capital_employed_pct"),
        ("Net Margin", "net_profit_margin_pct"),
        ("Revenue CAGR", "revenue_cagr_5yr"),
        ("PE Ratio", "pe_ratio"),
        ("Quality Score", "composite_quality_score"),
    ]

    for name, col in metrics:

        current = latest[col]
        old = previous[col]

        arrow = trend_arrow(current, old)

        value = "-" if pd.isna(current) else f"{current:.2f}"

        rows.append(
            [
                name,
                value,
                arrow
            ]
        )

    return rows

# Keep complete history for trend calculation
history = (
    ratios
    .merge(
        companies,
        left_on="company_id",
        right_on="id",
        how="left"
    )
    .merge(
        sectors,
        on="company_id",
        how="left"
    )
)

#debug point 
# 👇 Add this block here
master_companies = set(companies["id"])
ratio_companies = set(ratios["company_id"])
sector_companies = set(sectors["company_id"])

print("Missing from companies:")
print(sorted(ratio_companies - master_companies))

print()

print("Missing from sectors:")
print(sorted(ratio_companies - sector_companies))

# Then continue with the rest of your code
portfolio_data = (
    history
    .sort_values(["company_id", "year"])
    .drop_duplicates(subset=["company_id"], keep="last")
)


print(f"History rows: {len(history)}")
print(f"Portfolio companies: {portfolio_data['company_id'].nunique()}")
# Keep only the latest record for each company
portfolio_data = (
    history
    .sort_values(["company_id", "year"])
    .drop_duplicates(subset=["company_id"], keep="last")
)

print(f"History rows: {len(history)}")
print(f"Portfolio companies: {portfolio_data['company_id'].nunique()}")



def create_portfolio_summary():
    """Generate the portfolio summary PDF report."""

    pdf_path = os.path.join(
        OUTPUT_DIR,
        "portfolio_summary.pdf"
    )

    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4
    )

    story = []

    valid_portfolio = portfolio_data[
        portfolio_data["company_name"].notna()
        ].copy()

    companies_sorted=sorted(valid_portfolio["company_id"].unique()

    )

    total = len(companies_sorted)

    for index, company in enumerate(companies_sorted):
        company_history = (
            history[
                history["company_id"] == company
            ]
            .sort_values("year")
        )

        if company_history.empty:
            continue
            
        latest = company_history.iloc[-1]

        if pd.isna(latest["company_name"]):
            print(f"skipping {company} (missing company information)")
            continue

        company_history = (
            history[
                history["company_id"] == company
            ]
            .sort_values("year")
        )

        latest = company_history.iloc[-1]

        # -------------------------
        # Company Title
        # -------------------------
        story.append(
            Paragraph(
                latest["company_name"],
                TITLE
            )
        )

        story.append(
            Paragraph(
                f"<b>Ticker:</b> {company}",
                BODY
            )
        )

        story.append(
            Paragraph(
                f"<b>Sector:</b> {latest['broad_sector']}",
                BODY
            )
        )

        story.append(Spacer(1,12))

        # -------------------------
        # KPI Table
        # -------------------------

        kpi = build_kpi_table(company_history)

        table = Table(
            kpi,
            colWidths=[220,100,80]
        )

        table.setStyle(TableStyle([

            ("BACKGROUND",(0,0),(-1,0),colors.darkblue),
            ("TEXTCOLOR",(0,0),(-1,0),colors.white),

            ("GRID",(0,0),(-1,-1),0.5,colors.black),

            ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),

            ("BOTTOMPADDING",(0,0),(-1,0),8),

            ("ALIGN",(1,1),(-1,-1),"CENTER"),

        ]))

        story.append(table)

        story.append(Spacer(1,18))

        # -------------------------
        # About Company
        # -------------------------

        story.append(
            Paragraph(
                "<b>About Company</b>",
                HEAD
            )
        )

        about = latest["about_company"]

        if pd.isna(about):
            about = "Information not available."

        story.append(
            Paragraph(
                about,
                BODY
            )
        )

        story.append(Spacer(1,18))

        # -------------------------
        # Website
        # -------------------------

        website = latest["website"]

        if pd.notna(website):

            story.append(
                Paragraph(
                    f"<b>Website:</b> {website}",
                    BODY
                )
            )

        # -------------------------
        # Page Break
        # -------------------------

        if index != total-1:
            story.append(PageBreak())

    doc.build(story)

    print(f"\nPortfolio Summary Created")

    print(pdf_path)

if __name__ == "__main__":
    create_portfolio_summary()
