"""Table 1. All amounts are decimal USD millions, with purchases positive."""
import csv
from decimal import Decimal


WINDOWS = (
    ("2025", "January–December 2025"),
    ("2026_Jan_Sep", "January–September 2026"),
    ("registered_episode", "Full episode"),
)
FLOW_KEYS = ("purchases_lower_bound_usdm", "sales_lower_bound_usdm", "net_purchases_usdm")


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def amount(row, field):
    value = Decimal(row[field])
    if not value.is_finite():
        raise ValueError(f"Invalid value in {field}")
    return value


def monthly_bounds(rows):
    """Bound the unobserved gross legs before summing over months."""
    months = [f"{2025 + i // 12}-{i % 12 + 1:02d}" for i in range(21)]
    if [r["month"] for r in rows] != months:
        raise ValueError("Expected January 2025 through September 2026, once each in order")
    flows = []
    for row in rows:
        if any(amount(row, field) for field in ("auction_purchases_usdm", "auction_sales_usdm",
                                                "options_exercised_usdm", "nbg_swap_usdm")):
            raise ValueError(f"Unexpected auction, option or swap in {row['month']}")
        net = amount(row, "nonauction_net_purchases_usdm")
        flows.append((max(net, 0), max(-net, 0), net))
    if [m for m, (_, _, net) in zip(months, flows) if net < 0] != ["2026-03"]:
        raise ValueError("The sole net-sale month differs from Section 2.1")
    return flows


def calculate(data):
    flows = monthly_bounds(read(data / "intervention.csv"))
    values = {}
    for (key, _), window in zip(WINDOWS, (flows[:12], flows[12:], flows), strict=True):
        totals = [sum(column, Decimal(0)) for column in zip(*window)]
        if totals[0] - totals[1] != totals[2]:
            raise ValueError(f"Inconsistent bounds for {key}")
        for name, total in zip(FLOW_KEYS, totals, strict=True):
            values[f"{key}.{name}"] = total

    rows = read(data / "reserve_accounts.csv")
    balances = {(r["period"], r["series"]): amount(r, "value_usdm") for r in rows}
    if len(balances) != 5 or len(rows) != 5:
        raise ValueError("Expected two reserve stocks and three distinct 2025 flows")
    change = balances["2025-12-31", "gross_reserves"] - balances["2024-12-31", "gross_reserves"]
    transactions = balances["2025", "reserve_transactions"]
    inflow = balances["2025", "government_fx_loans_grants"]
    outflow = -balances["2025", "government_fx_expenditure"]
    market = values["2025.net_purchases_usdm"]
    values.update(
        government_inflows_approx=inflow,
        government_outflows_approx=outflow,
        remaining_transaction_residual_approx=transactions - market - inflow - outflow,
        bop_transactions=transactions,
        all_nontransaction_residual=change - transactions,
        reserve_change=change,
    )
    return values


def verify(values, reference):
    rows = read(reference)
    expected = {r["calculation"]: amount(r, "value_usdm") for r in rows}
    if len(rows) != len(expected) or expected.keys() != values.keys():
        raise ValueError("Missing, duplicate or unexpected Table 1 benchmarks")
    for key, value in values.items():
        if value != expected[key]:
            raise ValueError(f"Table 1 mismatch for {key}: {value} versus {expected[key]}")


def render(values):
    def fmt(key, places=2):
        return f"{values[key]:,.{places}f}".replace("-", "−")

    lines = [
        "**Table 1. Market purchases and the reserve accounts**", "",
        "*Panel A. NBG transactions in the domestic dollar market*", "",
        "| Period | Minimum purchases (USD million) | Minimum sales (USD million) | Net purchases (USD million) |",
        "|---|---:|---:|---:|",
    ]
    for window, label in WINDOWS:
        cells = [label] + [fmt(f"{window}.{key}") for key in FLOW_KEYS]
        if window == "registered_episode":
            cells = [f"**{c}**" for c in cells]
        lines.append("| " + " | ".join(cells) + " |")
    lines.extend([
        "", "*Panel B. Reconciliation of the change in gross reserves during 2025*", "",
        "| Component | USD million | Basis |", "|---|---:|---|",
        f"| Net purchases in the domestic market | {fmt('2025.net_purchases_usdm')} | Monthly disclosures |",
        f"| Government external loans and grants deposited at the NBG | ≈{fmt('government_inflows_approx', 1)} | Annual report |",
        f"| Government debt service and other foreign-currency spending | ≈{fmt('government_outflows_approx', 0)} | Annual report |",
        f"| Remaining reserve transactions | ≈{fmt('remaining_transaction_residual_approx', 0)} | Difference using the approximate government flows |",
        f"| **Total reserve-asset transactions** | **{fmt('bop_transactions')}** | Balance of payments |",
        f"| Stock change less reserve-asset transactions | {fmt('all_nontransaction_residual')} | Valuation, other volume changes, and revisions combined |",
        f"| **Change in gross reserves** | **{fmt('reserve_change')}** | December 2025 stock less December 2024 stock |",
        "", "*Notes.* Panel A sums monthly lower bounds and reports sales as positive amounts. "
        "In panel B, positive entries add to reserves. Differences use unrounded data.", "",
        "*Source.* National Bank of Georgia. See the entries for intervention.csv and reserve_accounts.csv in data/sources.csv.", "",
    ])
    return "\n".join(lines)
