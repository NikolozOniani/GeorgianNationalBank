"""Rebuild processed inputs and reference extracts, never the paper's underlying research."""
import argparse
from calendar import monthrange
from datetime import date, timedelta
from decimal import Decimal
import csv
import hashlib
import io
import json

from prepare_table1 import ROOT, DATA, PACKAGE, csv_bytes, extract

R2 = ROOT / "reports/r2_2026_11_11"
BUFFER = ROOT / "reports/buffer_validation"
REOPEN = ROOT / "reports/r3_reopen_2026_11_16"
HIST = ROOT / "reports/r3_fx_response"
R7 = ROOT / "reports/r7_synthesis"
FRONT = ROOT / "reports/r7_frontier"
FX = ROOT / "reports/r3_policy_feedback"
AUDIT = ROOT / "reports/study_audit_2026_11_25/checks.json"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def one(rows, **keys):
    hit, = [row for row in rows if all(row[k] == v for k, v in keys.items())]
    return hit


def sources(original):
    register = list(csv.reader(io.StringIO(original.decode())))
    catalog = {}
    for name in ("source_manifest", "r2_source_manifest", "r3_reopen_source_manifest", "r6_source_manifest"):
        catalog.update({r["id"]: r for r in load(ROOT / f"data/{name}.json")})
    catalog.update({r["id"]:r for r in load(BUFFER / "source_locks.json")})
    old = ROOT / "archive/legacy/reports"
    for study, key in (("reserve_foundations","imf2026"), ("paper","CA2026")):
        catalog[key] = one(load(old / study / "sources.json"), id=key)
    for key, r in load(old / "nbg_source_manifest.json").items():
        if key in ("policy_rate.xlsx", "group_cpi.xlsx"):
            catalog[key] = dict(url=r["source_url"], sha256=r["sha256"])
    survey = one(load(old / "release_assets.json")["assets"], name="2024.zip")
    # The provider copy cited in the manuscript has the same SHA-256 as the locked archive.
    catalog["hies2024"] = dict(url="https://www.geostat.ge/media/71164/2024.zip",
                               sha256=survey["digest"].split(":")[1])
    nbg = "National Bank of Georgia"
    mof = "Ministry of Finance of Georgia"
    extra = []
    for r in read(BUFFER / "origins.csv"):
        origin = r["origin"]
        yr = int(origin[:4]) + int(origin[5:7] == "12")
        for code, label in ((origin+"_exp", "Expected repayments"), ("tx"+str(yr), "Transactions")):
            extra.append(("payments.csv", code, "IMF", "3 months after "+origin, label+", principal"))
    for file, key, provider, period, locator in [
        *extra,
        ("observations.json", "imf2026", "IMF", "2025", "Article IV, table 1, rounded nominal GDP"),
        ("../code/evidence.py", "CA2026", "Cangul and Abel", "2026", "Annex I, equations and bond spread slope"),
        ("certificates.csv", "cd_auctions", nbg, "2025-01 to 2026-09", "CDA, contracts outstanding during episode"),
        ("auctions.csv", "fx_auctions", nbg, "2009 to 2024", "Auction dates and direction"),
        ("quotes.csv", "fx_daily_history", nbg, "2008-12 to 2024-11", "Valid dates for matches and monthly history"),
        ("global.csv", "policy_rate.xlsx", nbg, "2020-01 to 2024-11", "Month-end policy rate"),
        ("../local-inputs/monthly.json", "vix", "Cboe", "2020-01 to 2026-09", "Monthly mean close"),
        ("global.csv", "broad_dollar", "Federal Reserve Board", "2020-01 to 2026-09", "Log change in monthly mean"),
        ("global.csv", "reserve_assets", nbg, "2025-01 to 2026-09", "OIR, gross reserves and gold"),
        ("global.csv", "reserve_liquidity", nbg, "2025-01 to 2026-09", "SDR holdings"),
        ("observations.json", "bop_bpm6", nbg, "2025", "Row 8, exports of goods and services"),
        ("observations.json", "money_aggregates", nbg, "2025-12", "Row 366, M2 and M3, converted at end-year quote"),
        ("observations.json", "iip", nbg, "2025Q4", "Rows 211 and 254, portfolio and other liabilities"),
        ("observations.json", "qeds_principal_total", "World Bank", "2025Q4", "Principal due within one year"),
        ("observations.json", "qeds_principal_di", "World Bank", "2025Q4", "Subtract direct investment principal"),
        ("market.csv", "fx_daily_history", nbg, "2024-12 to 2025-12", "ExRD, valid month-end USD quote"),
        ("market.csv", "fx_daily_current", nbg, "2026-01 to 2026-09", "ExRD, valid month-end USD quote"),
        ("market.csv", "policy_rate.xlsx", nbg, "2024-12 to 2026-09", "MPC decisions, effective rates"),
        ("../local-inputs/monthly.json", "sofr", "Federal Reserve Bank of New York", "2025-01 to 2026-09", "Mean of daily SOFR"),
        ("history.csv", "fx_market", nbg, "2015-11 to 2024-12", "FEX, signed net purchases"),
        ("gdp.csv", "gdp_wb", "World Bank", "2020 to 2024", "NY.GDP.MKTP.CD, current USD"),
        ("../code/policy.py", "adler2015_alternate", "Adler, Lisack and Mano", "2015", "Table A11, column 4"),
        ("cpi.csv", "group_cpi.xlsx", "Geostat", "2024-02 to 2026-09", "Georgia, Total, previous month = 100"),
        ("liquidity.csv", "reserve_liquidity", nbg, "2025-01 to 2026-09", "Sections I.A and II.1, cumulative drains"),
        ("imports.csv", "trade_country", nbg, "2020-01 to 2020-02 and 2024-11 to 2026-08", "FTC, total merchandise imports"),
        ("observations.json", "reserve_assets", nbg, "2024-12, 2025-12 and 2026-09", "OIR, gold and closing reserves"),
        ("observations.json", "annual2025", nbg, "2024 and 2025", "Financial statements, note 8"),
        ("observations.json", "hies2024", "Geostat", "2024", "HIES, corrected weighted aggregates only"),
        ("observations.json", "mof_feb2026", mof, "2026-01", "February bulletin p. 4, issue terms"),
        ("observations.json", "mof_2026_offering", mof, "2026-01", "Offering circular cover, coupon frequency"),
    ]:
        r = catalog[key]
        register.append((file, key, provider, r["url"], period,
                         r.get("retrieved_utc", r.get("retrieved_date_utc", "")), r["sha256"], locator))
    # Hash date/value pairs independently of the reader's raw-file parser.
    # Monthly checks come from the frozen model panel, with no data in the ZIP.
    panel = read(REOPEN / "model_panel.csv")
    entries = []
    for r in register[1:]:
        key, period = r[1], r[4]
        if key in ("vix", "sofr"):
            first, last = period.split(" to ")
            field = "close" if key == "vix" else "rate_pct"
            mean = "vix_mean" if key == "vix" else "sofr_mean_pct"
            daily = [(d["date"], f"{Decimal(d[field]):.2f}") for d in read(DATA / (key+"_daily.csv"))
                     if first <= d["date"][:7] <= last]
            monthly = [(m["month"], f"{Decimal(m[mean]):.9f}") for m in panel if first <= m["month"] <= last]
            hashes = [hashlib.sha256("".join(f"{d},{x}\n" for d,x in sorted(items)).encode()).hexdigest()
                      for items in (daily, monthly)]
            entries.append((*r, "local", *hashes))
        else:
            parameter = r[0].startswith("../code/") or key in {"mof_feb2026", "mof_2026_offering", "imf2026"}
            entries.append((*r, "parameter" if parameter else "extract", "", ""))
    return csv_bytes((*register[0], "access", "daily_sha256", "monthly_sha256"), entries)


