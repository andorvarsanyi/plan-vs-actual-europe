-- Question: How good are the sales forecasts, and who is always too high or too low? (2025)
-- Error: average distance between forecast and sales. Bias: forecasts minus sales. Both in % of sales.
SELECT coalesce(country, 'All countries') AS country, round(100 * sum(abs(forecast - actual)) / sum(actual), 1) AS error_pct, round(100 * (sum(forecast) / sum(actual) - 1), 1) AS bias_pct,
       round(100 * avg((forecast > actual)::INT), 0) AS too_high_pct,
       round(100 * sum(abs(forecast - actual)) FILTER (months_ahead = 1) / sum(actual) FILTER (months_ahead = 1), 1) AS error_1_month_pct,
       round(100 * sum(abs(forecast - actual)) FILTER (months_ahead = 3) / sum(actual) FILTER (months_ahead = 3), 1) AS error_3_months_pct
FROM core.fact_forecast JOIN core.dim_country USING (country_id) WHERE year(month) = 2025
GROUP BY ROLLUP (country) ORDER BY grouping(country) DESC, bias_pct DESC;
