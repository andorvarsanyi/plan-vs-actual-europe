-- Typed star schema: sales, running costs, forecasts and stock share the same calendar and products.
CREATE SCHEMA IF NOT EXISTS core;

CREATE OR REPLACE TABLE core.dim_country AS
SELECT row_number() OVER (ORDER BY country)::INT AS country_id, country, iso, currency, region FROM staging.countries;

CREATE OR REPLACE TABLE core.dim_month AS
SELECT d::DATE AS month, year(d)::INT AS year, quarter(d)::INT AS quarter, month(d)::INT AS month_no, strftime(d, '%b') AS month_name
FROM range(DATE '2024-01-01', DATE '2026-01-01', INTERVAL 1 MONTH) t(d);

-- Sales in local currency and in euros. The plan has its own exchange rate.
CREATE OR REPLACE TABLE core.fact_sales AS
SELECT (s.month || '-01')::DATE AS month, c.country_id, s.sku, s.scenario, s.units::INT AS units, s.price_local::DOUBLE AS price_local, s.unit_cost::DOUBLE AS unit_cost, x.eur_per_unit::DOUBLE AS fx,
       round(s.units::INT * s.price_local::DOUBLE * x.eur_per_unit::DOUBLE, 2) AS revenue, round(s.units::INT * s.unit_cost::DOUBLE, 2) AS cost_of_goods
FROM (SELECT DISTINCT * FROM staging.sales) s
JOIN core.dim_country c ON c.iso = s.country
JOIN staging.exchange_rates x ON x.month = s.month AND x.currency = c.currency AND x.scenario = s.scenario;

-- Products with their class: A sells most (first 70% of revenue in 2025), C least (last 10%). X is steady demand, Z is erratic.
CREATE OR REPLACE TABLE core.dim_product AS
WITH r AS (
    SELECT sku, sum(revenue) AS revenue FROM core.fact_sales WHERE scenario = 'Actual' AND year(month) = 2025 GROUP BY 1
), a AS (
    SELECT sku, sum(revenue) OVER (ORDER BY revenue DESC, sku) / sum(revenue) OVER () AS running_share, revenue / sum(revenue) OVER () AS share FROM r
), u AS (                                                  -- change against the same month last year, so that the season does not count as erratic
    SELECT sku, stddev(ln(units / before)) / sqrt(2) AS spread
    FROM (SELECT sku, month, sum(units) AS units, lag(sum(units), 12) OVER (PARTITION BY sku ORDER BY month) AS before FROM core.fact_sales WHERE scenario = 'Actual' GROUP BY sku, month)
    WHERE before > 0 AND units > 0 GROUP BY 1
)
SELECT p.sku, p.product, p.family, p.plant, p.lead_time_months::INT AS lead_time_months,
       CASE WHEN running_share - share < 0.70 THEN 'A' WHEN running_share - share < 0.90 THEN 'B' ELSE 'C' END AS abc,
       CASE WHEN spread < 0.05 THEN 'X' WHEN spread < 0.10 THEN 'Y' ELSE 'Z' END AS xyz, round(spread, 4) AS spread
FROM staging.products p JOIN a USING (sku) JOIN u USING (sku);

-- Running costs. The cost system writes months as 03/2025 and departments sometimes in capitals.
CREATE OR REPLACE TABLE core.fact_cost AS
SELECT DISTINCT strptime(month, '%m/%Y')::DATE AS month,
       CASE upper(department) WHEN 'IT' THEN 'IT' WHEN 'FINANCE AND HR' THEN 'Finance and HR' ELSE upper(department[1]) || lower(department[2:]) END AS department,
       site, cost_type, scenario, amount::DOUBLE AS amount
FROM staging.running_costs;

-- Forecasts in euros at plan rates, next to what was really sold at the same rates
CREATE OR REPLACE TABLE core.fact_forecast AS
WITH a AS (
    SELECT s.month, s.country_id, p.family, sum(s.units * s.price_local * x.eur_per_unit::DOUBLE) AS actual
    FROM core.fact_sales s JOIN core.dim_product p USING (sku) JOIN core.dim_country c USING (country_id)
    JOIN staging.exchange_rates x ON x.currency = c.currency AND x.scenario = 'Plan' AND x.month = '2025-01' WHERE s.scenario = 'Actual' GROUP BY ALL
)
SELECT (f.month || '-01')::DATE AS month, c.country_id, f.family, f.months_ahead::INT AS months_ahead, f.forecast::DOUBLE AS forecast, round(a.actual, 2) AS actual
FROM staging.sales_forecasts f JOIN core.dim_country c ON c.iso = f.country JOIN a ON a.month = (f.month || '-01')::DATE AND a.country_id = c.country_id AND a.family = f.family;

CREATE OR REPLACE TABLE core.fact_stock AS
WITH c AS (SELECT month, sku, sum(cost_of_goods) / sum(units) AS unit_cost FROM core.fact_sales WHERE scenario = 'Actual' GROUP BY ALL)
SELECT (s.month || '-01')::DATE AS month, s.sku, stock_units::INT AS stock_units, units_ordered::INT AS units_ordered, units_delivered::INT AS units_delivered,
       round(stock_units::INT * c.unit_cost, 2) AS stock_value, round(units_delivered::INT * c.unit_cost, 2) AS delivered_value
FROM staging.stock s JOIN c ON c.sku = s.sku AND c.month = (s.month || '-01')::DATE;

-- Why the gross profit differs from the plan, for every month, country and product. The five effects add up exactly.
CREATE OR REPLACE TABLE core.fact_bridge AS
WITH j AS (
    SELECT month, country_id, sku, p.units AS u0, a.units AS u1, p.price_local AS p0, a.price_local AS p1, p.fx AS f0, a.fx AS f1, p.unit_cost AS c0, a.unit_cost AS c1
    FROM (FROM core.fact_sales WHERE scenario = 'Plan') p JOIN (FROM core.fact_sales WHERE scenario = 'Actual') a USING (month, country_id, sku)
), v AS (SELECT year(month) AS y, sum(u1 * p0 * f0) / sum(u0 * p0 * f0) AS volume_ratio FROM j GROUP BY 1)      -- sales at plan prices against plan, per year
SELECT month, country_id, sku,
       (volume_ratio - 1) * u0 * (p0 * f0 - c0) AS volume,                         -- everything sells a little more or less
       (u1 - u0 * volume_ratio) * (p0 * f0 - c0) AS mix,                           -- other products or countries than planned
       u1 * (p1 - p0) * f0 AS price, u1 * p1 * (f1 - f0) AS currency, -u1 * (c1 - c0) AS unit_cost
FROM j JOIN v ON v.y = year(j.month);
