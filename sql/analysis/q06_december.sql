-- Question: Is money left over at the end of the year spent in December?
SELECT year(month) AS year, CASE WHEN cost_type IN ('Advertising', 'External services', 'Software', 'Travel') THEN 'Can be postponed' ELSE 'Cannot be postponed' END AS kind,
       round(100 * sum(amount) FILTER (scenario = 'Actual' AND month(month) < 12) / sum(amount) FILTER (scenario = 'Plan' AND month(month) < 12), 1) AS january_to_november_pct_of_plan,
       round(100 * sum(amount) FILTER (scenario = 'Actual' AND month(month) = 12) / sum(amount) FILTER (scenario = 'Plan' AND month(month) = 12), 1) AS december_pct_of_plan,
       round(100 * sum(amount) FILTER (scenario = 'Actual') / sum(amount) FILTER (scenario = 'Plan'), 1) AS year_pct_of_plan
FROM core.fact_cost GROUP BY 1, 2 ORDER BY 2, 1;
