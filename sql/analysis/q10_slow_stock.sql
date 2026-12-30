-- Question: Which products tie up the most money for the longest time? (December 2025)
SELECT product, family, abc, xyz, round(stock_value / 1e3) AS stock_k, round(sold / 12 / 1e3) AS sold_per_month_k, round(stock_value / (sold / 12), 1) AS months_in_stock,
       round(greatest(stock_value - 3 * sold / 12, 0) / 1e3) AS above_three_months_k
FROM (SELECT sku, sum(delivered_value) AS sold, max(stock_value) FILTER (month = DATE '2025-12-01') AS stock_value FROM core.fact_stock WHERE year(month) = 2025 GROUP BY 1)
JOIN core.dim_product USING (sku) ORDER BY above_three_months_k DESC LIMIT 15;
