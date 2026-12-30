-- Question: Where do actual figures differ from the plan and from last year? (EUR million, 2025)
WITH s AS (
    SELECT year(month) AS year, scenario, sum(revenue) AS revenue, sum(cost_of_goods) AS cogs FROM core.fact_sales GROUP BY 1, 2
), o AS (SELECT year(month) AS year, scenario, sum(amount) AS costs FROM core.fact_cost GROUP BY 1, 2),
l AS (
    SELECT * FROM (SELECT year || ' ' || scenario AS version, revenue AS "1 Revenue", -cogs AS "2 Cost of goods", revenue - cogs AS "3 Gross profit", -costs AS "4 Running costs", revenue - cogs - costs AS "5 Operating profit"
                   FROM s JOIN o USING (year, scenario)) UNPIVOT (amount FOR line IN (COLUMNS('^[0-9]')))
), w AS (
    SELECT line, sum(amount) FILTER (version = '2024 Actual') AS last_year, sum(amount) FILTER (version = '2025 Plan') AS plan, sum(amount) FILTER (version = '2025 Actual') AS actual FROM l GROUP BY 1
)
SELECT line, round(last_year / 1e6, 1) AS last_year_m, round(plan / 1e6, 1) AS plan_m, round(actual / 1e6, 1) AS actual_m, round((actual - plan) / 1e6, 3) AS against_plan_m,
       round(100 * (actual - plan) / abs(plan), 1) AS against_plan_pct, round(100 * (actual - last_year) / abs(last_year), 1) AS against_last_year_pct
FROM w ORDER BY line;
