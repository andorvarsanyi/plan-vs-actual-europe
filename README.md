# Plan vs Actual Europe

**Why did we miss the profit plan although sales came close, and how much money is stuck in stock? An end-to-end controlling analysis in SQL (DuckDB), Python and Power BI**

Andor Varsanyi · MSc Banking and Finance · ZHAW School of Management and Law

🌐 [See all my projects on my portfolio website](https://andorvarsanyi.github.io)

**📊 [Open the interactive Power BI dashboard](https://app.powerbi.com/view?r=eyJrIjoiZGE4NTgzYTItNGE2My00NGYzLWI0NzItYjdjMjk1NGJhOWQ3IiwidCI6ImEyYjcwMWExLWE0OTUtNDM4Zi04MGQ4LWE3ZDZiMWJhNWE3YiJ9)** · **📄 [Read the report as PDF](reports/dashboard/dashboard.pdf)** (all pages, no software needed)

SQL (CTEs, window functions, `UNPIVOT`, `GROUPING SETS`) · star-schema modelling and data-quality testing · Power BI (DAX, Azure Maps, waterfall, SVG measures) · Python (pandas, statsmodels) · price-volume-mix analysis · forecast evaluation · stock simulation · pytest and GitHub Actions

![Python](https://img.shields.io/badge/Python-statistics-blue) ![DuckDB](https://img.shields.io/badge/DuckDB-SQL-yellow) ![DAX](https://img.shields.io/badge/DAX-73%20measures-118DFF) ![Tests](https://img.shields.io/badge/tests-pytest-brightgreen) ![Data](https://img.shields.io/badge/data-synthetic-lightgrey) [![Power BI dashboard](https://img.shields.io/badge/Power%20BI-Interactive%20dashboard-F2C811?logo=powerbi&logoColor=black)](https://app.powerbi.com/view?r=eyJrIjoiZGE4NTgzYTItNGE2My00NGYzLWI0NzItYjdjMjk1NGJhOWQ3IiwidCI6ImEyYjcwMWExLWE0OTUtNDM4Zi04MGQ4LWE3ZDZiMWJhNWE3YiJ9)

### Quick access

- 📊 **Interactive dashboard:** [open it online](https://app.powerbi.com/view?r=eyJrIjoiZGE4NTgzYTItNGE2My00NGYzLWI0NzItYjdjMjk1NGJhOWQ3IiwidCI6ImEyYjcwMWExLWE0OTUtNDM4Zi04MGQ4LWE3ZDZiMWJhNWE3YiJ9)
- 📄 **PDF report:** [`reports/dashboard/dashboard.pdf`](reports/dashboard/dashboard.pdf)
- 💾 **Power BI file:** [`powerbi/PlanVsActualEurope.pbix`](powerbi/PlanVsActualEurope.pbix) (data included) · [project files](powerbi/) as readable text
- 🗄 **SQL pipeline:** [`sql/`](sql/): staging → [star schema](sql/02_model.sql) → [data-quality checks](sql/03_data_quality.sql) → Power BI export
- 🔎 **10 analysis queries:** [`sql/analysis/`](sql/analysis/), one business question each ([overview](#how-it-is-built))
- 🐍 **Python notebook:** [`notebooks/plan_vs_actual.ipynb`](notebooks/plan_vs_actual.ipynb) *(executed, with all outputs)*
- 📈 **Results:** [`reports/tables/`](reports/tables/) (one CSV per query) · [`reports/figures/`](reports/figures/) (14 charts) · [`reports/results.json`](reports/results.json)
- ✅ **Tests:** [`tests/`](tests/): SQL checked against a small fixture with known answers, against the dashboard numbers and against this README
- 🔁 **Reproduce:** [a few commands](#reproduce), no database server needed

> **The data is synthetic.** The company, its products and its figures are invented, and some patterns were [built in on purpose](data/README.md). The findings show the method, not a real company.

[![Dashboard: profit](reports/dashboard/1_profit.png)](https://app.powerbi.com/view?r=eyJrIjoiZGE4NTgzYTItNGE2My00NGYzLWI0NzItYjdjMjk1NGJhOWQ3IiwidCI6ImEyYjcwMWExLWE0OTUtNDM4Zi04MGQ4LWE3ZDZiMWJhNWE3YiJ9)

<sub>Click the picture to open the live dashboard.</sub>

## The situation

A manufacturer of tools and garden equipment has three plants, 60 products and customers in 10 European countries. Revenue in 2025 was EUR 165.7 million, only 1.8% below plan. Operating profit was EUR 14.0 million instead of 20.4 million, 31% less. Management wants to know where the missing EUR 6.4 million went, whether the sales forecasts can be trusted, and how much cash the warehouses could release.

## Key findings

| Question | Answer |
|---|---|
| Why did we miss the plan? | **Costs and prices, not volume.** Higher unit costs took EUR 2.3 million and lower prices 2.0 million. The missing volume cost only 0.3 million. |
| Did we sell the right products? | **More of what earns little.** Power tools (planned margin 45%) are 8.0% below plan, cleaning products (24%) 8.8% above it. |
| Which running costs are too high? | **Freight.** It is 17% or EUR 1.1 million over plan. Open positions saved EUR 0.8 million and hide part of it. |
| Are savings real? | **Not all of them.** Costs that can be postponed were at 88% of plan until November and at 257% in December. |
| Can we trust the forecasts? | **Less than a simple rule.** The country teams miss sales by 9.7% on average, the same month of last year plus recent growth by 6.6%. |
| Is the stock where the sales are? | **No.** Slow products make up 10% of sales, but 30% of stock. For best sellers, 2.1% of ordered units could not be delivered. |

![Profit bridge](reports/figures/fig02_profit_bridge.png)

## Does the bridge depend on how it is calculated?

A profit bridge changes one thing after the other: volume, mix, prices, currencies, unit costs. In another order every step gets a slightly different number, so the result could be a matter of taste. I calculated all 120 possible orders. No step moves by more than EUR 0.07 million, and the ranking of the causes stays the same in 93% of them.

![Bridge check](reports/figures/fig10_bridge_check.png)

## The December effect

![December](reports/figures/fig06_december.png)

Of every euro that is left in such a budget at the end of November, about 0.63 are spent in December (95% range 0.15 to 1.10). For costs that cannot be postponed, there is no such effect. In December 2025 departments spent EUR 1.2 million more than a normal monthly budget. A report in November would have shown savings that did not exist.

## Can the forecasts be repaired?

Italy forecasts 16% too much and Poland 12% too little. The habit of each country is almost the same in both years (correlation 0.99). A correction measured on 2024 alone lowers the error for 2025 from 9.7% to 6.8%, and for Italy from 16% to 7%. The teams are then about as good as the simple rule, which costs nothing.

![Forecast value](reports/figures/fig12_forecast_value.png)

## How much stock is really needed?

A standard formula sets the stock of each product by its demand and its delivery time. Played through month by month for 2025, with only the data known at the time, it needs **EUR 4.9 million less stock** (11.7 instead of 16.6 million) and still delivers more: 100.0% of the ordered best sellers instead of 97.9%.

![Stock rule](reports/figures/fig13_stock_rule.png)

## What I would recommend

1. **Talk about costs and prices first.** More volume at these margins would not have saved the year.
2. **Negotiate freight.** It is the largest single overrun, and energy (+11%) is second.
3. **Release postponable budgets by quarter,** or let teams keep part of what they do not spend.
4. **Correct forecasts for the habit of each country,** or replace them with the simple rule.
5. **Move stock from slow products to best sellers.** Class C lasts for 5.7 months, class A for 1.2.

## The dashboard

Three pages with a year selector (2024 and 2025) and filters. The figure cards on the first page are buttons: a click changes the map and the months.

**Reading the colours:** 🟢 green means better than plan, 🔴 red means worse. The arrow shows the direction of the number, so higher running costs are ▲ in red.

**Profit.** From planned to actual profit, by month and by country

![Profit](reports/dashboard/1_profit.png)

**Causes.** Products, prices, currencies and unit costs, running costs by department, and the December effect

![Causes](reports/dashboard/2_causes.png)

**Forecast and Stock.** The habits of the country teams, slow products and the money that could be released

![Forecast and Stock](reports/dashboard/3_forecast_and_stock.png)

## More charts from SQL and Python

<table>
<tr>
<td width="50%"><img src="reports/figures/fig03_countries.png"><br><sub>Countries by cause</sub></td>
<td width="50%"><img src="reports/figures/fig04_product_mix.png"><br><sub>More of what earns little</sub></td>
</tr>
<tr>
<td><img src="reports/figures/fig05_running_costs.png"><br><sub>Running costs by type</sub></td>
<td><img src="reports/figures/fig11_december_effect.png"><br><sub>Left in November, spent in December</sub></td>
</tr>
<tr>
<td><img src="reports/figures/fig07_forecast_bias.png"><br><sub>Who is always too high or too low</sub></td>
<td><img src="reports/figures/fig08_abc.png"><br><sub>21 of 60 products bring in 70% of revenue</sub></td>
</tr>
<tr>
<td><img src="reports/figures/fig09_stock.png"><br><sub>Stock and sales by class</sub></td>
<td><img src="reports/figures/fig14_stock_products.png"><br><sub>Where to release money, where to add stock</sub></td>
</tr>
<tr>
<td><img src="reports/figures/fig01_profit_and_loss.png"><br><sub>Profit and loss against plan</sub></td>
<td></td>
</tr>
</table>

## How it is built

```mermaid
flowchart LR
    A[7 raw CSV files] --> B[staging<br/>all text]
    B --> C[core<br/>typed star schema]
    C --> D[quality checks<br/>build stops on failure]
    C --> E[10 SQL queries<br/>tables and charts]
    C --> F[Python notebook<br/>statistics]
    C --> G[Parquet export]
    G --> H[Power BI model<br/>73 DAX measures]
```

```mermaid
erDiagram
    DATE ||--o{ SALES : month
    COUNTRY ||--o{ SALES : country
    PRODUCT ||--o{ SALES : product
    DATE ||--o{ BRIDGE : month
    COUNTRY ||--o{ BRIDGE : country
    PRODUCT ||--o{ BRIDGE : product
    DATE ||--o{ COSTS : month
    DEPARTMENT ||--o{ COSTS : department
    DATE ||--o{ FORECAST : month
    COUNTRY ||--o{ FORECAST : country
    FAMILY ||--o{ FORECAST : family
    FAMILY ||--o{ PRODUCT : family
    DATE ||--o{ STOCK : month
    PRODUCT ||--o{ STOCK : product
```

| Decision | Why |
|---|---|
| The bridge is calculated per month, country and product | Only then do the effects add up exactly and can be filtered |
| Volume is measured at plan prices, not in pieces | One screw box is not worth one lawn mower |
| Currency effects are separate from price effects | Sales teams can change prices, but not exchange rates |
| Forecasts are compared with a simple rule | An error of 10% says nothing without something to compare it with |
| The correction and the stock rule use only earlier data | Otherwise they would know the answer |
| Power BI reads the SQL output | One definition per number; [tests](tests/test_project.py) compare the dashboard cards with SQL |

<details>
<summary><b>SQL example:</b> the profit bridge</summary>

```sql
WITH j AS (
    SELECT month, country_id, sku, p.units AS u0, a.units AS u1, p.price_local AS p0, a.price_local AS p1,
           p.fx AS f0, a.fx AS f1, p.unit_cost AS c0, a.unit_cost AS c1
    FROM (FROM core.fact_sales WHERE scenario = 'Plan') p
    JOIN (FROM core.fact_sales WHERE scenario = 'Actual') a USING (month, country_id, sku)
), v AS (SELECT sum(u1 * p0 * f0) / sum(u0 * p0 * f0) AS volume_ratio FROM j)
SELECT month, country_id, sku,
       (volume_ratio - 1) * u0 * (p0 * f0 - c0) AS volume,
       (u1 - u0 * volume_ratio) * (p0 * f0 - c0) AS mix,
       u1 * (p1 - p0) * f0 AS price, u1 * p1 * (f1 - f0) AS currency, -u1 * (c1 - c0) AS unit_cost
FROM j, v;
```
</details>

<details>
<summary><b>DAX example:</b> the forecast error after correcting the habit of each country</summary>

```dax
Corrected Error % =
IF (
    NOT ISBLANK ( [Bias Year Before %] ),
    DIVIDE (
        SUMX (
            VALUES ( Country[Country] ),
            VAR _H = 1 + CALCULATE ( [Bias Year Before %], ALL ( Family ) )
            RETURN
                CALCULATE ( SUMX ( Forecast, ABS ( Forecast[Forecast] / _H - Forecast[Sold] ) ) )
        ),
        SUM ( Forecast[Sold] )
    )
)
```
</details>

<details>
<summary><b>The 10 SQL queries</b></summary>

| # | Business question | Main techniques |
|---|---|---|
| [q01](sql/analysis/q01_profit_and_loss.sql) | Where do we differ from plan and last year? | `UNPIVOT`, conditional sums |
| [q02](sql/analysis/q02_profit_bridge.sql) | What turned the planned profit into the actual one? | price-volume-mix, running total |
| [q03](sql/analysis/q03_countries.sql) | Which countries miss their plan, and why? | two facts joined on one dimension, `RANK` |
| [q04](sql/analysis/q04_product_mix.sql) | Did the profitable products grow? | share of total per scenario |
| [q05](sql/analysis/q05_running_costs.sql) | Which running costs are over plan? | `GROUPING SETS` |
| [q06](sql/analysis/q06_december.sql) | Is leftover money spent in December? | `FILTER` by month and scenario |
| [q07](sql/analysis/q07_forecasts.sql) | How good are the forecasts? | weighted error and bias, `ROLLUP` |
| [q08](sql/analysis/q08_abc.sql) | How many products does the company live from? | running share |
| [q09](sql/analysis/q09_stock_by_class.sql) | Is the stock where the sales are? | months in stock per class |
| [q10](sql/analysis/q10_slow_stock.sql) | Which products tie up the most money? | stock above a limit |
</details>

## Open the dashboard

* **Online:** the [interactive dashboard](https://app.powerbi.com/view?r=eyJrIjoiZGE4NTgzYTItNGE2My00NGYzLWI0NzItYjdjMjk1NGJhOWQ3IiwidCI6ImEyYjcwMWExLWE0OTUtNDM4Zi04MGQ4LWE3ZDZiMWJhNWE3YiJ9).
* **Quickest:** the [PDF](reports/dashboard/dashboard.pdf).
* **In Power BI Desktop (free):** download [`PlanVsActualEurope.pbix`](powerbi/PlanVsActualEurope.pbix). The data is included.
* **As source code:** open [`PlanVsActualEurope.pbip`](powerbi/PlanVsActualEurope.pbip). Under *Transform data → Edit parameters*, set `DataFolder` to the full path of `data\model` on your computer, then refresh.

## Reproduce

Needs Python 3.12 or newer.

```bash
git clone https://github.com/andorvarsanyi/plan-vs-actual-europe.git
cd plan-vs-actual-europe
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/build_db.py          # raw CSV -> star schema -> quality checks -> Power BI tables
python scripts/run_analysis.py      # 10 queries -> tables and charts
jupyter nbconvert --to notebook --execute --inplace notebooks/plan_vs_actual.ipynb
pytest -q                           # model, Power BI and README checks
```

## Limitations

* **Synthetic data.** The December effect, the habits of the country teams and the overstock of slow products were built in. [`data/README.md`](data/README.md) lists every such pattern.
* **A bridge explains the arithmetic, not the reason.** It shows that prices fell, not why.
* **The December effect rests on 18 cost lines.** The direction is clear, the exact size is not.
* **The stock rule was tested on one year.** It ignores minimum order sizes and limits of the plants.
* **Money above the limit in the dashboard (EUR 3.3 million at 3 months) differs from the EUR 4.9 million of the rule,** because the rule sets a separate target for each product.

## Repository

```
├── data/raw, data/model        synthetic source files, cleaned star schema (Parquet)
├── sql/                        staging, model, quality checks, export, analysis/q01 to q10
├── scripts/                    build_db.py, run_analysis.py, generate_data.py
├── notebooks/                  plan_vs_actual.ipynb
├── powerbi/                    .pbix file and the same report as a text project (.pbip)
├── reports/                    dashboard pages, 14 figures, query results, results.json
├── src/controlling/            chart style and helpers
└── tests/                      pytest, run by GitHub Actions on every push
```

## More projects

[Online Shop Europe](https://github.com/andorvarsanyi/online-shop-europe) · [SME Credit Risk Europe](https://github.com/andorvarsanyi/sme-credit-risk-europe) · [Swiss Bank: Advisor Performance](https://github.com/andorvarsanyi/swiss-bank-advisor-performance) · [Swiss Bank: Employee Turnover](https://github.com/andorvarsanyi/swiss-bank-employee-turnover)

**Andor Varsanyi** · Banking and Finance MSc · School of Management and Law, ZHAW Zurich University of Applied Sciences · Code: MIT license
