-- Load the raw files as text. Nothing is changed or dropped here, so every problem stays visible.
CREATE SCHEMA IF NOT EXISTS staging;

CREATE OR REPLACE TABLE staging.sales           AS SELECT * FROM read_csv('{raw}/sales.csv',           all_varchar = true);
CREATE OR REPLACE TABLE staging.exchange_rates  AS SELECT * FROM read_csv('{raw}/exchange_rates.csv',  all_varchar = true);
CREATE OR REPLACE TABLE staging.running_costs   AS SELECT * FROM read_csv('{raw}/running_costs.csv',   all_varchar = true);
CREATE OR REPLACE TABLE staging.sales_forecasts AS SELECT * FROM read_csv('{raw}/sales_forecasts.csv', all_varchar = true);
CREATE OR REPLACE TABLE staging.stock           AS SELECT * FROM read_csv('{raw}/stock.csv',           all_varchar = true);
CREATE OR REPLACE TABLE staging.countries       AS SELECT * FROM read_csv('{raw}/countries.csv',       all_varchar = true);
CREATE OR REPLACE TABLE staging.products        AS SELECT * FROM read_csv('{raw}/products.csv',        all_varchar = true);
