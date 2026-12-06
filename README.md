# 📈 Nifty100 Financial Intelligence Platform

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![FastAPI](https://img.shields.io/badge/FastAPI-REST-green)
![SQLite](https://img.shields.io/badge/SQLite-Database-blue)
![Tests](https://img.shields.io/badge/Tests-100%20Passed-brightgreen)
![License](https://img.shields.io/badge/License-Educational-lightgrey)

A comprehensive financial intelligence platform for analyzing **Nifty100 companies** using financial statements, ratio analysis, valuation metrics, stock price trends, REST APIs, and an interactive Streamlit dashboard.

---

# 🚀 Project Overview

The Nifty100 Financial Intelligence Platform automates the complete financial analysis workflow:

- ETL pipeline for financial datasets
- SQLite-based financial warehouse
- Financial Ratio Engine
- Cashflow Intelligence Engine
- Valuation Analytics
- Interactive Streamlit Dashboard
- FastAPI REST API
- Automated testing with Pytest

The project is designed for investors, analysts, researchers, and students to explore financial data through interactive visualizations and APIs.

---

# ✨ Features

## Financial Analysis

- Profit & Loss Analysis
- Balance Sheet Analysis
- Cash Flow Analysis

## Financial Ratio Engine

- Profitability Ratios
- Liquidity Ratios
- Leverage Ratios
- Efficiency Ratios
- CAGR Analysis

## Valuation Module

- P/E Ratio
- P/B Ratio
- Dividend Yield
- Free Cash Flow Yield
- Valuation Flags

## Dashboard

- Company Profile
- Financial Statements
- Ratio Analysis
- Stock Screener
- Sector Analysis
- Interactive Charts
- Downloadable Reports

## REST API

- Company APIs
- Screener APIs
- Sector APIs
- Health Check API

---

# 🏗️ System Architecture

> Add your workflow image here.

```
Raw Financial Data
        ↓
ETL Pipeline
        ↓
SQLite Database
        ↓
Financial Ratio Engine
        ↓
FastAPI
        ↓
Streamlit Dashboard
        ↓
Investor / Analyst
```

---

# 📂 Project Structure

```text
nifty100_project/
│
├── Database/
├── docs/
├── output/
├── reports/
├── sql/
├── src/
│   ├── analytics/
│   ├── api/
│   ├── dashboard/
│   └── etl/
├── tests/
├── README.md
└── requirements.txt
```

---

# ⚙️ Technology Stack

| Category | Technology |
|----------|------------|
| Programming | Python |
| Dashboard | Streamlit |
| API | FastAPI |
| Database | SQLite |
| Data Analysis | Pandas, NumPy |
| Visualization | Plotly |
| Testing | Pytest |
| Version Control | Git |

---

# ⚙️ Installation

Clone the repository

```bash
git clone <repository_url>
cd nifty100_project
```

Create a virtual environment

```bash
python -m venv .venv
```

Activate it

macOS/Linux

```bash
source .venv/bin/activate
```

Windows

```bash
.venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

# ▶️ Run ETL Pipeline

```bash
python src/etl/loader.py
```

---

# 🌐 Run FastAPI

```bash
uvicorn src.api.main:app --reload
```

Server

```
http://127.0.0.1:8000
```

Swagger

```
http://127.0.0.1:8000/docs
```

---

# 📊 Run Streamlit Dashboard

```bash
streamlit run src/dashboard/app.py
```

Dashboard

```
http://localhost:8501
```

---

# 📖 Dashboard Pages

| Page | Description |
|------|-------------|
| Home | Project overview and statistics |
| Company Profile | Financial analysis of a company |
| Financial Statements | P&L, Balance Sheet, Cash Flow |
| Ratio Analysis | Financial ratios |
| Valuation | P/E, P/B, Dividend Yield |
| Stock Price | Historical price trends |
| Screener | Filter companies using financial metrics |
| Reports | Download reports and tearsheets |

---

# 🔌 API Endpoints

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/companies` | Company list |
| GET | `/companies/{ticker}` | Company profile |
| GET | `/companies/{ticker}/pl` | Profit & Loss |
| GET | `/companies/{ticker}/bs` | Balance Sheet |
| GET | `/companies/{ticker}/tearsheet` | PDF tearsheet |
| GET | `/screener` | Company screener |
| GET | `/sectors` | Sector list |
| GET | `/sectors/{sector}/companies` | Companies by sector |

---

# 🧪 Testing

Run all tests

```bash
pytest tests/
```

Generate HTML report

```bash
pytest tests/ --html=reports/pytest_report.html
```

## Test Results

- Total Tests: **100**
- Passed: **100**
- Failed: **0**
- API Tests: ✅
- Dashboard Tests: ✅
- ETL Tests: ✅
- KPI Tests: ✅
- Performance Tests: ✅

---

# ⚡ Performance

## API Load Test

- Concurrent Requests: **10**
- Average Response Time: **0.094 sec**
- Total Execution Time: **0.10 sec**

## Dashboard Performance

| Company | Load Time |
|---------|----------:|
| TCS | 0.06 sec |
| INFY | <0.01 sec |
| RELIANCE | <0.01 sec |
| HDFCBANK | <0.01 sec |
| ITC | <0.01 sec |

Requirement: **< 3 seconds**

Status: ✅ PASS

---

# 📄 Documentation

- Analyst Guide
- API Documentation
- Postman Collection
- Performance Notes
- HTML Test Report

---

# 🚀 Future Enhancements

- Live NSE/BSE integration
- Portfolio tracker
- Watchlist
- AI-powered stock recommendations
- News sentiment analysis
- Mobile responsive dashboard

---

# 👨‍💻 Author

**Chitranjan Sahu**

M.Tech (Computer Science & Technology)

Indian Institute of Engineering Science and Technology (IIEST), Shibpur

---

# 📜 License

This project is developed for educational, research, and internship purposes.