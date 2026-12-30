"""Run the SQL queries, save one CSV per query and draw the charts."""
import sys
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from controlling import style as s
from controlling.results import save_results

minus = lambda x: x.replace("-", "−")


def run_queries():
    con = duckdb.connect(str(ROOT / "data" / "model.duckdb"), read_only=True)
    out = ROOT / "reports" / "tables"
    out.mkdir(parents=True, exist_ok=True)
    tables = {}
    for file in sorted((ROOT / "sql" / "analysis").glob("*.sql")):
        df = con.sql(file.read_text(encoding="utf-8")).df()
        df.to_csv(out / f"{file.stem}.csv", index=False)
        tables[file.stem[:3]] = df
    month = con.sql("""SELECT month(month) AS m, sum(amount) FILTER (scenario = 'Plan') / 1e6 AS plan, sum(amount) FILTER (scenario = 'Actual') / 1e6 AS actual FROM core.fact_cost
                       WHERE year(month) = 2025 AND cost_type IN ('Advertising', 'External services', 'Software', 'Travel') GROUP BY 1 ORDER BY 1""").df()
    return tables, month


def profit_and_loss(t):
    d = t.iloc[::-1]; y = np.arange(len(d)); fig, ax = plt.subplots(figsize=(11, 4.6)); names = [n[2:] for n in d.line]
    ax.barh(y, d.plan_m.abs(), color=s.LIGHT, height=0.7, label="Plan"); ax.barh(y, d.actual_m.abs(), color=[s.BLUE if v not in ("Cost of goods", "Running costs") else s.SKY for v in names], height=0.36, label="Actual")
    for i, r in enumerate(d.itertuples()):
        ax.text(max(abs(r.plan_m), abs(r.actual_m)) + 2, i, f"{abs(r.actual_m):.1f}", va="center", fontweight="bold"); ax.text(212, i, minus(f"{r.against_plan_m:+.1f}"), va="center", ha="right", color=s.RED if r.against_plan_m < 0 else s.GREEN, fontweight="bold"); ax.text(238, i, minus(f"{r.against_plan_pct:+.1f}%"), va="center", ha="right", color=s.MUTED)
    ax.text(212, 4.65, "effect", ha="right", color=s.MUTED, fontsize=10); ax.text(238, 4.65, "in %", ha="right", color=s.MUTED, fontsize=10); ax.set_yticks(y, names); ax.set_xticks([]); ax.grid(False); ax.set_xlim(0, 240); ax.set_ylim(-0.5, 5)
    s.title(fig, "Sales came close to the plan, profit did not", "2025, EUR million. Grey: plan. Blue: actual. Right: effect on profit.", top=0.86); s.save(fig, "fig01_profit_and_loss")


def bridge(t):
    v = t.amount_m.to_numpy(); run = t.running_total_m.to_numpy(); n = len(v); fig, ax = plt.subplots(figsize=(11.5, 4.8))
    ax.bar(0, v[0], color=s.SKY, width=0.6)
    for i in range(1, n): ax.bar(i, v[i], bottom=run[i - 1], color=s.RED if v[i] < 0 else s.GREEN, width=0.6)
    ax.bar(n, run[-1], color=s.BLUE, width=0.6)
    for i in range(n + 1): val = v[i] if i < n else run[-1]; ax.text(i, (max(run[i - 1], run[i]) if 0 < i < n else val) + 0.25, f"{val:.1f}" if i in (0, n) else minus(f"{val:+.1f}"), ha="center", fontweight="bold")
    ax.set_xticks(range(n + 1), ["Plan"] + [x[2:] for x in t.step[1:]] + ["Actual"]); ax.set_ylim(10, 22); ax.set_yticks([]); ax.grid(False)
    s.title(fig, "Unit costs and prices cost more profit than the missing volume", "From planned to actual operating profit 2025, EUR million. The axis starts at 10.", top=0.84); s.save(fig, "fig02_profit_bridge")


