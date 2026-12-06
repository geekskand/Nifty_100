"""PDF tearsheet generator.

This module generates comprehensive PDF tearsheets for individual
companies, including financial charts, KPIs, balance sheets,
cash flow summaries, and qualitative insights.
"""

import sqlite3
from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import A4

from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
    Image,
    PageBreak,
)

# ---------------------------------------------------------
# Paths
# ---------------------------------------------------------

BASE_DIR = Path("/Users/chitranjansahu/nifty100_project")

DB_PATH = BASE_DIR / "Database" / "nifty100.db"

OUTPUT_DIR = BASE_DIR / "output" / "tearsheets"
CHART_DIR = OUTPUT_DIR / "charts"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CHART_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------
# ReportLab Styles
# ---------------------------------------------------------

styles = getSampleStyleSheet()

TITLE_STYLE = styles["Heading1"]
TITLE_STYLE.alignment = TA_CENTER
TITLE_STYLE.textColor = colors.white

HEADING = styles["Heading2"]

BODY = styles["BodyText"]

# ---------------------------------------------------------
# Database
# ---------------------------------------------------------

conn = sqlite3.connect(DB_PATH)

financial = pd.read_sql(
    "SELECT * FROM financial_ratios",
    conn,
)

companies = pd.read_sql(
    "SELECT * FROM companies",
    conn,
)

pros = pd.read_sql(
    "SELECT * FROM prosandcons",
    conn,
)

cashflow = pd.read_sql(
    "SELECT * FROM cashflow",
    conn,
)

balance = pd.read_sql(
    "SELECT * FROM balancesheet",
    conn,
)

profit = pd.read_sql(
    "SELECT * FROM profitandloss",
    conn,
)

# ---------------------------------------------------------
# Capital Allocation
# ---------------------------------------------------------

capital_path = (
    BASE_DIR
    / "reports"
    / "capital_allocation.csv"
)

if capital_path.exists():
    capital = pd.read_csv(capital_path)
else:
    capital = pd.DataFrame()

print("✓ Database Loaded")

# ---------------------------------------------------------
# Utility Functions
# ---------------------------------------------------------

def latest_company(df, company):
    """Return the latest financial record for a company."""

    temp = (
        df[df.company_id == company]
        .sort_values("year")
    )

    if len(temp) == 0:
        return None

    return temp.iloc[-1]


def company_history(df, company):
    """Return historical financial records for a company."""

    return (
        df[df.company_id == company]
        .sort_values("year")
        .copy()
    )


# ---------------------------------------------------------
# Revenue Chart
# ---------------------------------------------------------

def revenue_chart(company):
    """Generate the revenue trend chart."""
    
    data = company_history(profit, company)


    if data.empty:
        return None

    plt.figure(figsize=(4,3))

    plt.bar(
        data["year"],
        data["sales"],
    )

    plt.xticks(rotation=90)

    plt.title("Revenue")

    plt.tight_layout()

    file = CHART_DIR / f"{company}_revenue.png"

    plt.savefig(file)

    plt.close()

    return file


# ---------------------------------------------------------
# Net Profit Chart
# ---------------------------------------------------------

def profit_chart(company):
    """Generate the profit trend chart."""

    data = company_history(profit, company)

    if data.empty:
        return None

    plt.figure(figsize=(4,3))

    plt.bar(
        data["year"],
        data["net_profit"],
    )

    plt.xticks(rotation=90)

    plt.title("Net Profit")

    plt.tight_layout()

    file = CHART_DIR / f"{company}_profit.png"

    plt.savefig(file)

    plt.close()

    return file


# ---------------------------------------------------------
# ROE / ROCE Chart
# ---------------------------------------------------------

def roe_roce_chart(company):
    """Generate the ROE and ROCE comparison chart."""

    data = company_history(financial, company)

    if data.empty:
        return None
        
    plt.figure(figsize=(7,3))

    plt.plot(
        data["year"],
        data["return_on_equity_pct"],
        marker="o",
        label="ROE",
    )

    plt.plot(
        data["year"],
        data["return_on_capital_employed_pct"],
        marker="s",
        label="ROCE",
    )

    plt.xticks(rotation=90)

    plt.legend()

    plt.tight_layout()

    file = CHART_DIR / f"{company}_roe.png"

    plt.savefig(file)

    plt.close()

    return file


