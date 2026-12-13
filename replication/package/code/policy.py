"""Figure 1. Monthly policy feedback and changes in expected FX paths.

Adapted from r3_fixed_rate and r3_policy_feedback. A quote is GEL per USD.
Only minimum purchases are removed. Sales are common to both policies.
"""
from dataclasses import dataclass, replace
from functools import lru_cache
import math

import numpy as np
from scipy.linalg import toeplitz
from scipy.optimize import brentq
from scipy.sparse import csc_matrix
from scipy.sparse.linalg import spsolve

N = 180  # months of expectations following each release of purchase news
FX_UNIT = -100 * math.log1p(.10)


@dataclass(frozen=True)
class Setting:
    name: str
    impact: float
    half_life: int
    phi: float
    target: float
    window: int = 21
    parity: int = 12
    smoothing: float = .75


# External response from Adler, Lisack and Mano (2015), Table A11 column 4.
# The attenuation, policy slopes and disinflation targets are assumptions.
CASES = (
    Setting("conservative", 1.913 / 4, 3, 1.1, 0.),
    Setting("central", 1.913 / 2, 10, 1.5, .25),
    Setting("aggressive", 1.913, 20, 2., .50),
)


def meeting_intervals(market, length):
    """Elapsed whole months per meeting. Beyond September repeat an eight-meeting schedule."""
    intervals = []
    last = -1  # December 2024 meeting
    for t in range(length):
        event = bool(int(market[t]["meeting"])) if t < len(market) else t % 12 + 1 in (2, 3, 5, 6, 7, 9, 10, 12)
        intervals.append(t - last if event else 0)
        if event:
            last = t
    return np.array(intervals)


def lag_weights(window):
    # One stage delays 1..W months and the other 0..W-1, all equally weighted.
    stage = np.full(window, 1 / window)
    return np.r_[0., np.convolve(stage, stage)]


@lru_cache(maxsize=24)
def operators(n, window, parity):
    price = lag_weights(window)
    # Change over twelve months of the filtered FX level, with zero pre-news history.
    annual_fx = np.r_[price, np.zeros(12)] - np.r_[np.zeros(12), price]
    domestic = lag_weights(18)
    zero_leads = np.zeros(n)
    F, V = [toeplitz(np.pad(kernel, (0, n - len(kernel))), zero_leads)
            for kernel in (annual_fx, domestic)]
    # F times the forward rate-sum operator. Each annual pp-month contributes 1/12.
    FU = np.zeros_like(F)
    for lead in range(parity):
        FU[:, lead:] += F[:, :n-lead] / 12
    return F, FU, V


@dataclass
class Projection:
    quote: np.ndarray  # alternative minus observed, 100 log GEL/USD
    inflation: np.ndarray  # annual headline inflation differential, pp
    rate: np.ndarray  # annual policy rate differential, pp
    domestic: np.ndarray  # part of the inflation differential from the domestic rate channel


def project(direct, intervals, s, k, b, rate_shock=0., fixed=False):
    """Conditional response to one new information vintage, with no subsequent shocks."""
    n = len(direct)
    F, FU, V = operators(n, s.window, s.parity)
    imported_direct = k * np.einsum("ij,j->i", F, direct)
    rate = np.zeros(n)
    if not fixed:
        retain = s.smoothing ** (intervals / 3)
        # Month-end news cannot change a decision earlier that month; its effect on
        # expected future rates is already priced at this month-end.
        loading = s.phi * (1 - retain)
        loading[0] = 0
        matrix = np.eye(n) - np.diag(retain[1:], -1)
        matrix[:-12] += loading[:-12, None] * (k * FU[12:] + b * V[12:])
        rhs = np.zeros(n)
        rhs[:-12] = loading[:-12] * imported_direct[12:]
        rhs[0] += rate_shock
        rate = spsolve(csc_matrix(matrix), rhs)
    elif rate_shock:
        raise ValueError("A policy innovation needs a variable rate")
    # Finite-horizon closure sets subsequent gap forecasts to zero.
    total = np.r_[0., np.cumsum(np.r_[rate, np.zeros(s.parity)])]
    parity_gap = (total[s.parity:s.parity+n] - total[:n]) / 12
    quote = direct - parity_gap
    domestic = -b * np.einsum("ij,j->i", V, rate)
    inflation = k * np.einsum("ij,j->i", F, quote) + domestic
    return Projection(quote, inflation, rate, domestic)


def demand_coefficient(intervals):
    # Direct non-FX price effect of the normalized 100 bp tightening, before the
    # policy rule responds again to inflation (controlled rate-path calibration).
    unit = np.cumprod(.75 ** (intervals / 3))
    unit /= unit[0]
    return .4 / np.convolve(lag_weights(18), unit)[24]


