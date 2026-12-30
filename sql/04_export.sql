-- Tables for Power BI. Names are written for the reader of the report, not for the database.
COPY (SELECT month AS "Date", year AS "Year", 'Q' || quarter AS "Quarter", month_no AS "Month No", month_name AS "Month" FROM core.dim_month ORDER BY 1) TO '{out}/date.parquet';
COPY (SELECT country_id AS "Country ID", country AS "Country", region AS "Region", currency AS "Currency" FROM core.dim_country ORDER BY 1) TO '{out}/country.parquet';
COPY (SELECT sku AS "SKU", product AS "Product", family AS "Family", plant AS "Plant", abc AS "ABC", xyz AS "XYZ", lead_time_months AS "Lead Time" FROM core.dim_product ORDER BY 1) TO '{out}/product.parquet';
COPY (SELECT DISTINCT department AS "Department" FROM core.fact_cost ORDER BY 1) TO '{out}/department.parquet';
COPY (SELECT month AS "Date", country_id AS "Country ID", sku AS "SKU", scenario AS "Scenario", units AS "Units", revenue AS "Revenue", cost_of_goods AS "Cost of Goods"
      FROM core.fact_sales ORDER BY ALL) TO '{out}/sales.parquet';
COPY (SELECT month AS "Date", department AS "Department", site AS "Site", cost_type AS "Cost Type", CASE WHEN cost_type IN ('Advertising', 'External services', 'Software', 'Travel') THEN 'Can be postponed' ELSE 'Cannot be postponed' END AS "Kind",
             scenario AS "Scenario", amount AS "Amount" FROM core.fact_cost ORDER BY ALL) TO '{out}/costs.parquet';
COPY (SELECT month AS "Date", country_id AS "Country ID", sku AS "SKU", round(volume, 2) AS "Volume", round(mix, 2) AS "Mix", round(price, 2) AS "Price", round(currency, 2) AS "Currency Effect", round(unit_cost, 2) AS "Unit Cost"
      FROM core.fact_bridge ORDER BY ALL) TO '{out}/bridge.parquet';
COPY (SELECT month AS "Date", country_id AS "Country ID", family AS "Family", months_ahead AS "Months Ahead", forecast AS "Forecast", actual AS "Sold" FROM core.fact_forecast ORDER BY ALL) TO '{out}/forecast.parquet';
COPY (SELECT month AS "Date", sku AS "SKU", stock_value AS "Stock Value", delivered_value AS "Delivered Value", units_ordered AS "Units Ordered", units_delivered AS "Units Delivered" FROM core.fact_stock ORDER BY ALL) TO '{out}/stock.parquet';
