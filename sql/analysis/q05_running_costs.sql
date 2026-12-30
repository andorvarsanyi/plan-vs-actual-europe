-- Question: Which running costs are over the plan? (EUR thousand, 2025)
SELECT CASE grouping(department) WHEN 1 THEN 'All departments' ELSE department END AS department, CASE grouping(cost_type) WHEN 1 THEN 'All types' ELSE cost_type END AS cost_type,
       round(sum(amount) FILTER (scenario = 'Plan') / 1e3) AS plan, round(sum(amount) FILTER (scenario = 'Actual') / 1e3) AS actual,
       round((sum(amount) FILTER (scenario = 'Actual') - sum(amount) FILTER (scenario = 'Plan')) / 1e3) AS difference,
       round(100 * (sum(amount) FILTER (scenario = 'Actual') / sum(amount) FILTER (scenario = 'Plan') - 1), 1) AS difference_pct
FROM core.fact_cost WHERE year(month) = 2025
GROUP BY GROUPING SETS ((department, cost_type), (department), (cost_type), ())
ORDER BY grouping(department), grouping(cost_type), difference DESC, 1, 2;