def countries(t):
    d = t.sort_values("difference", ascending=False); y = np.arange(len(d)); fig, ax = plt.subplots(figsize=(11.5, 5)); cols = {"quantity": (s.NAVY, "Volume and mix"), "price": (s.BLUE, "Prices"), "currency": (s.GREY, "Currencies"), "unit_cost": (s.SKY, "Unit costs")}
    pos, neg = np.zeros(len(d)), np.zeros(len(d))
    for c, (colour, lab) in cols.items():
        v = d[c].to_numpy(float) / 1e3; ax.barh(y, v, left=np.where(v >= 0, pos, neg), color=colour, height=0.6, label=lab); pos += np.maximum(v, 0); neg += np.minimum(v, 0)
    for i, r in enumerate(d.itertuples()): ax.text(neg[i] - 0.05, i, minus(f"{r.difference / 1e3:+.1f}  ({r.difference_pct:+.0f}%)"), va="center", ha="right", fontweight="bold")
    ax.axvline(0, color=s.INK, lw=1); ax.set_yticks(y, d.country); ax.set_xticks([]); ax.grid(False); ax.legend(loc="upper right", ncol=1); ax.set_xlim(neg.min() * 1.32, 0.95)
    s.title(fig, "Every country is below its gross profit plan" if (t.difference < 0).all() else "Most countries are below their gross profit plan", "Difference between actual and plan by cause, 2025, EUR million", top=0.85); s.save(fig, "fig03_countries")


def mix(t):
    d = t.sort_values("plan_margin_pct"); fig, ax = plt.subplots(figsize=(11, 4.6))
    ax.scatter(d.plan_margin_pct, d.against_plan_pct, s=d.plan_revenue_m * 28, color=[s.RED if v < 0 else s.BLUE for v in d.against_plan_pct], alpha=0.8, lw=0); ax.axhline(0, color=s.INK, lw=1, ls=(0, (4, 3)))
    for r in d.itertuples(): ax.annotate(f"{r.family}\n{minus(f'{r.against_plan_pct:+.1f}%')}", (r.plan_margin_pct, r.against_plan_pct), xytext=(0, 14 + np.sqrt(r.plan_revenue_m * 28) / 2), textcoords="offset points", ha="center", fontweight="bold")
    ax.set_xlabel("Planned gross margin, %"); ax.set_ylabel("Revenue against plan, %"); ax.set_xlim(20, 50); ax.set_ylim(-12, 16); ax.grid(axis="both")
    s.title(fig, "The company sold more of what earns little", "Product families 2025. Bubble size: planned revenue.", top=0.86); s.save(fig, "fig04_product_mix")


def costs(t):
    d = t[(t.department == "All departments") & (t.cost_type != "All types")].sort_values("difference"); y = np.arange(len(d)); fig, ax = plt.subplots(figsize=(11, 4.6))
    ax.barh(y, d.difference, color=[s.RED if v > 0 else s.GREEN for v in d.difference], height=0.62)
    for i, r in enumerate(d.itertuples()): ax.text(r.difference + (18 if r.difference >= 0 else -18), i, minus(f"{r.difference:+,.0f}  ({r.difference_pct:+.0f}%)"), va="center", ha="left" if r.difference >= 0 else "right", fontweight="bold")
    ax.axvline(0, color=s.INK, lw=1); ax.set_yticks(y, d.cost_type); ax.set_xticks([]); ax.grid(False); ax.set_xlim(-1100, 1500)
    s.title(fig, "Freight is over the plan, open positions hide part of it", "Running costs against plan by type, 2025, EUR thousand", top=0.86); s.save(fig, "fig05_running_costs")


