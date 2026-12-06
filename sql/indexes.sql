CREATE INDEX IF NOT EXISTS idx_financial_company
ON financial_ratios(company_id);

CREATE INDEX IF NOT EXISTS idx_financial_year
ON financial_ratios(year);

CREATE INDEX IF NOT EXISTS idx_pl_company
ON profitandloss(company_id);

CREATE INDEX IF NOT EXISTS idx_pl_year
ON profitandloss(year);

CREATE INDEX IF NOT EXISTS idx_bs_company
ON balancesheet(company_id);

CREATE INDEX IF NOT EXISTS idx_bs_year
ON balancesheet(year);

CREATE INDEX IF NOT EXISTS idx_cf_company
ON cashflow(company_id);

CREATE INDEX IF NOT EXISTS idx_cf_year
ON cashflow(year);

CREATE INDEX IF NOT EXISTS idx_market_company
ON market_cap(company_id);

CREATE INDEX IF NOT EXISTS idx_market_year
ON market_cap(year);