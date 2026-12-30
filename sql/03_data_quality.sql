-- Every check returns the number of bad rows. The build stops if one of them is not zero.
SELECT * FROM (
    SELECT 'sales: duplicate keys' AS check_name, count(*) - count(DISTINCT (month, country_id, sku, scenario)) AS bad_rows FROM core.fact_sales
    UNION ALL SELECT 'sales: lost while cleaning', abs((SELECT count(*) FROM (SELECT DISTINCT * FROM staging.sales)) - (SELECT count(*) FROM core.fact_sales))
    UNION ALL SELECT 'costs: duplicate keys', count(*) - count(DISTINCT (month, department, site, cost_type, scenario)) FROM core.fact_cost
    UNION ALL SELECT 'costs: plan without actual', count(*) FROM (SELECT month, department, site, cost_type FROM core.fact_cost GROUP BY ALL HAVING count(*) <> 2)
    UNION ALL SELECT 'forecasts: lost while cleaning', abs((SELECT count(*) FROM staging.sales_forecasts) - (SELECT count(*) FROM core.fact_forecast))
    UNION ALL SELECT 'stock: lost while cleaning', abs((SELECT count(*) FROM staging.stock) - (SELECT count(*) FROM core.fact_stock))
    UNION ALL SELECT 'negative or empty amounts', count(*) FROM core.fact_sales WHERE units < 0 OR price_local <= 0 OR unit_cost <= 0
    UNION ALL SELECT 'delivered more than ordered', count(*) FROM core.fact_stock WHERE units_delivered > units_ordered
    UNION ALL SELECT 'delivered units differ from sales',
        count(*) FROM (SELECT month, sku, sum(units) AS u FROM core.fact_sales WHERE scenario = 'Actual' GROUP BY ALL) JOIN core.fact_stock USING (month, sku) WHERE u <> units_delivered
    UNION ALL SELECT 'products without a class', count(*) FROM staging.products ANTI JOIN core.dim_product USING (sku)
    UNION ALL SELECT 'bridge does not add up', (abs(
        (SELECT sum(volume + mix + price + currency + unit_cost) FROM core.fact_bridge)
        - (SELECT sum(CASE scenario WHEN 'Actual' THEN 1 ELSE -1 END * (revenue - cost_of_goods)) FROM core.fact_sales)) > 100)::INT
);