def unit_fx(intervals, s, k, b):
    direct = -(2. ** (-np.arange(len(intervals)) / s.half_life))
    solution = project(direct, intervals, s, k, b)
    scale = FX_UNIT / solution.quote[0]
    return Projection(solution.quote * scale, solution.inflation * scale,
                      solution.rate * scale, solution.domestic * scale)


def calibrate(intervals, s, b):
    if not s.target:
        return 0.
    def error(k):
        return unit_fx(intervals, s, k, b).inflation[24] + s.target
    k = brentq(error, 0., 1., xtol=1e-13)
    if abs(error(k)) > 1e-9:
        raise ValueError("Eight-quarter joint-system calibration failed")
    return k


def historical_exposure(flows_pct_gdp, decay):
    """Closing signed exposure and largest absolute exposure from a common zero start."""
    state = limit = 0.0
    for flow in flows_pct_gdp:
        state = decay * state + flow
        limit = max(limit, abs(state))
    return state, max(1.0, limit)


def diminishing(state, limit):
    """Unit slope through the historical scale, then marginal slope limit / abs(state)."""
    size = abs(state)
    if size <= limit:
        return state
    return math.copysign(limit * (1 + math.log(size / limit)), state)


def revisions(setting, history, gdp, purchases, sales, nonlinear):
    """One forecast revision per month. The historical level cancels in linear cases."""
    decay = 2 ** (-1 / setting.half_life)
    horizon = decay ** np.arange(N)
    actual, limit = historical_exposure(history, decay)
    alternative = actual

    def gap(a, z):
        if not nonlinear:
            return setting.impact * (z - a) * horizon
        return setting.impact * np.array([diminishing(z*h, limit) - diminishing(a*h, limit)
                                          for h in horizon])

    for buy, sale in zip(purchases, sales, strict=True):
        actual *= decay
        alternative *= decay
        prior = gap(actual, alternative)
        actual += 100 * (buy - sale) / gdp
        alternative -= 100 * sale / gdp
        yield gap(actual, alternative) - prior


class Model:
    def __init__(self, market, gdp, history, purchases, sales):
        self.market = market
        self.purchases, self.sales = purchases, sales
        self.history, self.gdp = history, gdp
        self.intervals = meeting_intervals(market, N + len(market))
        reference = self.intervals[:N]
        self.domestic = demand_coefficient(reference)
        self.loadings = {s.name: calibrate(reference, s, self.domestic) for s in CASES}

    def solve(self, setting, omitted=None, fixed=False, nonlinear=False):
        """Return unrounded quotes, annual rates and inflation differences in pp."""
        omitted = self.purchases if omitted is None else omitted
        count = len(self.market)
        quote, rate, inflation = np.zeros((3, count))
        news = revisions(setting, self.history, self.gdp, omitted, self.sales, nonlinear)
        for start, direct in enumerate(news):
            path = project(direct, self.intervals[start:start+N], setting,
                           self.loadings[setting.name], self.domestic, fixed=fixed)
            for target, values in ((quote, path.quote), (rate, path.rate), (inflation, path.inflation)):
                target[start:] += values[:count-start]
        levels = [float(r["gel_per_usd"]) * math.exp(q/100) for r, q in zip(self.market, quote)]
        annual = [float(r["policy_pct"])+i for r, i in zip(self.market, rate)]
        if not np.isfinite([levels, annual, inflation]).all() or min(levels) <= 0 or min(annual) < 0:
            raise ValueError("Invalid simulated price or policy rate")
        return levels, annual, inflation


def simulate(model):
    scenarios = {s.name:model.solve(s) for s in CASES}
    central = CASES[1]
    actual = [float(r["gel_per_usd"]) for r in model.market]
    gains = [100*(a / q - 1) for a, q in zip(actual, scenarios["central"][0])]
    decay = 2 ** (-1 / central.half_life)
    _, limit = historical_exposure(model.history, decay)
    march_pct = 100 * model.purchases[2] / model.gdp
    changes = {
        "march_purchase_pct": march_pct,
        "march_impact_log_points": march_pct * central.impact,
        "ten_month_effect": march_pct * central.impact * decay**10,
        "may_august_2026_usdm": sum(model.purchases[16:20]),
        "september_gain_pct": gains[-1],
        "fixed_policy": model.solve(central, fixed=True)[0][-1],
        "mean_gain_pct": sum(gains) / len(gains),
        "december_gain_pct": gains[11],
        "premium_log_points": 100 * math.log(actual[-1] / scenarios["central"][0][-1]),
        "historical_limit_pct": limit,
        "zero_purchase_impact": model.solve(replace(central, impact=0.))[0][-1],
        "reversed_direct_fx_sign": model.solve(replace(central, impact=-central.impact))[0][-1],
        "three_month_fx_half_life": model.solve(replace(central, half_life=3))[0][-1],
        "diminishing_direct_impact": model.solve(central, nonlinear=True)[0][-1],
    }
    return scenarios, changes
