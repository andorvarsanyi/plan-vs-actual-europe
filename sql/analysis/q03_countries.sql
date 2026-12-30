-- Question: Which countries miss their gross profit plan, and why? (EUR thousand, 2025)
WITH p AS (
    SELECT country_id, sum(revenue - cost_of_goods) FILTER (scenario = 'Plan') AS plan, sum(revenue - cost_of_goods) FILTER (scenario = 'Actual') AS actual FROM core.fact_sales WHERE year(month) = 2025 GROUP BY 1
), b AS (SELECT country_id, sum(volume + mix) AS quantity, sum(price) AS price, sum(currency) AS currency, sum(unit_cost) AS unit_cost FROM core.fact_bridge WHERE year(month) = 2025 GROUP BY 1)
SELECT country, round(plan / 1e3) AS plan, round(actual / 1e3) AS actual, round((actual - plan) / 1e3) AS difference, round(100 * (actual / plan - 1), 1) AS difference_pct,
       round(quantity / 1e3) AS quantity, round(price / 1e3) AS price, round(b.currency / 1e3) AS currency, round(unit_cost / 1e3) AS unit_cost, rank() OVER (ORDER BY actual / plan) AS rank_worst
FROM p JOIN b USING (country_id) JOIN core.dim_country USING (country_id) ORDER BY difference;
