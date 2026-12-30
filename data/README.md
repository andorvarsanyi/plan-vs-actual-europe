# About the data

The company, its products and customers are **invented**. [`scripts/generate_data.py`](../scripts/generate_data.py) creates all files with a fixed random seed.

## Files in `raw/`

| File | One row is | Rows |
|---|---|---|
| `sales.csv` | units, price and unit cost per month, country and product, plan and actual | 29,000 |
| `exchange_rates.csv` | one currency per month, plan and actual | 240 |
| `running_costs.csv` | one cost line per month, plan and actual | 1,321 |
| `sales_forecasts.csv` | one forecast per month, country and product family, one to three months ahead | 3,600 |
| `stock.csv` | one product per month: stock, ordered and delivered units | 1,440 |
| `countries.csv`, `products.csv` | one country, one product | 10, 60 |

`model/` holds the cleaned tables for Power BI as Parquet files.

## Errors put in on purpose, and how they are handled

| Error | Rows | Treatment |
|---|---|---|
| Sales rows exported twice | 200 | duplicates removed |
| Cost rows exported twice | 25 | duplicates removed |
| Two ways to write a month (`2025-03` and `03/2025`) | all | one date format |
| Department names in capitals | about 2% | one spelling |

## Patterns built in on purpose

* Power tools and garden products sell below plan, accessories and cleaning products above it.
* Prices are lower than planned, most of all for garden products in Germany and France. Unit costs are higher.
* The pound and the krona are weaker than planned, the Swiss franc is stronger.
* Freight and energy are over plan, personnel is below it because of open positions.
* Costs that can be postponed stay low until November. In December most of the rest is spent.
* Italy and Spain forecast too much, Poland and Germany too little, in both years.
* Slow products have too much stock, best sellers have too little and cannot deliver every order.

## Assumptions

Exchange rates are rounded assumptions, not official rates. The year 2024 ends slightly above plan, so that 2025 can be compared with a normal year.
