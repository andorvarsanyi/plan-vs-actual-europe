-- Question: Is the stock where the sales are? (December 2025, class totals of 2025)
WITH y AS (
    SELECT abc, count(DISTINCT sku) AS products, sum(stock_value) FILTER (month = DATE '2025-12-01') AS stock, sum(delivered_value) / 12 AS sold_per_month, sum(units_delivered) / sum(units_ordered) AS delivered
    FROM core.fact_stock JOIN core.dim_product USING (sku) WHERE year(month) = 2025 GROUP BY 1
)
SELECT abc, products, round(stock / 1e6, 1) AS stock_m, round(100 * stock / sum(stock) OVER (), 0) AS stock_share_pct, round(100 * sold_per_month / sum(sold_per_month) OVER (), 0) AS sales_share_pct,
       round(stock / sold_per_month, 1) AS months_in_stock, round(100 * delivered, 1) AS delivered_from_stock_pct
FROM y ORDER BY abc;
