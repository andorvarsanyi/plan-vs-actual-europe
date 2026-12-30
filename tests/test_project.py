"""Checks on the model, the dashboard and the README. Run with: pytest -q"""
import json
import re
import sys
from pathlib import Path

import duckdb
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_db import build

README = (ROOT / "README.md").read_text(encoding="utf-8")
RESULTS = json.loads((ROOT / "reports" / "results.json").read_text(encoding="utf-8"))
CARDS = json.loads((ROOT / "reports" / "dashboard" / "cards.json").read_text(encoding="utf-8"))       # read from the published report
MODEL = next((ROOT / "powerbi").glob("*.SemanticModel")) / "definition"
REPORT = next((ROOT / "powerbi").glob("*.Report")) / "definition"


@pytest.fixture(scope="module")
def con():
    c = duckdb.connect()
    checks, failed = build(c)
    assert len(failed) == 0, failed.to_string()
    return c


def query(con, name):
    file = next((ROOT / "sql" / "analysis").glob(f"{name}_*.sql"))
    return con.sql(file.read_text(encoding="utf-8")).df()


# ---------- a tiny company with known answers ----------
LAST_YEAR = [f"2024-{m:02d}" for m in range(1, 13)]


@pytest.fixture(scope="module")
def tiny(tmp_path_factory):
    raw = tmp_path_factory.mktemp("raw")
    pd.DataFrame([["Switzerland", "CH", "CHF", "Central Europe"]], columns=["country", "iso", "currency", "region"]).to_csv(raw / "countries.csv", index=False)
    pd.DataFrame([["P1", "Drill", "Tools", "Germany", 1], ["P2", "Bit", "Tools", "Germany", 1]], columns=["sku", "product", "family", "plant", "lead_time_months"]).to_csv(raw / "products.csv", index=False)
    s = []
    for sku, plan, actual in (("P1", 10, 8), ("P2", 10, 12)):
        s += [(m, "CH", sku, k, 9, 100, 50) for m in LAST_YEAR for k in ("Plan", "Actual")]
        for m in ("2025-01", "2025-02"):
            s += [(m, "CH", sku, "Plan", plan, 100, 50), (m, "CH", sku, "Actual", actual, 90, 55)]
    pd.DataFrame(s + s[:1], columns=["month", "country", "sku", "scenario", "units", "price_local", "unit_cost"]).to_csv(raw / "sales.csv", index=False)
    fx = [(m, "CHF", k, 1.0) for m in LAST_YEAR for k in ("Plan", "Actual")] + [(m, "CHF", k, v) for m in ("2025-01", "2025-02") for k, v in (("Plan", 1.0), ("Actual", 1.1))]
    pd.DataFrame(fx, columns=["month", "currency", "scenario", "eur_per_unit"]).to_csv(raw / "exchange_rates.csv", index=False)
    costs = [["01/2025", "Sales", "HQ", "Travel", "Plan", 100], ["01/2025", "SALES", "HQ", "Travel", "Actual", 90]]
    pd.DataFrame(costs, columns=["month", "department", "site", "cost_type", "scenario", "amount"]).to_csv(raw / "running_costs.csv", index=False)
    pd.DataFrame([["2025-01", "CH", "Tools", 1, 2000]], columns=["month", "country", "family", "months_ahead", "forecast"]).to_csv(raw / "sales_forecasts.csv", index=False)
    pd.DataFrame([["2025-01", "P1", 20, 9, 8]], columns=["month", "sku", "stock_units", "units_ordered", "units_delivered"]).to_csv(raw / "stock.csv", index=False)
    c = duckdb.connect()
    return c, *build(c, raw)


def test_cleaning(tiny):
    con, checks, failed = tiny
    assert len(checks) == 11 and len(failed) == 0
    assert con.sql("SELECT count(*) FROM core.fact_sales").fetchall()[0][0] == 56                                 # the double row is gone
    assert con.sql("SELECT department, month::VARCHAR, sum(amount) FROM core.fact_cost GROUP BY ALL").fetchall()[0] == ("Sales", "2025-01-01", 190)


def test_bridge(tiny):
    b = tiny[0].sql("SELECT sum(volume), sum(mix), sum(price), sum(currency), sum(unit_cost) FROM core.fact_bridge WHERE year(month) = 2025").fetchall()[0]
    # 40 units in total, as planned, and both products earn the same: no volume and no mix effect.
    # Price 10 lower, exchange rate 0.1 higher, unit cost 5 higher.
    assert b == pytest.approx((0, 0, -40 * 10, 40 * 90 * 0.1, -40 * 5), abs=0.01)


def test_forecasts_are_compared_at_plan_rates(tiny):
    assert tiny[0].sql("SELECT forecast, actual FROM core.fact_forecast").fetchall()[0] == pytest.approx((2000, 20 * 90))


