"""Offline exhibit calculations. No numerical reference files are read by calculate()."""
import csv
import json
import math
from evidence import evidence

from policy import Model, simulate
from reserves import coverage, portfolio, timing
from table1 import monthly_bounds, read
from value import valuation, other_results


def calculate(data, table1, local):
    observed = json.loads((data / "observations.json").read_text())
    flows = read(data / "intervention.csv")
    purchases, sales, _ = zip(*monthly_bounds(flows))
    opening, *market = read(data / "market.csv")
    if opening["month"] != "2024-12" or [m["month"] for m in market] != [r["month"] for r in flows]:
        raise ValueError("Market dates and monthly flows do not match")
    prices = read(data / "cpi.csv")
    if [r["month"] for r in prices] != [f"{2024+t//12}-{1+t%12:02d}" for t in range(1,33)]:
        raise ValueError("Missing CPI history")
    relatives = [float(x["previous_month_100"])/100 for x in prices]
    history = read(data / "history.csv")
    if [r["month"] for r in history] != [f"{2015+t//12}-{1+t%12:02d}" for t in range(10,120)]:
        raise ValueError("Missing intervention history")
    gdp = {r["year"]:float(r["gdp_usd"])/1e6 for r in read(data/"gdp.csv")}
    past = [100*float(r["net_usdm"])/gdp[r["month"][:4]] for r in history[-60:]]
    model = Model(market, gdp["2024"], past, list(map(float,purchases)), list(map(float,sales)))
    paths, stats = simulate(model)
    yields = [local["sofr"][x["month"]] for x in market]
    lots = portfolio(model.purchases, yields)

    # Follow the original nine-decimal interface between the policy and account
    # modules. The benchmark comparison precedes all manuscript rounding.
    rows = []
    base = 1.
    for i, m in enumerate(market):
        gross = 100 * math.prod(relatives[i:i+12])
        base *= relatives[i+11]
        prior = rows[i-12]["relative_cpi"] if i >= 12 else 1.
        ratio = prior * (100+round(gross-100+paths["central"][2][i],9))/(100+round(gross-100,9))
        if ratio <= 0:
            raise ValueError("Nonpositive counterfactual price index")
        rows.append(dict(month=m["month"], observed=float(m["gel_per_usd"]),
                         purchases=model.purchases[i], policy=float(m["policy_pct"]),
                         policy_alt=round(paths["central"][1][i],9), sofr=yields[i],
                         relative_cpi=ratio, alternative_cpi=base*ratio, lot=lots[i],
                         **{key:round(path[0][i],9) for key,path in paths.items()}))
    stats["observed_gain_pct"] = 100*(float(opening["gel_per_usd"])/rows[-1]["observed"]-1)
    risk = coverage(data,rows,history,float(observed["end_gross_usdm"]),float(observed["end_gold_usdm"]))
    table2 = timing(model,rows,risk)
    table3, financial = valuation(rows,risk["target_share"],observed["gdp_2025_usdm"])
    extra = other_results(read(data/"reserve_accounts.csv"), rows, observed, table1)
    tests = evidence(data, rows, opening, history, gdp, observed, model.sales, local["vix"])
    return rows, dict(evidence=tests, fx=stats, coverage=risk, timing=table2, financing=table3,
                      valuation=financial, other=extra)


def compare(actual, reference, name, tolerance=1e-6):
    """Check structure before numbers. Never match missing, duplicate or nonfinite entries."""
    if isinstance(reference, dict):
        if actual.keys() != reference.keys():
            raise ValueError(f"{name} fields differ: {actual.keys() ^ reference.keys()}")
        for key, value in reference.items():
            compare(actual[key], value, f"{name}.{key}", tolerance)
    elif isinstance(reference, list):
        if len(actual) != len(reference):
            raise ValueError(f"{name} has incorrect length")
        for i, value in enumerate(reference):
            compare(actual[i], value, f"{name}[{i}]", tolerance)
    elif isinstance(reference, str):
        if actual != reference:
            raise ValueError(f"Unexpected {name}: {actual}")
    elif not math.isfinite(actual) or not math.isfinite(reference) or abs(actual-reference) > tolerance:
        raise ValueError(f"{name} differs: {actual} versus {reference}")


def verify(rows, results, output):
    targets = read(output/"paths.csv")
    if len(targets) != 21:
        raise ValueError("Expected 21 benchmark months")
    for r, t in zip(rows,targets,strict=True):
        if r["month"] != t["month"]:
            raise ValueError("Different reference month")
        for key in ("observed","purchases","conservative","central","aggressive","policy_alt",
                    "relative_cpi","lot","usable","need","gap_target","gap_full","gap_none","public"):
            compare(r[key], float(t[key]), f"{r['month']}.{key}", 1e-7)
    compare(results,json.loads((output/"checks.json").read_text()),"results")


def fmt(value, places=2):
    if abs(value) < .5*10**(-places):
        value = 0.
    return f"{value:.{places}f}".replace("-","−")


def render2(table):
    lines = ["**Table 2. Purchase timing at USD 5 billion of gross reserves in September 2026**", "",
             "| Purchase schedule | Gross purchases (USD billion) | September exchange rate (GEL per USD) | Net interest expense (GEL million) | Month-ends with a shortfall (of 21) |",
             "|---|---:|---:|---:|---:|"]
    for label, (buys, rate, net, count) in table.items():
        lines.append(f"| {label} | {fmt(buys/1000,3)} | {fmt(rate,4)} | {fmt(net)} | {count} |")
    return "\n".join(lines) + "\n"


def render3(table):
    lines = ["**Table 3. Financing costs and required insurance benefits**"]
    labels = ["Unremunerated balances", "Half remunerated at the policy rate",
              "All remunerated at the policy rate", "Half displaces NBG refinancing loans"]
    panels = [
        ("A", "Incremental NBG interest, full purchases relative to suspension, January 2025–September 2026",
         "Assumed lari financing | Lari interest paid or forgone (GEL million) | Interest on dollar assets (GEL million) | Net interest cost (GEL million)"),
        ("B", "National insurance benefit of full purchases relative to suspension",
         "Reduction in annual crisis risk (percentage points) | Annual risk with full purchases (percent) | Expected loss averted (GEL million) | Benefit less opportunity cost (GEL million)"),
        ("C", "Break-even for full purchases relative to the proportional USD 5 billion policy",
         "Annual return above the reserve yield (percentage points) | Additional opportunity cost (GEL million) | Required reduction in annual crisis risk (percentage points) | Break-even annual risk with full purchases (percent)"),
    ]
    for key, title, columns in panels:
        align = "|---|---:|---:|---:|" if key=="A" else "|---:|---:|---:|---:|"
        lines.extend(["",f"*Panel {key}. {title}*","",f"| {columns} |",align])
        for i, row in enumerate(table[key]):
            cells = [fmt(x) for x in row]
            if key=="A":
                cells.insert(0,labels[i])
            elif i==1:
                cells = [f"**{x}**" for x in cells]
            lines.append("| "+" | ".join(cells)+" |")
    return "\n".join(lines)+"\n"


def write(rows, results, directory):
    import figures
    with (directory/"monthly.csv").open("w", newline="", encoding="utf-8") as f:
        fields = [key for key in rows[0] if key != "sofr"]
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (directory/"calculations.json").write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")
    (directory/"table2.md").write_text(render2(results["timing"]),encoding="utf-8")
    (directory/"table3.md").write_text(render3(results["financing"]),encoding="utf-8")
    figures.lari(rows,directory)
    figures.protection(rows,results["coverage"],directory)