# ---------------------------------------------------------
# Balance Sheet Chart
# ---------------------------------------------------------

def balance_chart(company):
    """Generate the balance sheet composition chart."""
    
    data = company_history(balance, company)
    
    if data.empty:
        return None
        
    plt.figure(figsize=(7,3))

    plt.bar(
        data["year"],
        data["equity_capital"],
        label="Equity",
    )

    plt.bar(
        data["year"],
        data["borrowings"],
        bottom=data["equity_capital"],
        label="Borrowings",
    )

    plt.bar(
        data["year"],
        data["other_liabilities"],
        bottom=(
            data["equity_capital"]
            + data["borrowings"]
        ),
        label="Other",
    )

    plt.legend()

    plt.xticks(rotation=90)

    plt.tight_layout()

    file = CHART_DIR / f"{company}_balance.png"

    plt.savefig(file)

    plt.close()

    return file


# ---------------------------------------------------------
# Cash Flow Waterfall
# ---------------------------------------------------------

def cashflow_chart(company):
    """Generate the cash flow chart."""

    row = latest_company(cashflow, company)

    if row is None:
        return None

    values = [
        row.operating_activity,
        row.investing_activity,
        row.financing_activity,
        row.net_cash_flow,
    ]

    labels = [
        "CFO",
        "CFI",
        "CFF",
        "Net",
    ]

    plt.figure(figsize=(5,3))

    plt.bar(labels, values)

    plt.title("Cash Flow")

    plt.tight_layout()

    file = CHART_DIR / f"{company}_cashflow.png"

    plt.savefig(file)

    plt.close()

    return file


print("✓ Chart Functions Ready")


# =========================================================
# KPI Tiles
# =========================================================

def build_kpi_tiles(company):
    """Build KPI summary tiles for a company."""

    row = latest_company(financial, company)

    if row is None:
        return None

    kpis = [

        ["ROE",
         f"{row.return_on_equity_pct:.2f}%"],

        ["ROCE",
         f"{row.return_on_capital_employed_pct:.2f}%"],

        ["PE",
         f"{row.pe_ratio:.2f}"],

        ["Debt / Equity",
         f"{row.debt_to_equity:.2f}"],

        ["Revenue CAGR",
         f"{row.revenue_cagr_5yr:.2f}%"],

        ["Quality Score",
         f"{row.composite_quality_score:.2f}"]

    ]

    table = Table(kpis, colWidths=2*inch)

    table.setStyle(

        TableStyle([

            ("BACKGROUND",(0,0),(-1,-1),colors.whitesmoke),

            ("GRID",(0,0),(-1,-1),0.5,colors.grey),

            ("BOX",(0,0),(-1,-1),1,colors.black),

            ("ALIGN",(0,0),(-1,-1),"CENTER"),

            ("VALIGN",(0,0),(-1,-1),"MIDDLE"),

            ("FONTNAME",(0,0),(-1,-1),"Helvetica-Bold"),

            ("BOTTOMPADDING",(0,0),(-1,-1),12),

            ("WORDWRAP",(0,0),(-1,-1),True)

        ])

    )

    return table


# =========================================================
# Header
# =========================================================

def build_header(company):
    """Build the report header section."""

    info = companies[
        companies["id"] == company
    ]

    if info.empty:
        company_name = company
        description = ""
    else:
        company_name = info.iloc[0]["company_name"]
        description = info.iloc[0]["about_company"]
    title = Paragraph(
        f'<font color="white"><b>{company_name}</b><br/>{company}<br/><br/><font size="9">{description}</font></font>',
        TITLE_STYLE,
     )

    header = Table(

        [[title]],

        colWidths=[7.2*inch]

    )

    header.setStyle(

        TableStyle([

            ("BACKGROUND",(0,0),(-1,-1),colors.darkblue),

            ("ALIGN",(0,0),(-1,-1),"CENTER"),

            ("VALIGN",(0,0),(-1,-1),"MIDDLE"),

            ("BOTTOMPADDING",(0,0),(-1,-1),15),

            ("TOPPADDING",(0,0),(-1,-1),15)

        ])

    )

    return header


# =========================================================
# Revenue & Profit Charts
# =========================================================

