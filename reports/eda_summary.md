Exploratory Data Analysis(EDA) Summary



Dataset overview

Total companies : 92
Profit and loss records :100
Balance Sheet records :153
Market cap records : 552
Sectors records : 92


Data Quality:
 Duplicate records were removed during preprocessing.
 Validation checks were performed successfully.
 Cleaned datasets were stored in the `data/processed` directory.

Sector Analysis

 Broad sector distribution was analyzed using the `broad_sector` column.
 Sub-sector distribution was analyzed using the `sub_sector` column.


Market Capitalization

Market capitalization data is available for 552 records.
The dataset can be used to identify the largest companies based on market value.

Financial Statements

 Profit & Loss, Balance Sheet, and Cash Flow datasets contain multiple years of financial information.
 These datasets will be used for financial ratio calculations and company comparisons.

Conclusion

The datasets are cleaned, validated, and successfully loaded into SQLite. They are ready for advanced financial analysis, ratio computation, stock screening, and dashboard development.
