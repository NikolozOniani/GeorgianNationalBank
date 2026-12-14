"""Section 3.1. Refit the rejected specification. Never supply paths to Figure 1."""
import math

import numpy as np

from table1 import read


# Adler, Lisack and Mano (2015), Table A11, column 4, in GEL per USD.
CALIBRATION = dict(rho=.971, b_gel_per_usd=[1.913, -.119, .026, -.154])


def controls(history, z):
    lag = history[-1]
    return np.array([1, lag[1], lag[0]-history[-2, 0], lag[2], *z])


def supply_controls(history, z, interest):
    return np.array([1, interest, history[-1, 1], *z])


def ols(x, y):
    coef, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank < x.shape[1] or not np.isfinite(coef).all():
        raise ValueError("Singular or nonfinite regression")
    return coef


def fit(y, z, idx, cfg):
    """Each row contains log GEL per USD times 100, the policy rate and net purchases/GDP."""
    b, rho = np.array(cfg["b_gel_per_usd"]), cfg["rho"]
    x = np.array([controls(y[:t], z[t]) for t in idx])
    w = np.array([supply_controls(y[:t], z[t], y[t, 1]) for t in idx])
    q = np.column_stack((x, y[idx, 1]))
    dy = y[idx, 0] - y[np.array(idx)-1, 0]
    target = np.array([y[t, 0] - rho*y[t-1, 0] - sum(b[j]*y[t-j, 2] for j in range(4))
                       for t in idx])
    ai, ay = ols(x, y[idx, 1]), ols(w, target)

    def residual(v):
        return v - q@ols(q, v)

    # Partial out the common regressors in the intervention equation.
    u = residual(target - w@ay)
    denominator = u@residual(dy)
    if abs(denominator) < 1e-10:
        raise ValueError("Weak or singular structural moment")
    theta = (u@residual(y[idx, 2]))/denominator
    aq = ols(q, y[idx, 2] - theta*dy)
    det = 1 - b[0]*theta
    if det <= 1e-8:
        raise ValueError("Nonpositive or near-zero clearing determinant")
    return dict(ai=ai, ay=ay, aq=aq, theta=theta, b=b, rho=rho, det=det)


def shocks(model, y, z, t):
    h = y[:t]
    x = controls(h, z[t])
    price, rate, intervention = y[t]
    return np.array([
        rate - x@model["ai"],
        price - model["rho"]*y[t-1, 0] - sum(model["b"][j]*y[t-j, 2] for j in range(4))
        - supply_controls(h, z[t], rate)@model["ay"],
        intervention - np.append(x, rate)@model["aq"] - model["theta"]*(price-y[t-1, 0])
    ])


def step(model, history, z, u, constrain=False):
    b, theta = model["b"], model["theta"]
    x = controls(history, z)
    rate = x@model["ai"] + u[0]
    lag = history[-1, 0]
    supply = (model["rho"]*lag + sum(b[j]*history[-j, 2] for j in range(1, 4))
              + supply_controls(history, z, rate)@model["ay"] + u[1])
    demand = np.append(x, rate)@model["aq"] + u[2]
    price = (supply + b[0]*(demand-theta*lag))/model["det"]
    q = demand + theta*(price-lag)
    if constrain and q > 0:
        price, q = supply, 0.
    state = np.array([price, rate, q])
    if not np.isfinite(state).all():
        raise ValueError("Nonfinite simulated state")
    return state


def root(model):
    def advance(v):
        h = v.reshape(3, 3)
        new = step(model, h, np.zeros(2), np.zeros(3))
        return np.vstack((h[1:], new)).ravel()
    intercept = advance(np.zeros(9))
    matrix = np.column_stack([advance(v)-intercept for v in np.eye(9)])
    return float(max(abs(np.linalg.eigvals(matrix))))


def suspension(model, y, z, episode, available, gdp):
    history = y[:60].copy()
    difference = 0.
    feasible = True
    for t, row in enumerate(episode, 60):
        innovations = shocks(model, y, z, t)
        baseline = step(model, y[:t], z[t], innovations)
        if np.max(np.abs(baseline - y[t])) > 1e-7:
            raise ValueError("Unable to reconstruct the observed path")
        state = step(model, history, z[t], innovations, constrain=True)
        difference *= 1 + row["sofr"]/1200
        difference += (state[2] - y[t,2])*gdp/100
        feasible &= bool(available[t-60] + difference >= 0)
        history = np.vstack((history, state))
    return math.exp(state[0]/100), feasible


def refit(data, log_quotes, flows, episode, opening, gdp, sales, vix):
    macro = read(data/"global.csv")
    if [r["month"] for r in macro] != [f"{2020+i//12}-{1+i%12:02d}" for i in range(81)]:
        raise ValueError("Incomplete model panel")
    y = []
    for t, m in enumerate(macro):
        scale = gdp[min(m["month"][:4], "2024")]
        if t < 60:
            policy = float(m["policy_pct"] if t < 59 else opening["policy_pct"])
            y.append([log_quotes[t-60], policy, 100*flows[t-60]/scale])
        else:
            r = episode[t-60]
            y.append([100*math.log(r["observed"]), r["policy"], 100*(r["purchases"]-sales[t-60])/scale])
    y = np.array(y)
    z = np.array([[float(r["dollar_log_pct"] or 0), vix[r["month"]]] for r in macro])
    available = [float(m["ex_gold_sdr_usdm"]) for m in macro[60:]]
    model = fit(y, z, list(range(3, 60)), CALIBRATION)
    endpoint, _ = suspension(model, y, z, episode, available, gdp["2024"])
    rng = np.random.default_rng(20261116)
    flags = ""
    for _ in range(199):
        indices = []
        for start in rng.integers(3, 55, size=10):
            indices.extend(range(start, start+6))
        model = fit(y, z, indices[:57], CALIBRATION)
        _, feasible = suspension(model, y, z, episode, available, gdp["2024"])
        flags += "U" if root(model) >= 1 else "A" if feasible else "R"
    if flags.count("A")/len(flags) >= .90:
        raise ValueError("Recheck rejection under the prespecified 90 percent rule")
    return dict(endpoint=endpoint, accepted=flags.count("A"), unstable=flags.count("U"),
                reserve_failures=flags.count("R"), classifications=flags)