def additional_inputs(panel, values):
    # Keep all auction dates for exclusion. Retain only valid dates used by
    # candidate matches, their windows and the monthly regressions.
    market = ROOT / "data/derived/r3_fx_response"
    events = read(market / "auctions.csv")
    auctions = [(date.fromisoformat(r["date"]), int(float(r["purchases_usd"]) > 0)) for r in events]
    blocked = {d for d, _ in auctions}
    needed = set()
    for d, buy in auctions:
        if not buy:
            continue
        for gap in (0, *range(14, 92, 7)):
            c = d - timedelta(days=gap)
            if gap and (c.year != d.year or c in blocked):
                continue
            needed.update(c + timedelta(days=k) for k in (-28, -7, 0, 7))
    history = [(r["month"], r["net_usdm"]) for r in read(market / "monthly.csv")]
    for month, _ in history[:-1]:
        y, m = map(int, month.split("-"))
        needed.add(date(y, m, monthrange(y, m)[1]))
    quotes = {date.fromisoformat(r["date"]): r["gel_usd"] for r in read(market / "daily.csv")}
    for r, (month, net) in zip(panel[:60], history[-60:], strict=True):
        if r["month"] != month or abs(float(net) - float(r["net_purchases_usdm"])) > 1e-7:
            raise ValueError(f"Historical flow disagreement in {month}")
    global_data = []
    for r in panel:
        m = r["month"]
        residual = ""
        if m >= "2025":
            residual = float(r["reserves_usdm"]) - float(r["gold_usdm"]) - float(r["sdr_usdm"])
        global_data.append((m, r["policy_rate_pct"] if m < "2024-12" else "",
                            r["dollar_change_log_pct"], residual))

    payments = []
    events = read(BUFFER / "imf_events.csv")
    for origin in read(BUFFER / "origins.csv"):
        start = origin["origin"]
        if float(origin["forecast_credit_sdr"]):
            raise ValueError("Review dated IMF receipts")
        y, m = map(int, start[:7].split("-"))
        end = f"{y + (m+2)//12}-{(m+2)%12+1:02d}"
        for kind, key in (("scheduled", start + "_exp"), ("paid", "tx" + end[:4])):
            selected = [(start, kind, r["day"], r["pay_sdr"]) for r in events
                        if r["source"] == key and start < r["day"] and r["day"][:7] <= end
                        and float(r["pay_sdr"]) > 0]
            payments.extend(selected or [(start, kind, "", 0)])
    terms = [(r["date"], r["maturity_date"], r["nominal_allocated_gel"], r["settlement_gel"])
             for r in read(DATA / "cd_auctions_events.csv") if float(r["nominal_allocated_gel"]) > 0
             and r["date"] <= "2026-09-30" and r["maturity_date"] > "2025-01-01"]
    ara = read(R2 / "ara_components.csv")
    components = ("exports_usdm", "portfolio_liabilities_usdm", "other_investment_liabilities_usdm",
                  "one_year_non_di_principal_usdm")
    values["ara"] = {k: float(one(ara, quarter="2025Q4", money_series="M2")[k]) for k in components}
    for money in ("M2", "M3"):
        values["ara"][money] = float(one(ara, quarter="2025Q4", money_series=money)["broad_money_usdm"])
    return {
        "data/history.csv": csv_bytes(("month","net_usdm"), history),
        "data/auctions.csv": csv_bytes(("date","purchase"), auctions),
        "data/quotes.csv": csv_bytes(("date","gel_per_usd"), [(d, quotes[d]) for d in sorted(needed)]),
        "data/global.csv": csv_bytes(("month","policy_pct","dollar_log_pct","ex_gold_sdr_usdm"), global_data),
        "data/payments.csv": csv_bytes(("origin","kind","day","principal_sdr"), payments),
        "data/certificates.csv": csv_bytes(("issue","maturity","face_gel","cash_gel"), terms),
    }