# ---------- the dashboard shows the same numbers as SQL ----------
def test_dashboard_cards(con):
    p, f = query(con, "q01").set_index("line"), query(con, "q07").set_index("country").loc["All countries"]
    for card, line in (("Revenue, EUR million", "1 Revenue"), ("Gross profit, EUR million", "3 Gross profit"), ("Operating profit, EUR million", "5 Operating profit")):
        assert CARDS[card] == f"{p.actual_m[line]:.1f}", card
    assert CARDS["Operating profit, EUR million, plan"] == f"{p.plan_m['5 Operating profit']:.1f}" and CARDS["Operating profit, EUR million, 2024"] == f"{p.last_year_m['5 Operating profit']:.1f}"
    assert CARDS["Running costs, EUR million"] == f"{-p.actual_m['4 Running costs']:.1f}" and CARDS["Average error"] == f"{f.error_pct:.1f}%"
    assert CARDS["Error after correcting the habit"] == RESULTS["python"]["error_corrected"]
    d = query(con, "q06")
    d = d[(d.year == 2025) & (d.kind == "Can be postponed")].iloc[0]
    assert CARDS["Postponable costs in December"] == f"{d.december_pct_of_plan:.0f}%"
    s = con.sql("""SELECT sum(greatest(stock - 3 * sold / 12, 0)) / 1e6, count(*) FILTER (stock > 3 * sold / 12)
                   FROM (SELECT sku, max(stock_value) FILTER (month = DATE '2025-12-01') AS stock, sum(delivered_value) AS sold FROM core.fact_stock WHERE year(month) = 2025 GROUP BY 1)""").fetchall()[0]
    assert CARDS["Could be released, EUR million"] == f"{s[0]:.1f}" and CARDS["Products above three months"] == f"{s[1]}"


def test_bridge_adds_up_in_both_years(con):
    gap = con.sql("""SELECT year(month) AS y, sum(CASE scenario WHEN 'Actual' THEN 1 ELSE -1 END * (revenue - cost_of_goods)) AS gap FROM core.fact_sales GROUP BY 1 ORDER BY 1""").df()
    bridge = con.sql("SELECT year(month) AS y, sum(volume + mix + price + currency + unit_cost) AS gap FROM core.fact_bridge GROUP BY 1 ORDER BY 1").df()
    assert gap.gap.to_numpy() == pytest.approx(bridge.gap.to_numpy(), abs=100)


def test_bridge_ends_at_the_actual_profit(con):
    assert query(con, "q02").running_total_m.iloc[-1] == pytest.approx(query(con, "q01").set_index("line").actual_m["5 Operating profit"], abs=0.05)


QUOTED = """revenue profit profit_plan profit_gap profit_vs_plan b_cost b_price b_volume freight_pct freight_m personnel_m energy_pct december until_november error_all a_products months_c months_a delivered_a stock_c
margin_power margin_cleaning orders same_rank max_range december_slope december_low december_high december_rush error_team error_rule habit_corr error_corrected error_italy error_italy_corrected stock_old stock_new stock_free served_a_new""".split()


# ---------- all queries, the Power BI project and the README ----------
def test_saved_tables_are_up_to_date(con):
    files = sorted((ROOT / "sql" / "analysis").glob("*.sql"))
    assert len(files) == 10
    for file in files:
        saved = pd.read_csv(ROOT / "reports" / "tables" / f"{file.stem}.csv")
        fresh = con.sql(file.read_text(encoding="utf-8")).df()
        assert list(saved.columns) == list(fresh.columns) and len(saved) == len(fresh), file.stem
        for col in saved.select_dtypes("number"):
            assert saved[col].to_numpy(float) == pytest.approx(fresh[col].to_numpy(float), abs=0.02, nan_ok=True), f"{file.stem}: {col}"


def test_every_measure_in_the_report_exists():
    text = (MODEL / "tables" / "Key Measures.tmdl").read_text(encoding="utf-8")
    measures = {m.strip().strip("'").replace("''", "'") for m in re.findall(r"^\tmeasure (.+?) =", text, re.M)}
    used = set()

    def walk(node):
        if isinstance(node, dict):
            if "Measure" in node and isinstance(node["Measure"], dict) and "Property" in node["Measure"]:
                used.add(node["Measure"]["Property"])
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    for file in REPORT.glob("pages/*/visuals/*/visual.json"):
        walk(json.loads(file.read_text(encoding="utf-8")))
    assert used and used <= measures, used - measures
    assert f"DAX-{len(measures)}%20measures" in README and f"{len(measures)} DAX measures" in README


def test_dax_examples_in_the_readme_exist():
    text = (MODEL / "tables" / "Key Measures.tmdl").read_text(encoding="utf-8")
    for block in re.findall(r"```dax\n(.+?)```", README, re.S):
        for name in re.findall(r"^(\w.+?) =$", block, re.M):
            assert re.search(rf"^\tmeasure '?{re.escape(name)}'? =", text, re.M), name


def test_readme_quotes_the_results():
    values = {**RESULTS["sql"], **RESULTS["python"]}
    missing = {k: values[k] for k in QUOTED if values[k] not in README}
    assert not missing, missing


def test_readme_links_to_existing_files():
    links = re.findall(r'\]\(([^)#\s]+)\)|src="([^"]+)"', README)
    local = [a or b for a, b in links if not (a or b).startswith(("http", "POWER_BI_LINK"))]
    assert [f for f in local if not (ROOT / f).exists()] == []
