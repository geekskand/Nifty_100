# Sprint 2 Retrospective

## Sprint Goal

Build a Financial Ratio Engine capable of calculating, validating, and storing financial KPIs for Nifty 100 companies.

---

## Work Completed

- Developed profitability ratio engine.
- Implemented leverage and efficiency ratios.
- Built CAGR engine for Revenue, PAT, and EPS.
- Developed cash flow KPI engine.
- Implemented valuation metrics.
- Built composite quality scoring.
- Integrated all KPIs into SQLite.
- Created cross-validation engine for ROE and ROCE.
- Logged ratio discrepancies.
- Developed stock screener.
- Executed complete unit testing.

---

## Key Deliverables

- Profitability Ratio Engine
- CAGR Engine
- Cash Flow KPI Engine
- Valuation Engine
- Quality Score Engine
- Financial Ratio SQLite Database
- Ratio Cross-Validation Log
- Stock Screener
- Unit Test Suite

---

## Testing Summary

- Unit Tests Passed: 28
- Failures: 0
- Financial Ratio Records: 1118
- Unique Companies Screened: 39

---

## Challenges

- Duplicate company-year records
- Year normalization issues
- Dataset merge mismatches
- ROE/ROCE validation
- SQLite integration

---

## Solutions

- Removed duplicate records
- Normalized year formats
- Improved merge strategy
- Added cross-validation logging
- Automated KPI calculations

---

## Sprint Outcome

Sprint 2 successfully delivered a complete Financial Ratio Analytics Engine capable of calculating, validating, storing, and screening financial KPIs for Nifty 100 companies. All planned objectives were achieved successfully.