def additional_checks(funding, central):
    matches = read(HIST / "auction_comparison.csv")
    projections = read(HIST / "monthly_projections.csv")
    checks = {}
    for kind in ("all_pairs", "no_other_auction"):
        r = one(matches, h_days="7", era="all", sample=kind)
        checks[kind] = [float(r[k]) for k in ("used","avg_pre7","avg_control_pre7","avg_difference")]
    for spec, h in (("full","0"), ("full","12"), ("2020_onward","12")):
        r = one(projections, spec=spec, h_months=h)
        checks[spec+"_"+h] = [float(r[k]) for k in ("n", "buy_logpct_per_100m", "buy_hac_se",
                                                    "sale_logpct_per_100m", "sale_hac_se")]
    limit = max(float(r["net_usdm"]) for r in read(ROOT / "data/derived/r3_fx_response/monthly.csv")[2:])
    checks["support"] = [limit, sum(float(r["min_purchases_removed_usdm"]) > limit for r in central)]
    draws = read(REOPEN / "bootstrap.csv")
    flags = "".join("U" if float(r["max_root"]) >= 1 else "A" if r["admissible"] == "True" else "R"
                    for r in draws)
    checks["rejected"] = dict(endpoint=float(one(read(REOPEN / "model_comparison.csv"), spec="A11_col4")
                                                 ["endpoint_candidate_gel_per_usd"]),
                              accepted=flags.count("A"), unstable=flags.count("U"),
                              reserve_failures=flags.count("R"), classifications=flags)
    checks["principal_sdrm"] = {r["origin"]: [float(r[k]) for k in ("predicted_sdrm","actual_gross_no_receipts_sdrm")]
        for r in read(BUFFER / "imf_scores.csv") if r["months"] == "3" and r["rule"] == "cash path"}
    bond = one(read(BUFFER / "bond_scores.csv"), origin="2021-03-31", months="1")
    checks["coupon_usdm"] = float(bond["model_usdm"]) - float(bond["actual_low"])
    checks["certificates_gelm"] = float(funding["all_listed_cd_interest_gelm"])
    checks["ara"] = {r["money_series"]: [float(r["ara_usdm"]), float(r["reserves_to_ara_pct"])]
                     for r in read(R2 / "ara_components.csv") if r["quarter"] == "2025Q4"}
    equations = read(R2 / "model_equation_checks.csv")
    checks["annex"] = [float(one(equations, quantity=k)["value"]) for k in (
        "spread_decrease_from_10_to_20_pct_gdp", "implied_private_dollarization", "implied_crisis_loss")]
    return checks


