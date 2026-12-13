"""Conditional coverage and acquisition timing. Reserve quantities are USD millions."""
import math
from itertools import accumulate

from policy import CASES
from table1 import read


TARGET = 5000.0


def portfolio(purchases, rates):
    balance = 0.
    lots = []
    for buy, rate in zip(purchases, rates, strict=True):
        balance += balance * rate / 1200 + buy
        lots.append(balance)
    return lots


def need(due, sales, scale, bank=0., outside=0., horizon=12):
    """Maximum cumulative drain, placing each maturity bucket at its end."""
    cash = [x * scale for x in sales]
    cash[0] += bank
    prior = 0.
    for month, total in zip((1, 3, 12), due, strict=True):
        delta = total - prior
        cash[month-1] += delta - outside * max(delta, 0.)
        prior = total
    return max(accumulate(cash[:horizon], initial=0.))


def coverage(data, rows, history, gross, gold):
    imports = {r["month"]:float(r["imports_usdm"]) for r in read(data/"imports.csv")}
    base = imports["2020-01"] + imports["2020-02"]
    sales = [-float(r["net_usdm"]) for r in history if "2020-04" <= r["month"] <= "2021-03"]
    if len(sales) != 12 or min(sales) < 0:
        raise ValueError("Expected twelve months of historical net sales")
    floor = gross - rows[-1]["lot"]
    share = (TARGET - floor) / (gross - floor)
    if not 0 < share < 1:
        raise ValueError("Target stock outside the policy range")

    for i, (r, a) in enumerate(zip(rows, read(data/"liquidity.csv"), strict=True)):
        if a["month"] != r["month"]:
            raise ValueError("Assets and intervention dates differ")
        lags = [f"{2025 + t//12}-{t%12+1:02d}" for t in (i-2, i-1)]
        scale = sum(imports[m] for m in lags) / base
        due = [float(a["due"+h]) for h in ("1","3","12")]
        cash, bonds = float(a["deposits"]), float(a["securities"])
        usable = cash + bonds + min(float(a["other"]), 0.)
        required = need(due, sales, scale)
        low = usable - r["lot"]
        if low < 0:
            raise ValueError("No-purchase portfolio cannot settle retained sales")
        r.update(usable=usable, need=required, public=need(due,sales,0.),
                 gap_none=max(0., required-low), gap_full=max(0., required-usable),
                 gap_target=max(0., required-low-share*r["lot"]))

    # Each additional dollar has the observed September deposit/security mix.
    haircut = .05
    call = 100.
    per_dollar = (cash + (1-haircut)*bonds) / (cash + bonds)
    discounted = usable - haircut*bonds
    joint = need(due,sales,scale,bank=call)
    target_assets = discounted - (gross-TARGET)*per_dollar
    breaches = [h for h in range(1, 13) if need(due,sales,scale,bank=call,horizon=h) > target_assets]
    if any(r["public"] > r["usable"]-(1-share)*r["lot"] for r in rows):
        raise ValueError("Public payments uncovered at proportional holdings")
    gains = [r["gap_target"]-r["gap_full"] for r in rows]
    out = dict(public_peaks=[need(due, sales, 0., horizon=h) for h in (1,3)],
               scaled_fraction=(required-low)/rows[-1]["lot"],
               scaled_sales=scale*sum(sales), gap_at_4000=max(0., required-usable+gross-4000),
               illiquid=gross-usable, joint_first_breach=breaches[0] if breaches else None,
               discounted_target=target_assets, financing_relief=required-need(due,sales,scale,outside=.5),
               first_gap=next(r["month"] for r in rows if r["gap_full"] > 0),
               largest_improvement=rows[gains.index(max(gains))]["month"],
               improvement_usdm=max(gains),
               closed=sum(r["gap_target"] > 0 and r["gap_full"] == 0 for r in rows),
               narrowed=sum(0 < r["gap_full"] < r["gap_target"] for r in rows),
               stock_low=floor, stock_full=gross, target_share=share,
               public_threshold=gross + rows[-1]["public"] - usable,
               scaled_threshold=gross + required - usable,
               joint_threshold=gross + (joint-discounted)/per_dollar,
               public_gap=rows[-1]["public"]-low, scaled_gap=required-low,
               joint_gap=joint-(discounted-rows[-1]["lot"]*per_dollar),
               target_joint_gap=max(0.,joint-target_assets),
               haircut_headroom=target_assets-required,
               nominal_threshold=gross + need(due,sales,1.) - usable,
               gold_threshold=gross + required - usable - gold,
               outside_threshold=gross + need(due,sales,scale,outside=.5) - usable,
               deposits_only_gap=max(0., required-(usable-bonds)),
               scale=scale, sales=sum(sales), scaled_purchases=sum(r["purchases"] for r in rows)
               * (required-low) / rows[-1]["lot"])
    return out


def timing(model, rows, coverage):
    """Revalue each new schedule at its own exchange rates and policy rates."""
    buys = model.purchases
    yields = [r["sofr"] for r in rows]
    factors = [math.prod(1+y/1200 for y in yields[i+1:]) for i in range(len(rows))]
    target = TARGET - coverage["stock_low"]

    def allocate(order):
        result = [0.] * len(rows)
        remaining = target
        for i in order:
            result[i] = min(buys[i], remaining / factors[i])
            remaining = max(0., remaining - result[i]*factors[i])
        if remaining > 1e-7:
            raise ValueError("Unattainable schedule")
        return result

    schedules = {
        "Earliest": allocate(range(len(rows))),
        "Proportional": [coverage["target_share"]*b for b in buys],
        "Latest": allocate(reversed(range(len(rows)))),
    }
    results = {}
    for name, retained in schedules.items():
        omitted = [b-q for b,q in zip(buys,retained)]
        quotes, rates, _ = model.solve(CASES[1], omitted=omitted)
        lot = principal = expense = income = 0.
        failures = 0
        for r, purchase, quote, rate in zip(rows,retained,quotes,rates,strict=True):
            interest = lot*r["sofr"]/1200
            income += interest*quote
            expense += .5*principal*rate/1200
            principal += purchase*quote
            lot += interest + purchase
            available = r["usable"] - r["lot"] + lot
            if available < -1e-7:
                raise ValueError("Negative available foreign currency")
            failures += int(r["need"] > available + 1e-7)
        if abs(lot-target) > 1e-7:
            raise ValueError("Terminal stock differs from target")
        results[name] = (sum(retained), quotes[-1], expense-income, failures)
    return results