def build_financial_charts(company):
    """Build the financial chart section."""

    revenue = revenue_chart(company)

    profit = profit_chart(company)

    if revenue is None or profit is None:
        return Paragraph(
            "Financial chart data not available.",
            BODY
        )

    left = Image(str(revenue))

    right = Image(str(profit))

    left.drawHeight = 3*inch
    left.drawWidth = 3.2*inch

    right.drawHeight = 3*inch
    right.drawWidth = 3.2*inch

    charts = Table(

        [[left,right]],

        colWidths=[3.4*inch,3.4*inch]

    )

    charts.setStyle(

        TableStyle([

            ("ALIGN",(0,0),(-1,-1),"CENTER")

        ])

    )

    return charts


# =========================================================
# ROE ROCE Chart
# =========================================================

def build_roe_chart(company):
    """Build the ROE and ROCE chart section."""

    file = roe_roce_chart(company)

    if file is None:
        return Paragraph(
            "ROE / ROCE chart not available.",
            BODY
        )

    chart = Image(str(file))

    chart.drawWidth = 6.8*inch
    chart.drawHeight = 3.2*inch

    return chart


# =========================================================
# PAGE 1
# =========================================================

def build_page1(story, company):
    """Build the first page of the tearsheet."""

    story.append(

        build_header(company)

    )

    story.append(

        Spacer(1,0.25*inch)

    )

    story.append(

        build_kpi_tiles(company)

    )

    story.append(

        Spacer(1,0.3*inch)

    )

    story.append(

        build_financial_charts(company)

    )

    story.append(

        Spacer(1,0.3*inch)

    )

    story.append(

        build_roe_chart(company)

    )

    story.append(

        PageBreak()

    )

# =========================================================
# Pros & Cons
# =========================================================
def get_pros_cons(company):
    """Return the pros and cons for a company."""

    row = pros[pros["company_id"] == company]

    if row.empty:
        return [], []

    pros_text = row.iloc[0]["pros"]
    cons_text = row.iloc[0]["cons"]

    # Split by newline if multiple items exist
    pros_list = []
    cons_list = []

    if pd.notna(pros_text):
        pros_list = [x.strip() for x in str(pros_text).split("\n") if x.strip()]

    if pd.notna(cons_text):
        cons_list = [x.strip() for x in str(cons_text).split("\n") if x.strip()]

    return pros_list, cons_list
# =========================================================
# Capital Allocation Badge
# =========================================================

def capital_badge(company):
    """Return the capital allocation badge."""

    if len(capital) == 0:

        pattern = "Unknown"

    else:

        latest = (

            capital[
                capital.company_id == company
            ]

            .sort_values("year")

            .tail(1)

        )

        if len(latest)==0:

            pattern="Unknown"

        else:
            print(capital.columns.tolist())
            pattern=latest.iloc[0]["capital_Allocation"]

    color = colors.grey

    if pattern=="Reinvestor":
        color=colors.green

    elif pattern=="Shareholder Returns":
        color=colors.blue

    elif pattern=="Growth Funded by Debt":
        color=colors.orange

    elif pattern=="Distress Signal":
        color=colors.red

    elif pattern=="Mixed":
        color=colors.purple

    elif pattern=="Liquidating Assets":
        color=colors.brown

    badge=Table(

        [[Paragraph(
            f"<b>{pattern}</b>",
            BODY
        )]],

        colWidths=[2.5*inch]

    )

    badge.setStyle(

        TableStyle([

            ("BACKGROUND",(0,0),(-1,-1),color),

            ("TEXTCOLOR",(0,0),(-1,-1),colors.white),

            ("ALIGN",(0,0),(-1,-1),"CENTER"),

            ("VALIGN",(0,0),(-1,-1),"MIDDLE"),

            ("BOX",(0,0),(-1,-1),1,colors.black),

            ("BOTTOMPADDING",(0,0),(-1,-1),10),

            ("TOPPADDING",(0,0),(-1,-1),10)

        ])

    )

    return badge


# =========================================================
# Pros Section
# =========================================================

def pros_table(company):
    """Build the pros table."""

    pros_list, _ = get_pros_cons(company)

    if len(pros_list)==0:

        pros_list=["No data"]

    rows=[]

    for item in pros_list:

        rows.append([

            Paragraph(
                f"<font color='green'>✔ {item}</font>",
                BODY
            )

        ])

    table=Table(rows)

    table.setStyle(

        TableStyle([

            ("GRID",(0,0),(-1,-1),0.2,colors.lightgrey),

            ("WORDWRAP",(0,0),(-1,-1),True),

            ("BOTTOMPADDING",(0,0),(-1,-1),6)

        ])

    )

    return table