def inputs():
    result = extract()
    result["data/sources.csv"] = sources(result["data/sources.csv"])
    panel = read(ROOT / "reports/r3_reopen_2026_11_16/model_panel.csv")
    episode = panel[60:]
    decisions = read(ROOT / "archive/legacy/reports/nbg_policy_decisions_2008_onward.csv")
    meetings = {r["decision_date"][:7]: r for r in decisions if "2024-12" <= r["decision_date"][:7] <= "2026-09"}
    market = []
    for r in panel[59:]:
        m = r["month"]
        if m in meetings:
            current = meetings[m]
            if current["effective_date"][:7] != m:
                raise ValueError(f"Review decision timing at {m}")
        if float(current["policy_rate_pct"]) != float(r["policy_rate_pct"]):
            raise ValueError(f"Unmatched decision at {m}")
        market.append((m, r["gel_per_usd"], r["policy_rate_pct"], int(m in meetings)))
    result["data/market.csv"] = csv_bytes(("month", "gel_per_usd", "policy_pct", "meeting"), market)
    result["data/gdp.csv"] = csv_bytes(("year", "gdp_usd"), [(r["year"], r["gdp_current_usd"])
        for r in read(ROOT / "data/derived/r3_reopen_2026_11_16/gdp_observations.csv")])
    result["data/cpi.csv"] = csv_bytes(("month", "previous_month_100"), [(r["month"], r["previous_month_100"])
        for r in read(ROOT / "data/derived/r3_policy_feedback/episode_headline_relatives.csv") if r["month"] >= "2024-02"])
    result["data/imports.csv"] = csv_bytes(("month", "imports_usdm"), [(r["date"][:7],r["value_usdm"])
        for r in read(DATA / "trade_monthly.csv") if r["direction"].strip() == "Import" and
        (r["date"][:7] in ("2020-01","2020-02") or "2024-11" <= r["date"][:7] <= "2026-08")])
    assets = read(ROOT / "reports/reserve_buffer_policy/opening_assets.csv")
    calls = read(ROOT / "reports/reserve_buffer_policy/scheduled_calls.csv")
    calendar = []
    for m in episode:
        row, = [r for r in assets if r["date"][:7] == m["month"]]
        due = [-float(one(calls, date=row["date"], months=h)["II1_signed"]) for h in ("1","3","12")]
        calendar.append((m["month"], row["deposits"], row["securities"], row["other"], *due))
    result["data/liquidity.csv"] = csv_bytes(("month","deposits","securities","other","due1","due3","due12"), calendar)
    stocks = read(DATA / "reserve_stocks_monthly.csv")
    gold = read(ROOT / "reports/r1_2026_11_10/annual_report_observations.csv")
    groups = read(ROOT / "reports/r5_2026_11_13/groups.csv")
    cats = read(ROOT / "reports/r5_2026_11_13/category_exposures.csv")
    bond = load(ROOT / "research/r6_bond_terms.json")
    values = {
        "end_gross_usdm": one(stocks,date="2026-09-30")["reserves_usdm"],
        "gold_usdm": {y: one(stocks,date=y+"-12-31")["gold_usdm"] for y in ("2024","2025")},
        "end_gold_usdm": one(stocks,date="2026-09-30")["gold_usdm"],
        "audited_gold": {y: {k:one(gold,year=y,series="gold_"+k)["value"] for k in ("price","quantity","value")}
                         for y in ("2024","2025")},
        "national_consumption_gel": one(groups,year="2024",group="all",level="all")["consumption_gel"],
        "recipient_transfers_gel": one(groups,year="2024",group="recipient",level="positive")["remittances_gel"],
        "category_spending_gel": {g: {r["cpi"]: r["survey_gel"] for r in cats if r["year"]=="2024"
                                     and r["group"]==g and r["level"]==level} for g, level in (("all","all"), ("recipient","positive"))},
        "bond": {k:bond[k] for k in ("face_usdm","yield_pct","coupon_pct","payments_per_year","years")},
        "gdp_2025_usdm": load(ROOT / "research/r6_assumptions.json")["gdp_usdm"],
    }
    result.update(additional_inputs(panel, values))
    result["data/observations.json"] = (json.dumps(values, indent=2)+"\n").encode()
    return result


