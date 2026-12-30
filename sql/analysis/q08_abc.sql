-- Question: How many products does the company live from? (2025)
WITH r AS (SELECT sku, sum(revenue) AS revenue FROM core.fact_sales WHERE scenario = 'Actual' AND year(month) = 2025 GROUP BY 1)
SELECT row_number() OVER w AS rank, product, family, abc, round(revenue / 1e6, 2) AS revenue_m, round(100 * revenue / sum(revenue) OVER (), 1) AS share_pct,
       round(100 * sum(revenue) OVER w / sum(revenue) OVER (), 1) AS running_share_pct
FROM r JOIN core.dim_product USING (sku) WINDOW w AS (ORDER BY revenue DESC, sku) ORDER BY rank;
