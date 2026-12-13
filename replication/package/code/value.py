"""Table 3 and supporting calculations. Monetary values are in millions unless noted."""
import math

from scipy.optimize import brentq


def valuation(rows, share, gdp):
    """Separate the nominal NBG account from discounted national opportunity costs."""
    lot = principal = income = paid = displaced = exposure = 0.
    discount = .03
    for t, r in enumerate(rows, 1):
        income += lot*r["sofr"]/1200*r["observed"]
        paid += principal*r["policy"]/1200
        displaced += principal*r["policy_alt"]/1200
        principal += r["purchases"]*r["observed"]
        conversion = r["central"] / r["alternative_cpi"] / (1+discount)**(t/12)
        exposure += lot*conversion/12
        lot = r["lot"]
    panel_a = [(v, income, v-income) for v in (0., paid/2, paid, displaced/2)]
    repricing = lot*rows[-1]["observed"] - principal - income

    # Keep the closing difference fixed for five years. One loss at the first
    # crisis only, conditional on surviving earlier years without a crisis.
    years = range(1, 6)
    after = conversion * lot * sum((1+discount)**(-j) for j in years)
    cost = .01 * (exposure + after)

    def first_loss(hazard):
        return .1*gdp*conversion*sum(hazard*(1-hazard)**(j-1)/(1+discount)**j for j in years)

    baseline = first_loss(.10)

    def benefit(reduction_pp):
        return baseline - first_loss((10-reduction_pp)/100)

    def hurdle(amount):
        return brentq(lambda x: benefit(x)-amount, 0., 10., xtol=1e-13)

    breakeven = hurdle(cost)
    panel_b = []
    for cut in (1., breakeven, 3.):
        saved = benefit(cut)
        panel_b.append((cut, 10-cut, saved, saved-cost))
    panel_c = []
    for spread in (.5, 1., 2.):
        extra = spread * (1-share)*cost
        cut = hurdle(extra)
        panel_c.append((spread, extra, cut, 10-cut))
    return dict(A=panel_a, B=panel_b, C=panel_c), dict(
        remuneration_pct=100*income/paid, revaluation_gelm=repricing,
        marked_cost_gelm=paid/2-income-repricing, window_gelm=.01*exposure,
        continuation_gelm=.01*after, first_loss_pv_gelm=baseline,
        marginal_lot_usdm=lot*(1-share), marginal_cost_pct=100*panel_c[1][1]/cost,
        marginal_loss_pv_gelm=first_loss(panel_c[1][3]/100),
        half_loss_hurdle_pp=hurdle(2*cost))


def other_results(data, rows, observed, accounts):
    """Valuation residual, conditional household examples and sovereign repricing."""
    gold = observed["audited_gold"]
    start, end = gold["2024"], gold["2025"]
    if start["quantity"] != end["quantity"]:
        raise ValueError("Gold quantity changed")
    effect = float(end["quantity"])*(float(end["price"])-float(start["price"]))/1e6
    gold_stock = observed["gold_usdm"]
    gap = float(accounts["all_nontransaction_residual"])-(float(gold_stock["2025"])-float(gold_stock["2024"]))

    # Survey currency of receipt is unknown. Dollar denomination is a scenario.
    groups = observed["category_spending_gel"]
    if len(groups["all"]) != 9 or groups["all"].keys() != groups["recipient"].keys():
        raise ValueError("Incomplete household categories")
    matched = {k:sum(map(float,v.values())) for k,v in groups.items()}
    unmatched = 100*(1-matched["all"]/float(observed["national_consumption_gel"]))
    last = rows[-1]
    saving = matched["recipient"]*(1-last["relative_cpi"])
    loss = float(observed["recipient_transfers_gel"])*(1-last["central"]/last["observed"])

    # January trades cannot be dated relative to pricing. Use the December gap.
    stock = next(float(r["value_usdm"]) for r in data if r["period"] == "2025-12-31")
    total = observed["gdp_2025_usdm"] + stock
    slope = 575 * math.log(total/(total-rows[11]["lot"]))
    bond = observed["bond"]
    freq = bond["payments_per_year"]
    n = freq*bond["years"]

    def proceeds(sensitivity):
        disc = 1+(bond["yield_pct"]/100+sensitivity*slope/10000)/freq
        coupons = sum(disc**-j for j in range(1,n+1))*bond["coupon_pct"]/100/freq
        return bond["face_usdm"]*(coupons+disc**-n)

    return dict(gold_price_effect_usdm=effect, residual_after_gold_usdm=gap,
                opening_gold_difference_usdm=float(gold_stock["2024"])-float(start["value"]),
                closing_gold_difference_usdm=float(gold_stock["2025"])-float(end["value"]),
                invoice_saving_gel=100*(last["observed"]-last["central"]),
                unmatched_pct=unmatched, recipient_saving_gel=saving, transfer_loss_gel=loss,
                break_even_receipts_share=saving/loss, spread_bps=slope,
                proceeds_full_usdm=proceeds(0)-proceeds(1),
                proceeds_half_usdm=proceeds(0)-proceeds(.5), proceeds_zero_usdm=proceeds(0)-proceeds(0))
