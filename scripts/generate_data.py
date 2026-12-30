"""Create the synthetic source files in data/raw.

The company, its products and its figures are invented. Every pattern that was built in on purpose
is listed in data/README.md. Fixed seed: the script always writes the same files.
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
rng = np.random.default_rng(11)
MONTHS = pd.date_range("2024-01-01", "2025-12-01", freq="MS")

# country, iso, currency, region, size, actual demand against plan, bias of the sales forecast
COUNTRIES = [
    ("Germany", "DE", "EUR", "Central Europe", 0.27, -0.020, -0.06), ("France", "FR", "EUR", "Western Europe", 0.16, -0.020, 0.02), ("Italy", "IT", "EUR", "Southern Europe", 0.12, -0.045, 0.13),
    ("Spain", "ES", "EUR", "Southern Europe", 0.09, 0.005, 0.10), ("United Kingdom", "GB", "GBP", "Western Europe", 0.10, -0.030, 0.04), ("Poland", "PL", "PLN", "Central Europe", 0.07, 0.060, -0.09),
    ("Switzerland", "CH", "CHF", "Central Europe", 0.06, 0.010, -0.02), ("Austria", "AT", "EUR", "Central Europe", 0.05, -0.010, 0.00), ("Sweden", "SE", "SEK", "Northern Europe", 0.05, -0.015, 0.05), ("Netherlands", "NL", "EUR", "Western Europe", 0.03, 0.020, 0.01),
]
# family: plant, median plan price, gross margin, sales share, demand against plan, price against plan, unit cost against plan
FAMILIES = {
    "Power Tools": ("Germany", 138, 0.46, 0.36, -0.060, -0.010, 0.022), "Garden": ("Germany", 92, 0.38, 0.23, -0.020, -0.028, 0.030), "Hand Tools": ("Poland", 24, 0.41, 0.14, 0.020, 0.004, 0.012),
    "Accessories": ("Poland", 11, 0.30, 0.13, 0.095, 0.002, 0.018), "Cleaning": ("Czechia", 64, 0.24, 0.14, 0.100, -0.006, 0.025),
}
SEASON = {"Power Tools": [.86, .88, .98, 1.02, 1.0, .98, .92, .88, 1.02, 1.1, 1.18, 1.18], "Garden": [.35, .55, 1.25, 1.75, 1.85, 1.55, 1.15, .90, .85, .70, .55, .55], "Hand Tools": [.92, .94, 1.02, 1.04, 1.02, 1.0, .94, .90, 1.02, 1.06, 1.08, 1.06],
          "Accessories": [.90, .92, 1.0, 1.04, 1.04, 1.02, .96, .92, 1.02, 1.06, 1.08, 1.04], "Cleaning": [.85, .95, 1.2, 1.2, 1.1, 1.0, .9, .85, .95, 1.0, 1.0, 1.0]}
FX = {"EUR": (1, 1, 1), "GBP": (1.170, 1.180, 1.152), "CHF": (1.045, 1.040, 1.066), "PLN": (0.232, 0.234, 0.2335), "SEK": (0.0875, 0.0880, 0.0868)}     # EUR per unit: 2024, plan 2025, 2025
# department, site, cost type, plan per year (EUR thousand), actual against plan, can be postponed
COSTS = [
    ("Production", "Plant Germany", "Personnel", 5200, -0.02, 0), ("Production", "Plant Germany", "Energy", 1450, 0.12, 0), ("Production", "Plant Germany", "Maintenance", 980, 0.03, 0), ("Production", "Plant Poland", "Personnel", 2100, 0.01, 0),
    ("Production", "Plant Poland", "Energy", 640, 0.10, 0), ("Production", "Plant Poland", "Maintenance", 420, 0.02, 0), ("Production", "Plant Czechia", "Personnel", 1500, 0.00, 0), ("Production", "Plant Czechia", "Energy", 480, 0.09, 0), ("Production", "Plant Czechia", "Maintenance", 300, -0.01, 0),
    ("Logistics", "Plant Germany", "Freight", 3900, 0.17, 0), ("Logistics", "Plant Poland", "Freight", 1700, 0.15, 0), ("Logistics", "Plant Czechia", "Freight", 1100, 0.14, 0), ("Logistics", "Headquarters", "Personnel", 1300, -0.01, 0),
    ("Sales", "Sales offices", "Personnel", 6800, -0.05, 0), ("Sales", "Sales offices", "Travel", 720, -0.02, 1), ("Sales", "Sales offices", "External services", 460, 0.01, 1),
    ("Marketing", "Headquarters", "Personnel", 1500, -0.04, 0), ("Marketing", "Headquarters", "Advertising", 3600, 0.01, 1), ("Marketing", "Headquarters", "External services", 640, 0.02, 1),
    ("IT", "Headquarters", "Personnel", 1900, -0.07, 0), ("IT", "Headquarters", "Software", 1500, 0.08, 1), ("IT", "Headquarters", "External services", 900, 0.11, 1),
    ("Research", "Headquarters", "Personnel", 2400, -0.03, 0), ("Research", "Headquarters", "External services", 700, 0.00, 1),
    ("Finance and HR", "Headquarters", "Personnel", 2300, -0.02, 0), ("Finance and HR", "Headquarters", "External services", 620, 0.03, 1), ("Finance and HR", "Headquarters", "Travel", 140, -0.05, 1),
]
NAMES = {
    "Power Tools": "Cordless Drill|Impact Driver|Angle Grinder|Circular Saw|Jigsaw|Rotary Hammer|Belt Sander|Planer|Multi Tool|Heat Gun|Router|Mitre Saw|Nail Gun|Drill Press",
    "Garden": "Lawn Mower|Hedge Trimmer|Leaf Blower|Chainsaw|Grass Trimmer|Pressure Sprayer|Garden Shredder|Robot Mower|Scarifier|Pole Saw|Water Pump|Log Splitter",
    "Hand Tools": "Hammer|Screwdriver Set|Wrench Set|Pliers Set|Tape Measure|Spirit Level|Hand Saw|Utility Knife|Socket Set|Clamp Set|Chisel Set|Tool Box|Staple Gun",
    "Accessories": "Drill Bit Set|Saw Blade|Sanding Paper|Battery Pack|Charger|Cutting Disc|Work Gloves|Safety Glasses|Screw Box|Extension Cable|Blade Oil|Carry Case",
    "Cleaning": "Pressure Washer|Wet Dry Vacuum|Steam Cleaner|Floor Sweeper|Window Vacuum|Surface Cleaner|Foam Nozzle|Hose Reel|Workshop Vacuum",
}


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    c = pd.DataFrame(COUNTRIES, columns=["country", "iso", "currency", "region", "size", "demand", "bias"])
    p = []
    for fam, (plant, price, gm, share, *_) in FAMILIES.items():
        for i, n in enumerate(NAMES[fam].split("|")):
            pr = round(float(price * rng.lognormal(0, 0.45)), 0) - 0.05
            p.append((f"P{len(p) + 1:03d}", n, fam, plant, pr, round(pr * (1 - gm + rng.normal(0, 0.03)), 2), share / (i + 1.3) ** 1.05, rng.choice([1, 2, 3], p=[.35, .45, .20])))
    p = pd.DataFrame(p, columns=["sku", "product", "family", "plant", "price", "cost", "weight", "lead_time_months"])
    p["weight"] *= p.family.map({k: v[3] for k, v in FAMILIES.items()}) / p.groupby("family").weight.transform("sum")
    p.loc[p["product"].isin(["Drill Press", "Log Splitter", "Chisel Set", "Floor Sweeper", "Blade Oil"]), "weight"] *= 0.12          # products nearly nobody buys any more
    noise_sku = rng.uniform(0.05, 0.13, len(p)) + 0.30 * np.exp(-250 * p.weight / p.weight.sum())
    revenue_plan = 172e6

    rows, months = [], len(MONTHS)
    fam = p.family.to_numpy(); fdem, fpr, fco = (np.array([FAMILIES[f][k] for f in fam]) for k in (4, 5, 6)); season = np.array([SEASON[f] for f in fam]); season = season / season.mean(1, keepdims=True)
    taste = rng.lognormal(0, 0.18, (len(p), len(c)))
    for t, m in enumerate(MONTHS):
        k = m.month - 1
        for j, r in c.iterrows():
            base = revenue_plan / 12 * r["size"] / c["size"].sum() * p.weight * taste[:, j] * season[:, k] / p.price
            fx24, fxp, fx25 = FX[r.currency]
            local_price = p.price / fxp
            if m.year == 2024:
                u = base * 0.955 * rng.lognormal(0, noise_sku); rows.append(pd.DataFrame({"month": m, "country": r.iso, "sku": p.sku, "scenario": "Actual", "units": u, "price_local": local_price * 0.985 * rng.normal(1, .008, len(p)), "unit_cost": p.cost * 0.978 * rng.normal(1, .006, len(p))}))
            else:
                rows.append(pd.DataFrame({"month": m, "country": r.iso, "sku": p.sku, "scenario": "Plan", "units": base, "price_local": local_price, "unit_cost": p.cost}))
                ramp = 0.6 + 0.8 * k / 11
                u = base * (1 + r.demand) * (1 + fdem * ramp) * rng.lognormal(0, noise_sku); extra = -0.02 if (r.iso in ("DE", "FR")) else 0.0
                rows.append(pd.DataFrame({"month": m, "country": r.iso, "sku": p.sku, "scenario": "Actual", "units": u, "price_local": local_price * (1 + fpr + np.where(fam == "Garden", extra, 0)) * rng.normal(1, .008, len(p)), "unit_cost": p.cost * (1 + fco * ramp) * rng.normal(1, .006, len(p))}))
    s = pd.concat(rows, ignore_index=True); s["units"] = s.units.round().astype(int); s["price_local"] = s.price_local.round(2); s["unit_cost"] = s.unit_cost.round(2)

    fx = [(m, cur, sc, round(v * (1 if sc == "Plan" or cur == "EUR" else rng.normal(1, .006)), 5)) for m in MONTHS for cur, (a, b, d) in FX.items() for sc, v in ([("Actual", a)] if m.year == 2024 else [("Plan", b), ("Actual", d)])]
    fx = pd.DataFrame(fx, columns=["month", "currency", "scenario", "eur_per_unit"])

    # running costs: some can be postponed. They stay low for ten months and jump in December.
    o = []
    for dep, site, typ, plan, dev, soft in COSTS:
        shape = np.ones(12) / 12 if typ not in ("Freight", "Energy") else np.array([1.08, 1.0, 1.05, 1.05, 1.0, .97, .93, .85, .97, 1.02, 1.05, 1.03]) / 12
        hold, keen = rng.uniform(0.10, 0.22), rng.uniform(0.75, 1.0)
        for y in (2024, 2025):
            pl = plan * (0.965 if y == 2024 else 1) * shape / shape.sum(); d = dev if y == 2025 else dev * 0.35
            act = pl * (1 + d) * rng.normal(1, 0.025 if not soft else 0.07, 12)
            if soft:
                act[:11] *= 1 - hold; left = pl[:11].sum() * (1 + d) - act[:11].sum(); act[11] = pl[11] * (1 + d) + keen * left * rng.normal(1, .08)
            for k in range(12):
                o += [(f"{y}-{k + 1:02d}-01", dep, site, typ, "Plan", round(pl[k] * 1000)), (f"{y}-{k + 1:02d}-01", dep, site, typ, "Actual", round(act[k] * 1000))]
    o = pd.DataFrame(o, columns=["month", "department", "site", "cost_type", "scenario", "amount"])

    # sales forecasts, one to three months ahead, made by the country teams
    a = s[s.scenario == "Actual"].merge(p[["sku", "family"]], on="sku").merge(c[["iso", "currency", "bias"]], left_on="country", right_on="iso")
    a["eur"] = a.units * a.price_local * a.currency.map({k: v[1] for k, v in FX.items()})
    g = a.groupby(["month", "country", "family", "bias"], as_index=False).eur.sum(); f = []
    for h, sd in ((1, .065), (2, .085), (3, .105)):
        f.append(pd.DataFrame({"month": g.month, "country": g.country, "family": g.family, "months_ahead": h, "forecast": (g.eur * (1 + g.bias * (0.8 + 0.2 * h)) * rng.lognormal(0, sd, len(g))).round(-2).astype(int)}))
    f = pd.concat(f, ignore_index=True)

    # stock: products that sell well are short, slow products pile up
    d = s[s.scenario == "Actual"].groupby(["sku", "month"], as_index=False).units.sum().merge(p[["sku", "cost"]], on="sku"); val = (d.units * d.cost).groupby(d.sku).sum().sort_values(ascending=False); cls = (val.cumsum() / val.sum())
    cover = {k: rng.uniform(0.85, 1.35) if v <= .7 else rng.uniform(1.9, 3.0) if v <= .9 else rng.uniform(4.5, 8.5) for k, v in cls.items()}; inv = []
    for sku, x in d.groupby("sku"):
        dem = x.units.to_numpy(); ahead = np.array([dem[min(i + 1, len(dem) - 1)] for i in range(len(dem))])
        smooth = np.convolve(np.r_[dem[0], dem, dem[-1]], np.ones(3) / 3, "valid")
        stock = np.maximum(0.35 * ahead + 0.65 * smooth, 1) * cover[sku] * rng.lognormal(0, 0.12, len(dem)); short = np.clip(0.10 * (1.25 - cover[sku]) + rng.normal(0, 0.02, len(dem)), 0, .2) if cover[sku] < 1.4 else np.zeros(len(dem))
        for i, m in enumerate(x.month): inv.append((m, sku, int(round(stock[i])), int(round(dem[i] / (1 - short[i]))), int(dem[i])))
    inv = pd.DataFrame(inv, columns=["month", "sku", "stock_units", "units_ordered", "units_delivered"])

    # the kind of mess a real export has
    for df in (s, fx, f, inv): df["month"] = pd.to_datetime(df.month).dt.strftime("%Y-%m")                       # month without a day
    o["month"] = pd.to_datetime(o.month).dt.strftime("%m/%Y")                                                     # the cost system writes 03/2025
    k = rng.random(len(o)) < 0.02; o.loc[k, "department"] = o.loc[k, "department"].str.upper()
    o = pd.concat([o, o.sample(25, random_state=1)]).sort_index()                                                  # booked twice in the export
    s = pd.concat([s, s.sample(200, random_state=2)]).sort_index()

    # plan of 2024, with its own random numbers: the year ends close to the plan
    r24, plan24 = np.random.default_rng(24), []
    off_country, off_family = r24.normal(0.985, 0.022, len(c)), {f: v for f, v in zip(FAMILIES, (0.990, 0.975, 1.004, 0.985, 0.996))}
    for m in MONTHS[:12]:
        for j, r in c.iterrows():
            base = revenue_plan / 12 * r["size"] / c["size"].sum() * p.weight * taste[:, j] * season[:, m.month - 1] / p.price
            plan24.append(pd.DataFrame({"month": m.strftime("%Y-%m"), "country": r.iso, "sku": p.sku, "scenario": "Plan", "units": (base * 0.955 * off_country[j] * p.family.map(off_family)).round().astype(int),
                                        "price_local": (p.price / FX[r.currency][1] * 0.985 * 1.003).round(2), "unit_cost": (p.cost * 0.978 * 0.994).round(2)}))
    s = pd.concat([s, *plan24], ignore_index=True)
    fx24 = [(m.strftime("%Y-%m"), cur, "Plan", round(v[0] * k, 5)) for m in MONTHS[:12] for (cur, v), k in zip(FX.items(), (1, 0.994, 0.986, 1.008, 1.012))]
    fx = pd.concat([fx, pd.DataFrame(fx24, columns=fx.columns)], ignore_index=True)

    s.to_csv(RAW / "sales.csv", index=False); fx.to_csv(RAW / "exchange_rates.csv", index=False); o.to_csv(RAW / "running_costs.csv", index=False); f.to_csv(RAW / "sales_forecasts.csv", index=False)
    inv.to_csv(RAW / "stock.csv", index=False); c[["country", "iso", "currency", "region"]].to_csv(RAW / "countries.csv", index=False); p[["sku", "product", "family", "plant", "lead_time_months"]].to_csv(RAW / "products.csv", index=False)
    print(f"{len(s):,} sales rows, {len(o):,} cost rows, {len(f):,} forecast rows, {len(inv):,} stock rows")


if __name__ == "__main__":
    main()