def december(m, t):
    fig, ax = plt.subplots(figsize=(11, 4.4)); x = np.arange(12); ax.bar(x, m.actual, color=[s.BLUE] * 11 + [s.RED], width=0.62); ax.step(np.r_[-0.5, x + 0.5], np.r_[m.plan.iloc[0], m.plan], where="pre", color=s.INK, lw=1.5, ls=(0, (4, 3))); ax.text(11.55, m.plan.iloc[-1], "plan", va="center")
    pct = t[(t.year == 2025) & (t.kind == "Can be postponed")].iloc[0]; ax.text(11, m.actual.iloc[-1] + 0.05, f"{pct.december_pct_of_plan:.0f}%\nof plan", ha="center", fontweight="bold", color=s.RED); ax.text(5, m.plan.iloc[0] + 0.12, f"January to November: {pct.january_to_november_pct_of_plan:.0f}% of plan", ha="center", color=s.MUTED)
    ax.set_xticks(x, list("JFMAMJJASOND")); ax.set_yticks([]); ax.grid(False); ax.set_ylim(0, m.actual.max() * 1.25)
    s.title(fig, "What was saved until November was spent in December", "Costs that can be postponed (advertising, external services, software, travel), 2025", top=0.86); s.save(fig, "fig06_december")


def forecasts(t):
    d = t[t.country != "All countries"].sort_values("bias_pct"); y = np.arange(len(d)); fig, ax = plt.subplots(figsize=(11, 4.9)); ax.barh(y, d.bias_pct, color=[s.RED if v > 4 else s.AMBER if v < -4 else s.GREY for v in d.bias_pct], height=0.62); ax.axvline(0, color=s.INK, lw=1)
    for i, r in enumerate(d.itertuples()): ax.text(r.bias_pct + (0.4 if r.bias_pct >= 0 else -0.4), i, minus(f"{r.bias_pct:+.0f}%"), va="center", ha="left" if r.bias_pct >= 0 else "right", fontweight="bold")
    ax.set_yticks(y, d.country); ax.set_xticks([]); ax.grid(False); ax.set_xlim(-16, 20); ax.text(-15.5, len(d) - 0.35, "forecast too low", color=s.MUTED, va="center"); ax.text(19.5, len(d) - 0.35, "forecast too high", color=s.MUTED, va="center", ha="right"); ax.set_ylim(-0.6, len(d))
    s.title(fig, "Italy and Spain always forecast too much, Poland and Germany too little", "Sales forecasts against real sales, 2025, all horizons", top=0.86); s.save(fig, "fig07_forecast_bias")


def abc(t):
    fig, ax = plt.subplots(figsize=(11, 4.6)); col = {"A": s.BLUE, "B": s.SKY, "C": s.LIGHT}; ax.bar(t["rank"], t.share_pct * 5, color=[col[k] for k in t.abc], width=0.8); ax.plot(t["rank"], t.running_share_pct, color=s.NAVY, lw=3)
    for k, share in (("A", 70), ("B", 90), ("C", 100)): d = t[t.abc == k]; ax.text(d["rank"].mean(), 106, f"{k}: {len(d)} products", ha="center", fontweight="bold", color=s.INK); ax.axvline(d["rank"].max() + 0.5, color=s.LIGHT, lw=1)
    ax.set_ylim(0, 114); ax.set_yticks([0, 25, 50, 75, 100]); ax.yaxis.set_major_formatter("{x:.0f}%"); ax.set_xlabel("Products, best seller first"); ax.set_xlim(0, len(t) + 1)
    s.title(fig, f"{(t.abc == 'A').sum()} of {len(t)} products bring in 70% of the revenue", "Line: running share of revenue 2025. Bars: single products (not to scale).", top=0.86); s.save(fig, "fig08_abc")


def stock(t):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4)); y = np.arange(3)[::-1]
    axes[0].barh(y + 0.19, t.sales_share_pct, 0.36, color=s.SKY, label="Share of sales"); axes[0].barh(y - 0.19, t.stock_share_pct, 0.36, color=s.BLUE, label="Share of stock"); axes[1].barh(y, t.months_in_stock, 0.55, color=[s.BLUE, s.BLUE, s.RED])
    for i, r in zip(y, t.itertuples()): axes[0].text(r.sales_share_pct + 1, i + 0.19, f"{r.sales_share_pct:.0f}%", va="center", color=s.MUTED); axes[0].text(r.stock_share_pct + 1, i - 0.19, f"{r.stock_share_pct:.0f}%", va="center", fontweight="bold"); axes[1].text(r.months_in_stock + 0.1, i, f"{r.months_in_stock:.1f} months", va="center", fontweight="bold")
    for ax in axes: ax.set_yticks(y, [f"Class {k}" for k in t.abc]); ax.set_xticks([]); ax.grid(False)
    axes[0].legend(loc="lower right"); axes[0].set_xlim(0, 82); axes[1].set_xlim(0, 7.4); axes[1].set_title("How long the stock would last", loc="left", fontsize=11, color=s.MUTED); axes[0].set_title("Stock and sales", loc="left", fontsize=11, color=s.MUTED)
    s.title(fig, "Slow products fill the warehouse, best sellers run short", f"December 2025. Class A could deliver only {t.delivered_from_stock_pct[0]:.0f}% of orders, B and C all of them.", top=0.76); s.save(fig, "fig09_stock")


