Select Count(*) AS total_companies
from companies;


SELECT company_id,narket_cap from market_cap ORDER BY market_cap DESC LIMIT 10;

SELECT count(*) from profitandloss;

select count(*)
from balancesheet;


SELECT sector,
       COUNT(*) AS total_companies
FROM sectors
GROUP BY sector
ORDER BY total_companies DESC;



SELECT company_id,
       sales
FROM profitandloss
ORDER BY sales DESC
LIMIT 5;
