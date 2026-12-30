-- Question: What exactly turned the planned profit into the actual one? (EUR million, 2025)
WITH g AS (
    SELECT sum(volume) AS "2 Volume", sum(mix) AS "3 Mix", sum(price) AS "4 Prices", sum(currency) AS "5 Currencies", sum(unit_cost) AS "6 Unit costs" FROM core.fact_bridge WHERE year(month) = 2025
), o AS (
    SELECT sum(amount) FILTER (scenario = 'Plan') AS plan, sum(amount) FILTER (scenario = 'Actual') AS actual FROM core.fact_cost WHERE year(month) = 2025
), p AS (SELECT sum(revenue - cost_of_goods) AS plan FROM core.fact_sales WHERE scenario = 'Plan' AND year(month) = 2025),
b AS (
    SELECT '1 Plan' AS step, p.plan - o.plan AS amount FROM p, o
    UNION ALL SELECT step, amount FROM g UNPIVOT (amount FOR step IN (COLUMNS(*)))
    UNION ALL SELECT '7 Running costs', plan - actual FROM o
)
SELECT step, round(amount / 1e6, 3) AS amount_m, round(sum(amount) OVER (ORDER BY step) / 1e6, 2) AS running_total_m FROM b ORDER BY step;