def main():
    s.apply()
    t, month = run_queries()
    profit_and_loss(t["q01"]); bridge(t["q02"]); countries(t["q03"]); mix(t["q04"]); costs(t["q05"]); december(month, t["q06"]); forecasts(t["q07"]); abc(t["q08"]); stock(t["q09"])
    p, b, m = t["q01"].set_index("line"), t["q02"].set_index("step").amount_m, t["q04"].set_index("family"); d = t["q06"][(t["q06"].year == 2025) & (t["q06"].kind == "Can be postponed")].iloc[0]
    c = t["q05"][(t["q05"].department == "All departments")].set_index("cost_type"); f, k, st = t["q07"].set_index("country"), t["q08"], t["q09"].set_index("abc"); w = t["q03"].iloc[0]
    save_results("sql", {
        "revenue": f"{p.actual_m['1 Revenue']:.1f}", "revenue_vs_plan": minus(f"{p.against_plan_pct['1 Revenue']:.1f}%"), "profit": f"{p.actual_m['5 Operating profit']:.1f}", "profit_plan": f"{p.plan_m['5 Operating profit']:.1f}", "profit_gap": f"{-p.against_plan_m['5 Operating profit']:.1f}",
        "profit_vs_plan": f"{-p.against_plan_pct['5 Operating profit']:.0f}%", "b_cost": f"{-b['6 Unit costs']:.1f}", "b_price": f"{-b['4 Prices']:.1f}", "b_running": f"{-b['7 Running costs']:.1f}", "b_mix": f"{-b['3 Mix']:.1f}", "b_volume": f"{-b['2 Volume']:.1f}", "b_currency": f"{-b['5 Currencies']:.1f}",
        "power_tools": minus(f"{m.against_plan_pct['Power Tools']:.1f}%"), "cleaning": f"+{m.against_plan_pct['Cleaning']:.1f}%", "margin_power": f"{m.plan_margin_pct['Power Tools']:.0f}%", "margin_cleaning": f"{m.plan_margin_pct['Cleaning']:.0f}%",
        "freight_pct": f"{c.difference_pct['Freight']:.0f}%", "freight_m": f"{c.difference['Freight'] / 1e3:.1f}", "personnel_m": f"{-c.difference['Personnel'] / 1e3:.1f}", "energy_pct": f"{c.difference_pct['Energy']:.0f}%",
        "december": f"{d.december_pct_of_plan:.0f}%", "until_november": f"{d.january_to_november_pct_of_plan:.0f}%", "bias_italy": f"+{f.bias_pct['Italy']:.0f}%", "bias_poland": minus(f"{f.bias_pct['Poland']:.0f}%"), "bias_germany": minus(f"{f.bias_pct['Germany']:.0f}%"), "error_all": f"{f.error_pct['All countries']:.1f}%",
        "a_products": f"{(k.abc == 'A').sum()}", "n_products": f"{len(k)}", "months_c": f"{st.months_in_stock['C']:.1f}", "months_a": f"{st.months_in_stock['A']:.1f}", "delivered_a": f"{st.delivered_from_stock_pct['A']:.1f}%", "stock_c": f"{st.stock_share_pct['C']:.0f}%", "stock_total": f"{st.stock_m.sum():.1f}",
        "worst_country": f"{w.country}", "worst_country_m": f"{-w.difference / 1e3:.1f}",
    })
    print("10 queries and 9 charts written to reports/")


if __name__ == "__main__":
    main()
