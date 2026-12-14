"""Historical comparisons, descriptive estimates and contract calculations."""
from calendar import monthrange
from datetime import date, timedelta
import math

import numpy as np

from rejected import refit
from table1 import read


def matches(data, quotes):
    events = [(date.fromisoformat(r["date"]), int(r["purchase"])) for r in read(data/"auctions.csv")]
    blocked = {d for d, _ in events}
    week = timedelta(days=7)

    def change(a, b):
        return 100*math.log(quotes[b]/quotes[a])

    def distance(d, c):
        return math.hypot(*(change(d-k*week, d) - change(c-k*week, c) for k in (1, 4)))

    all_pairs, isolated = [], []
    for d, buy in events:
        if not buy:
            continue
        controls = [d-k*week for k in range(2, 14)]
        options = [(distance(d, c), d-c, c) for c in controls if c.year == d.year and c not in blocked]
        if not options:
            continue
        _, _, c = min(options)
        pair = (change(d-week, d), change(c-week, c), change(d, d+week) - change(c, c+week))
        all_pairs.append(pair)
        if not any(d < b <= d+week or c < b <= c+week for b in blocked):
            isolated.append(pair)
    return {k: [len(v), *np.mean(v, axis=0).tolist()]
            for k, v in (("all_pairs", all_pairs), ("no_other_auction", isolated))}


def projection(log_quotes, flows, start, h):
    # Two lags precede the first origin. Intervention is in USD 100 million.
    t = np.arange(start, len(flows)-h)
    q = np.asarray(flows)/100
    v = np.asarray(log_quotes)
    x = np.column_stack((np.ones(len(t)), np.maximum(q[t], 0), np.maximum(-q[t], 0),
                         q[t-1], v[t-1]-v[t-2]))
    y = v[t+h] - v[t-1]
    n, k = x.shape
    beta, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank != k:
        raise ValueError("Rank-deficient projection")
    scores = x*(y - x@beta)[:, None]
    meat = scores.T@scores
    for lag in range(1, h+2):
        product = scores[lag:].T@scores[:-lag]
        meat += (1-lag/(h+2))*(product + product.T)
    bread = np.linalg.inv(x.T@x)
    se = np.sqrt(np.diag(n/(n-k)*bread@meat@bread))
    return [n, beta[1], se[1], beta[2], se[2]]


def payments(data):
    # Gross three-month principal only. No dated, usable receipts at the cutoffs.
    totals = {}
    for r in read(data/"payments.csv"):
        origin = r["origin"]
        o = date.fromisoformat(origin)
        amount = float(r["principal_sdr"])
        if amount or r["day"]:
            d = date.fromisoformat(r["day"])
            if d <= o or 12*(d.year-o.year) + d.month-o.month > 3 or amount <= 0:
                raise ValueError("Invalid payment window")
        pair = totals.setdefault(origin, {})
        key = r["kind"]
        pair[key] = pair.get(key, 0.) + amount
    return {o: [v["scheduled"]/1e6, v["paid"]/1e6] for o, v in totals.items()}


def accrued(data):
    total = 0.
    for r in read(data/"certificates.csv"):
        a, b = (date.fromisoformat(r[k]) for k in ("issue", "maturity"))
        face, cash = float(r["face_gel"]), float(r["cash_gel"])
        start, end = max(a, date(2025, 1, 1)), min(b, date(2026, 10, 1))
        if start >= end or min(face, cash) <= 0:
            raise ValueError("Invalid certificate terms")
        def book(day):
            return cash*(face/cash)**((day-a).days/(b-a).days)
        total += book(end)-book(start)
    return total/1e6


def evidence(data, rows, opening, history, gdp, obs, sales, vix):
    quotes = {date.fromisoformat(r["date"]): float(r["gel_per_usd"]) for r in read(data/"quotes.csv")}
    out = matches(data, quotes)
    quotes[date(2024, 12, 31)] = float(opening["gel_per_usd"])
    flows = [float(r["net_usdm"]) for r in history]
    logs = []
    for r in history:
        y, m = map(int, r["month"].split("-"))
        logs.append(100*math.log(quotes[date(y, m, monthrange(y, m)[1])]))
    out["full_0"] = projection(logs, flows, 2, 0)
    out["full_12"] = projection(logs, flows, 2, 12)
    out["2020_onward_12"] = projection(logs, flows, len(flows)-60, 12)
    limit = max(flows[2:])
    out["support"] = [limit, sum(r["purchases"]-s > limit for r, s in zip(rows, sales, strict=True))]
    out["rejected"] = refit(data, logs, flows, rows, opening, gdp, sales, vix)
    out["principal_sdrm"] = payments(data)
    out["coupon_usdm"] = 500*.06875/2  # Ministry of Finance (2011), conditions 4–5
    out["certificates_gelm"] = accrued(data)
    stock, = [float(r["value_usdm"]) for r in read(data/"reserve_accounts.csv")
              if r["series"] == "gross_reserves" and r["period"] == "2025-12-31"]
    a = obs["ara"]
    debt = a["one_year_non_di_principal_usdm"]
    rest = a["portfolio_liabilities_usdm"] + a["other_investment_liabilities_usdm"] - debt
    out["ara"] = {}
    for money in ("M2", "M3"):
        metric = .05*(a["exports_usdm"] + a[money]) + .30*debt + .15*rest
        out["ara"][money] = [metric, 100*stock/metric]
    # Cangul and Abel (2026), Annex I. These checks do not identify an optimum.
    dollarization = .6 - .1*math.log1p(stock/obs["gdp_2025_usdm"])
    out["annex"] = [575*math.log(1.2/1.1), 100*dollarization, 10*(1+.5*dollarization)]
    return out
