# Nifty100 Financial Intelligence Platform

## Analyst Guide

Version: 1.0

Prepared By:

**Chitranjan Sahu**

M.Tech (Computer Science & Technology)

IIEST SHIBPUR
---

### Project Overview

The Nifty100 Financial Intelligence Platform is an end-to-end stock market analytics system developed to analyze the financial performance of companies listed in the Nifty 100 index. The platform automates data ingestion, computes financial ratios and KPIs, provides interactive dashboards through Streamlit, exposes REST APIs using FastAPI, and generates company tearsheets for investment analysis.

Technology Stack

- Python
- SQLite
- Streamlit
- FastAPI
- Pandas
- Plotly
- Pytest


# System Architecture

The platform consists of five major modules.

1. ETL Pipeline
2. Financial Ratio Engine
3. SQLite Database
4. FastAPI Backend
5. Streamlit Dashboard

#workflow :images/workflow.png

# Streamlit Dashboard

The Streamlit dashboard provides an interactive interface for financial analysis.

Dashboard Pages

Home

Displays project overview and summary statistics.

Company Profile

Displays company fundamentals, financial statements, CAGR metrics, profitability ratios, leverage ratios, valuation metrics, and charts.

Screener

Allows users to filter companies using financial metrics such as:

• ROE
• Debt-to-Equity
• Free Cash Flow
• Revenue CAGR
• PAT CAGR
• PE Ratio

Peer Comparison

Compares companies within the same industry.

Sector Analysis

Displays sector-wise financial insights.

Capital Allocation

Shows capital allocation and investment-related metrics.

Reports

Allows access to generated PDF company tearsheets.


# Using the Screener

The screener helps analysts shortlist companies based on financial filters.

Available Filters

- Minimum ROE
- Maximum Debt-to-Equity
- Minimum Free Cash Flow
- Minimum Revenue CAGR
- Minimum PAT CAGR
- Maximum PE Ratio
- Sector

Example

Filter

ROE > 15

Debt-to-Equity < 1

Revenue CAGR > 10%

PE < 30

The dashboard instantly returns companies satisfying all selected conditions.

The screener can be used to identify fundamentally strong companies for further analysis.

# Company Profile

The Company Profile page provides detailed financial information for a selected company.

Information Available

Company Details

Sector

Market Capitalization

Financial Ratios

Return on Equity (ROE)

Return on Capital Employed (ROCE)

Debt-to-Equity Ratio

Operating Profit Margin

Valuation Metrics

PE Ratio

PB Ratio

Dividend Yield

Growth Metrics

Revenue CAGR

PAT CAGR

EPS CAGR

Historical Financial Statements

Profit & Loss

Balance Sheet

Cash Flow

Interactive Charts

Trend analysis across financial years.

# PDF Company Tearsheet

The platform automatically generates company-specific PDF reports.

Location

output/tearsheets/

Example

TCS.pdf

INFY.pdf

RELIANCE.pdf

Each tearsheet includes:

Company Summary

Financial Ratios

Growth Metrics

Cash Flow Analysis

Valuation Metrics

Charts

These reports can be shared with analysts or investors.



# FastAPI Endpoints

Base URL

http://localhost:8000/api/v1

Available APIs

GET /health

Returns API health status.

GET /companies

Returns company list.

GET /companies/{ticker}

Returns company profile.

GET /companies/{ticker}/pl

Returns Profit & Loss history.

GET /companies/{ticker}/bs

Returns Balance Sheet history.

GET /companies/{ticker}/tearsheet

Returns generated PDF tearsheet.

GET /screener

Returns filtered companies.

GET /sectors

Returns sector information.

GET /sectors/{sector}/companies

Returns companies in a selected sector.

# API Examples

Health

curl http://localhost:8000/api/v1/health

Company List

curl http://localhost:8000/api/v1/companies

Company Details

curl http://localhost:8000/api/v1/companies/TCS

Profit & Loss

curl http://localhost:8000/api/v1/companies/TCS/pl

Balance Sheet

curl http://localhost:8000/api/v1/companies/TCS/bs

Screener

curl "http://localhost:8000/api/v1/screener?min_roe=15"

Sectors

curl http://localhost:8000/api/v1/sectors

IT Companies

curl http://localhost:8000/api/v1/sectors/IT/companies

# Troubleshooting

Issue

Database not found

Solution

Verify the Database/nifty100.db path.

---

Issue

Dashboard not loading

Solution

Run

streamlit run src/dashboard/app.py

---

Issue

API unavailable

Solution

Run

uvicorn src.api.main:app --reload

---

Issue

Missing financial data

Solution

Run the ETL pipeline again.

---

Issue

Tests failing

Solution

Run

pytest tests/

Review the generated HTML report.

---

Issue

SQLite locked

Solution

Close any active SQLite sessions before rerunning the application.

# Performance Summary

API Performance

Concurrent Requests Tested: 10

Average Response Time: 0.094 seconds

Total Execution Time: 0.10 seconds

Dashboard Performance

Company Profile Loading

TCS: 0.06 seconds

INFY: 0.00 seconds

RELIANCE: 0.00 seconds

HDFCBANK: 0.00 seconds

ITC: 0.00 seconds

All pages loaded within the required threshold of 3 seconds.

Testing Summary

100 automated tests executed successfully.

API integration verified.

Dashboard integration verified.

SQLite query optimization completed using indexes.

## Conclusion

The Nifty100 Financial Intelligence Platform provides an integrated environment for financial data analysis, company screening, API-based data access, and interactive visualization. With automated testing, optimized database queries, and comprehensive documentation, the platform is suitable for financial analysis, academic research, and further development.