def references():
    """Select comparison values from prior research, without importing any package routine."""
    audit = load(AUDIT)
    accounts = read(R7 / "monthly_accounts.csv")
    central = [r for r in accounts if r["fx_case"] == "central"]
    end = central[-1]
    top = end["actual_gross_usdm"]
    stress = [r for r in read(R7 / "reserve_stresses.csv") if r["months"] == "12"]
    rolling = [r for r in read(FRONT / "rolling_protection.csv") if r["months"] == "12"
               and r["stress"] == "scaled_sales" and r["from_september_gross_usdm"] == "5000"
               and r["to_september_gross_usdm"] == top]
    series = []
    for r in central:
        m = r["month"]
        rates = [one(accounts,month=m,fx_case=k)["without_purchases_quote"]
                 for k in ("conservative","central","aggressive")]
        target = one(rolling,origin=m)
        scaled = one(stress,origin=m,stress="scaled_sales")
        public = one(stress,origin=m,stress="public_float")
        series.append((m,r["observed_quote"],r["min_purchases_removed_usdm"],*rates,r["alternative_policy_pct"],
                       r["cpi_level_ratio_without_to_observed"],r["closing_lot_usdm"],scaled["with_purchases_usdm"],
                       scaled["required_usable_usdm"],target["low_policy_shortfall_usdm"],
                       target["high_policy_shortfall_usdm"],scaled["shortfall_without_usdm"],public["required_usable_usdm"]))
    headers = ("month","observed","purchases","conservative","central","aggressive","policy_alt","relative_cpi",
               "lot","usable","need","gap_target","gap_full","gap_none","public")

    endpoints = read(FX / "endpoints.csv")
    checks = {}
    reversals = {r["case"]:r for r in read(R7 / "fx_reversals.csv")}
    # Compute the historical exposure limit directly as a weighted sum at each closing date.
    panel = read(ROOT / "reports/r3_reopen_2026_11_16/model_panel.csv")[:60]
    limit = max(abs(sum(float(panel[j]["q_pct_gdp"])*2**((j-i)/10) for j in range(i+1))) for i in range(60))
    march = one(read(FX / "monthly.csv"), month="2025-03", case="central", policy="fixed")
    impact = -float(march["direct_fx_gap_log_points"])
    checks["fx"] = dict(
        march_purchase_pct=impact/.9565, march_impact_log_points=impact, ten_month_effect=impact/2,
        may_august_2026_usdm=sum(float(r["min_purchases_removed_usdm"]) for r in central[16:20]),
        september_gain_pct=float(end["usd_gain_per_lari_pct"]),
        fixed_policy=float(one(endpoints,case="central",policy="fixed")["no_purchases_gel_per_usd"]),
        mean_gain_pct=float(one(endpoints,case="central",policy="endogenous")["mean_monthly_higher_usd_per_lari_pct"]),
        december_gain_pct=float(central[11]["usd_gain_per_lari_pct"]),
        premium_log_points=float(reversals["central_impact_times_1_other_parameters_fixed"]["offsetting_premium_log_points"]),
        historical_limit_pct=limit, observed_gain_pct=audit["observed_usd_gain_per_gel_pct"],
        **{key:float(reversals[key]["conditional_quote"]) for key in
           ("zero_purchase_impact","reversed_direct_fx_sign","three_month_fx_half_life","diminishing_direct_impact")})

    q = {r["stress"]:r for r in stress if r["origin"]=="2026-09"}
    limits = {r["stress"]:float(r["september_min_gross_in_policy_family_usdm"])
              for r in read(FRONT / "coverage_thresholds.csv")
              if r["months"]=="12" and r["september_min_gross_in_policy_family_usdm"]}
    policies = [r for r in read(FRONT / "policies.csv") if r["fx_case"]=="central"]
    joint = audit["joint_september_sales_haircut_bank_call"]
    public = read(R7 / "reserve_stresses.csv")
    best = max(rolling, key=lambda r:float(r["additional_shortfall_covered_usdm"]))
    checks["coverage"] = dict(
        public_peaks=[float(one(public,origin="2026-09",months=h,stress="public_float")["required_usable_usdm"])
                      for h in ("1","3")],
        scaled_fraction=float(one(policies,september_gross_usdm=str(limits["scaled_sales"]))["retained_share"]),
        scaled_sales=float(q["scaled_sales"]["market_sales_budget_usdm"]),
        gap_at_4000=float(one(policies,september_gross_usdm="4000")["scaled_sales_gap_usdm"]),
        illiquid=float(top)-float(end["actual_fx_at_par_usdm"]),
        joint_first_breach=12,  # Section 4.3, calendar month of the joint shortfall
        discounted_target=joint["available_at_5000_gross_after_haircut_usdm"],
        financing_relief=limits["scaled_sales"]-limits["half_public_paid_outside"],
        first_gap=min(r["origin"] for r in rolling if float(r["high_policy_shortfall_usdm"]) > 0),
        largest_improvement=best["origin"], improvement_usdm=float(best["additional_shortfall_covered_usdm"]),
        closed=sum(float(r["additional_shortfall_covered_usdm"]) > 0 and
                   float(r["high_policy_shortfall_usdm"]) == 0 for r in rolling),
        narrowed=sum(float(r["additional_shortfall_covered_usdm"]) > 0 and
                     float(r["high_policy_shortfall_usdm"]) > 0 for r in rolling),
        stock_low=float(end["alternative_gross_usdm"]), stock_full=float(top),
        target_share=float(one(policies,september_gross_usdm="5000")["retained_share"]),
        public_threshold=limits["public_float"], scaled_threshold=limits["scaled_sales"],
        joint_threshold=joint["gross_needed_with_haircut_and_bank_call_usdm"],
        public_gap=float(q["public_float"]["shortfall_without_usdm"]),
        scaled_gap=float(q["scaled_sales"]["shortfall_without_usdm"]),
        joint_gap=float(q["sales_bank100"]["required_usable_usdm"])-float(q["five_pct_security_haircut"]["without_purchases_usdm"]),
        target_joint_gap=joint["extra_uncovered_with_100_disjoint_call_usdm"],
        haircut_headroom=joint["remaining_disjoint_call_capacity_after_haircut_at_5000_usdm"],
        nominal_threshold=limits["unscaled_sales"], gold_threshold=limits["gold_deliverable"],
        outside_threshold=limits["half_public_paid_outside"], deposits_only_gap=float(q["deposits_only"]["shortfall_with_usdm"]),
        scale=float(q["scaled_sales"]["prior_two_months_import_scale"]),
        sales=float(q["unscaled_sales"]["market_sales_budget_usdm"]),
        scaled_purchases=float(one(policies,september_gross_usdm=str(limits["scaled_sales"]))["cumulative_gross_buys_usdm"]))
    schedules = audit["same_terminal_gross_different_timing"]
    checks["timing"] = {name:[schedules[source][k] for k in ("retained_purchase_principal_usdm",
                         "end_gel_per_usd","episode_net_interest_cost_half_paid_gelm",
                         "episode_origins_with_uncovered_scaled_sales_of_21")]
                        for name, source in (("Earliest","earliest_available_buys"),("Proportional","published_proportional"),
                                             ("Latest","latest_available_buys"))}

    funding = [r for r in read(R7 / "funding_accounts.csv") if r["fx_case"]=="central" and r["discount_pct"]=="0.0"]
    panel_a = []
    for share, basis in (("0.0","paid"),("0.5","paid"),("1.0","paid"),("0.5","displaced")):
        a = one(funding,remunerated_or_displaced_share=share,rate_basis=basis)
        panel_a.append([float(a[k]) for k in ("funding_gelm","income_gelm","interest_only_cost_gelm")])
    resources = [r for r in read(R7 / "resource_frontier.csv") if r["fx_case"]=="central"
                 and r["real_discount_pct"]=="3.0" and r["years_after_sep2026"]=="5"]
    ref = {float(r["assumed_annual_hazard_reduction_pp"]):r for r in resources if r["loss_gdp_share"]=="0.1"}
    cut = float(ref[0]["required_hazard_reduction_at_100bps_pp"])
    cost = -float(ref[0]["net_value_at_100bps_pv_dec24_gelm"])
    panel_b = [[d,10-d,float(ref[d]["insurance_pv_dec24_gelm"]),float(ref[d]["net_value_at_100bps_pv_dec24_gelm"])]
               for d in (1,3)]
    panel_b.insert(1,[cut,10-cut,cost,0])
    panel_c = [[float(r[k]) for k in ("alternative_net_spread_pct","resource_cost_pv_dec2024_gelm",
                "break_even_hazard_reduction_pp","upper_policy_break_even_annual_hazard_pct")]
               for r in read(FRONT/"insurance_hurdles.csv") if r["interval"]=="comparison" and r["from_gross_usdm"]=="5000"
               and r["to_gross_usdm"]==top and r["lower_policy_assumed_annual_hazard_pct"]=="10.0"]
    checks["financing"] = dict(A=panel_a,B=panel_b,C=panel_c)
    a = one(funding,remunerated_or_displaced_share="0.5",rate_basis="paid")
    checks["evidence"] = additional_checks(a, central)
    during = float(ref[0]["window_exposure_pv_dec24_gelm_years"])/100
    # Recover the baseline loss from the stored one-point insurance benefit.
    def weight(p):
        return sum(p*(1-p)**t/1.03**(t+1) for t in range(5))
    checks["valuation"] = dict(remuneration_pct=100*float(a["break_even_funding_share_carry"]),
        revaluation_gelm=float(a["principal_fx_and_reinvested_income_revaluation_gelm"]),
        marked_cost_gelm=float(a["marked_episode_cost_gelm"]),window_gelm=during,continuation_gelm=cost-during,
        first_loss_pv_gelm=panel_b[0][2]*weight(.1)/(weight(.1)-weight(.09)),
        marginal_lot_usdm=float(top)-5000, marginal_cost_pct=100*panel_c[1][1]/cost,
        marginal_loss_pv_gelm=panel_b[0][2]*weight(.1)/(weight(.1)-weight(.09))-panel_c[1][1],
        half_loss_hurdle_pp=float(one(resources,loss_gdp_share="0.05",assumed_annual_hazard_reduction_pp="0.0")
                                  ["required_hazard_reduction_at_100bps_pp"]))
    bridge = {r["component"]:float(r["value_usdm"]) for r in read(ROOT/"reports/r1_2026_11_10/annual_2025_refined_bridge.csv")}
    gold = read(ROOT/"reports/r1_2026_11_10/gold_source_concordance.csv")
    households = [r for r in read(R7/"household_incidence.csv") if r["month"]=="2026-09" and r["fx_case"]=="central"]
    recipient = one(households,group="recipient",level="positive")
    bonds = {r["slope_transfer"]:r for r in read(R7/"bond_channel.csv")}
    checks["other"] = dict(gold_price_effect_usdm=bridge["gold_constant_quantity_price_component"],
        residual_after_gold_usdm=bridge["nontransaction_residual_less_statistical_gold_change"],
        opening_gold_difference_usdm=float(one(gold,year="2024")["difference_usdm"]),
        closing_gold_difference_usdm=float(one(gold,year="2025")["difference_usdm"]),
        invoice_saving_gel=100*(float(end["observed_quote"])-float(end["without_purchases_quote"])),
        unmatched_pct=float(one(households,group="all")["unmatched_consumption_pct"]),
        recipient_saving_gel=float(recipient["matched_saving_survey_gel"]),
        transfer_loss_gel=float(recipient["all_usd_receipts_loss_survey_gel"]),
        break_even_receipts_share=float(recipient["receipt_usd_fraction_at_break_even"]),
        spread_bps=float(bonds["1.0"]["conditional_extra_yield_without_bps"]),
        **{"proceeds_"+name+"_usdm":float(bonds[factor]["proceeds_benefit_usdm"])
           for name,factor in (("full","1.0"),("half","0.5"),("zero","0.0"))})
    return {"output/paths.csv":csv_bytes(headers,series),
            "output/checks.json":(json.dumps(checks,indent=2)+"\n").encode()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true",help="regenerate package extracts from checked inputs")
    args = parser.parse_args()
    for name, expected in load(R7 / "input_hashes.json").items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Research input changed: {name}")
    for filename, payload in (inputs() | references()).items():
        target = PACKAGE / filename
        if args.write:
            target.write_bytes(payload)
        elif target.read_bytes() != payload:
            raise SystemExit(f"Package differs from research file: {filename}")
    print("Wrote package extracts." if args.write else "Package matches research extracts and benchmarks.")


if __name__ == "__main__":
    main()