# =========================================================
# Cons Section
# =========================================================

def cons_table(company):
    """Build the cons table."""

    _, cons_list = get_pros_cons(company)

    if len(cons_list)==0:

        cons_list=["No data"]

    rows=[]

    for item in cons_list:

        rows.append([

            Paragraph(
                f"<font color='red'>✖ {item}</font>",
                BODY
            )

        ])

    table=Table(rows)

    table.setStyle(

        TableStyle([

            ("GRID",(0,0),(-1,-1),0.2,colors.lightgrey),

            ("WORDWRAP",(0,0),(-1,-1),True),

            ("BOTTOMPADDING",(0,0),(-1,-1),6)

        ])

    )

    return table


# =========================================================
# Page 2
# =========================================================

def build_page2(story, company):
    """Build the second page of the tearsheet."""

    story.append(Paragraph("<b>Balance Sheet Composition</b>",
                           HEADING
                          )
                )
    balance_file = balance_chart(company)
    
    if balance_file is not None:

        story.append(
            Image(
                str(balance_file),
                width=6.7* inch,
                height = 3 * inch

            )
        )
        
    else:
        story.append(
            Paragraph(
                "<b>Balance Sheet chart not available </b>",
                BODY
            )
    
        )


    story.append(

        Spacer(1,0.2*inch)

    )

    story.append(

        Paragraph(
            "<b>Cash Flow Waterfall</b>",
            HEADING
        )

    )

    cash=cashflow_chart(company)

    if cash is not None:

        story.append(

            Image(
                str(cash),
                width=5.8*inch,
                height=2.8*inch
            )

        )

    story.append(

        Spacer(1,0.2*inch)

    )

    story.append(

        Paragraph(
            "<b>Pros</b>",
            HEADING
        )

    )

    story.append(

        pros_table(company)

    )

    story.append(

        Spacer(1,0.15*inch)

    )

    story.append(

        Paragraph(
            "<b>Cons</b>",
            HEADING
        )

    )

    story.append(

        cons_table(company)

    )

    story.append(

        Spacer(1,0.25*inch)

    )

    story.append(

        Paragraph(
            "<b>Capital Allocation</b>",
            HEADING
        )

    )

    story.append(

        capital_badge(company)

    )


# =========================================================
# Generate PDF
# =========================================================

def create_tearsheet(company):
    """Generate the PDF tearsheet for a company."""

    pdf = OUTPUT_DIR / f"{company}.pdf"

    doc = SimpleDocTemplate(

        str(pdf),

        pagesize=A4

    )

    story=[]

    build_page1(

        story,

        company

    )

    build_page2(

        story,

        company

    )
    print("Revenue :", revenue_chart(company))
    print("Profit  :", profit_chart(company))
    print("Balance :", balance_chart(company))
    print("ROE     :", roe_roce_chart(company))
    print("Cashflow:", cashflow_chart(company))

    doc.build(story)

    print(f"✓ {company}.pdf Generated")


# =========================================================
# Testing
# =========================================================
skipped =[]

for company in sorted(financial["company_id"].unique()):

    history = company_history(profit,company)

    #skip if less then 3 year of data 
    if len(history)< 3 :
       print(f"Skipping {company} (Less than 3 years of data)")
       skipped.append(company)
       continue
    

    print(f"Generating: {company}")

    create_tearsheet(company)

# Save skipped companies
ROOT_OUTPUT_DIR = BASE_DIR / "output"
ROOT_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

pd.DataFrame({"ticker": skipped}).to_csv(
    ROOT_OUTPUT_DIR / "skipped_tearsheets.csv",
    index=False
)

print("=" * 60)
print("All Company Tearsheets Generated Successfully")
print("=" * 60)
print("="*60)

print("Test PDFs Generated Successfully")

print("="*60)


# =========================================================
# Batch Generation (Optional)
# =========================================================

"""
for company in sorted(financial.company_id.unique()):

    create_tearsheet(company)

print("✓ All Company Tearsheets Generated")
"""

conn.close()
