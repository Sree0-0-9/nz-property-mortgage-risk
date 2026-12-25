-- Each loan contributes once to each scenario. Do not add scenarios together.
SELECT market, scenario, count(*) AS loans, sum(balance) AS exposure,
       sum(payment) AS payments, sum(gross) AS gross_income,
       sum(payment*12 > 0.40*gross) AS stretched,
       sum(balance > collateral) AS underwater,
       sum(max(0,balance-collateral)) AS shortfall,
       sum(balance > collateral AND payment*12 > 0.40*gross) AS both,
       sum(collateral) AS security_value,
       sum(CASE WHEN balance>collateral THEN balance ELSE 0 END) AS exposed_balance
FROM positions
GROUP BY market, scenario ORDER BY market, scenario;
