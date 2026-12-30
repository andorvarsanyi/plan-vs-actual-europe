-- Question: Which product families grew, and were they the profitable ones? (2025)
WITH f AS (
    SELECT family, scenario, sum(revenue) AS revenue, sum(revenue - cost_of_goods) AS profit FROM core.fact_sales JOIN core.dim_product USING (sku) WHERE year(month) = 2025 GROUP BY 1, 2
), s AS (SELECT *, revenue / sum(revenue) OVER (PARTITION BY scenario) AS share FROM f)
SELECT a.family, round(p.revenue / 1e6, 1) AS plan_revenue_m, round(a.revenue / 1e6, 1) AS revenue_m, round(100 * (a.revenue / p.revenue - 1), 1) AS against_plan_pct,
       round(100 * p.share, 1) AS plan_share_pct, round(100 * a.share, 1) AS share_pct, round(100 * p.profit / p.revenue, 1) AS plan_margin_pct, round(100 * a.profit / a.revenue, 1) AS margin_pct
FROM (FROM s WHERE scenario = 'Actual') a JOIN (FROM s WHERE scenario = 'Plan') p USING (family) ORDER BY plan_margin_pct DESC;
