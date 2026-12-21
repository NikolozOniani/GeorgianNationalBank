# Calculations in the working paper

[Manuscript revision 8050e98](https://github.com/NikolozOniani/GeorgianNationalBank/blob/8050e98692cc615292c9120b056d9c662badd1cc/manuscript/PAPER.md) · [Package coverage](package/output/exhibits.csv) · [Work plan](PACKAGE_PLAN.md)

All 23 calculation groups below run in release candidate 1.0.0-rc.2 after [local preparation of VIX and SOFR](package/README.md#setup-and-run). The tables identify the underlying research routines, relative to `src/` unless specified. The [package notes](package/code/README.md) map them to the standalone modules and inputs. Repeated results count once. Direct source quotations are outside the calculation count.

The [extractor](prepare_package.py) prepares comparison values from existing research records. The [runner](package/replicate.py) checks [Table 1](package/output/table1.csv), [monthly series](package/output/paths.csv) and [text and table calculations](package/output/checks.json). The [archive tests](../tests/test_paper_package.py) compare all displayed table entries and both SVGs with the manuscript.

## Transactions and the exchange rate

| Location | Inputs and routine | Output and check |
|---|---|---|
| 1.1, 6.1 | Official valid-date GEL per USD at December 2024 and September 2026, `replication/audit_study_2026_11_25.py` | Divide the opening quote by the closing quote. Check the 7.74% observed gain in dollars per lari. |
| 1.1, 2.1–2.3, Table 1A | [Monthly disclosures](package/data/intervention.csv), [accounting code](package/code/table1.py) | Monthly lower bounds and net flows. Check zero auctions, options and swaps, the sole net sale in March 2026 and the three period totals. |
| 2.2–2.3, Table 1B | Panel A, [stocks and transactions](package/data/reserve_accounts.csv), same code | Check the 2025 reserve change, balance-of-payments flows and both residuals against [R1](../reports/r1_2026_11_10/annual_2025_refined_bridge.csv). The government flows are approximate. |
| 2.2 | Annual report note 8, gold quantity and prices, two OIR gold stocks, `r1_accounts.py annual` | Check constant-quantity valuation, audited versus statistical levels and the residual after statistical gold. |
| 3.1 | [Historical auctions and quotes](../data/derived/r3_fx_response/), `r3_fx_response.py events` | Compare seven-day pretrends and subsequent returns for 155 pairs and the 26 without further auctions. |
| 3.1 | Historical intervention and quotes with lags, `r3_fx_response.py projections` | Refit separate buy and sell slopes for both samples. Check coefficients, serial-correlation robust errors, sample counts and eight months above the historical maximum. |
| 3.1 | Monthly policy, reserve, exchange-rate, GDP and global series, [original design](R3_REOPEN.md), `r3_reopen.py main_outputs` | With seed 20261116 check 149 admissible, 42 unstable and eight reserve failures in 199 draws. Retain the rejection and exclude its path from Figure 1. |
| 1.2, 3.2–3.3, 6.1, Figure 1 | Panel A, 2024 GDP, observed quotes, CPI, policy decisions and calibrated responses, `r3_policy_feedback.py`, `r7_synthesis.py accounts`, [plot](plot_lari_paths.py) | Check March impact and decay, fixed versus responsive rates, 21 observed and simulated quotes, December gain, May–August purchases, three endpoints and mean of monthly gains. |
| 3.4, 6.1 | Same paths plus historical net flows and GDP, `r3_fixed_rate.py historical_exposure`, `r3_policy_feedback.py`, `r7_synthesis.py` | Check zero and reversed signs, premium needed to erase the gain, shorter persistence and diminishing response at the historical threshold. |
| 3.5 | September quotes and price ratio, [corrected 2024 group and category aggregates](../reports/r5_2026_11_13/README.md), `r7_synthesis.py household` | Check the USD 100 example, national unmatched share, recipients’ basket gain, transfer loss and offsetting dollar share. Survey estimation is separate from the simulation. |

## Reserve protection

| Location | Inputs and routine | Output and check |
|---|---|---|
| 2.3, 4.2, 4.5, 5.4 | Monthly bounds, yields and gross stocks, `r7_synthesis.py accounts`, `r7_frontier.py path` | Roll forward purchased dollars with next-month interest. Check suspension, full holdings and 46.84% retention for USD 5 billion. |
| 4.1 | 2011 bond conditions 4–5 and [historical IMF schedules](../reports/buffer_validation/README.md), `validate_historical_buffer.py imf_scores` | Check final semiannual coupon as principal × annual rate / 2. Match seven three-month schedules to subsequent repayments without assuming a settlement account. |
| 4.1–4.2, Figure 2A | Opening assets, scheduled calls, April 2020–March 2021 sales and lagged imports, `r7_liquidity.py run`, `r7_frontier.py build` | Check 1-, 3- and 12-month peak drains, import scaling, gross thresholds, purchase fractions and uncovered balances under public, unscaled and scaled sales cases. |
| 4.3, 6.2, Figure 2A | Same schedules, portfolio composition and conditional claims, `r7_liquidity.py`, [joint calculation](audit_study_2026_11_25.py) | Check gold access, deposits alone, half financing, securities haircut, bank claim and combined month-12 shortfall. |
| 1.2, 4.4, 6.2, Figure 2B | Monthly policy balances and 21 rolling schedules, `r7_frontier.py build`, [plot](plot_september_coverage.py) | Check February onset, June maximum difference, eight gaps closed and three narrowed. Never sum overlapping windows. |
| 1.3, 4.5, 6.2, Table 2 | Monthly limits, dollar yields, policy feedback and payment tests, [timing calculations](audit_study_2026_11_25.py) | Hold September stock fixed. Compare purchase dates, principal, quotes, interest and uncovered months for early, proportional and late schedules. |
| 4.6 | Exports, M2/M3, debt, other liabilities and date-matched assets, `r2_reserves.py adequacy`, `r7_synthesis.py` | Check both 2025 denominators and coverage ratios alongside the December cash test. Preserve the missing September denominator. |
| 4.6 | Cangul and Abel (2026), Annex I, `r2_model.py`, `r2_reserves.py model_audit` | Check published spread, dollarization and crisis-loss equations. The combined optimum cannot be reconstructed. |

## Financing and value

| Location | Inputs and routine | Output and check |
|---|---|---|
| 5.1, Table 3A | Purchases, observed quotes, monthly SOFR and observed or simulated policy rates, `r7_synthesis.py accounts, financial` | Check four interest accounts, break-even remuneration share, closing revaluation and marked loss. |
| 5.1 | Certificate auction terms, `r4_carry.py contracts, monthly` | Recompute effective interest over the episode. Keep portfolio-wide and marginal costs separate. |
| 5.2–5.3, 6.2, Table 3B | Opening lots, simulated quotes and CPI, assumed spread, discount, GDP loss and hazard, `r7_synthesis.py resource_frontier, first_loss_pv, required_reduction` | Check acquisition and continuation costs, first-loss present values, full and half loss thresholds and one- and three-point scenarios. |
| 1.2, 5.4, 6.2, Table 3C | Proportional balances and same valuation inputs, `r7_frontier.py build` | Check incremental holdings, cost shares and three break-even hazards above USD 5 billion. Achieved risk reductions remain unknown. |
| 5.5 | December stock gap, GDP, [issue terms](../research/r6_bond_terms.json), `r7_synthesis.py bond_test`, `r6_benefits.py bond_price` | Reprice fixed cash flows at full, half and zero assumed spread sensitivity. Keep issue proceeds separate from insurance. |

## Planned appendix coverage

The [outline](../manuscript/STRUCTURE.md) assigns the following material to Appendices A–D. The pinned paper contains no appendix exhibits. These rows identify reusable calculations and remaining checks. They add nothing to the count of 23. Add inputs only for results that enter the manuscript.

| Appendix | Reuse from Sections 1–6 | Check when written |
|---|---|---|
| A. Measurement and IMF comparison | Table 1 bridge, gold reconciliation, M2 and M3 denominators and the three published-equation checks | If reporting [debt components or vintage comparisons](../reports/r2_2026_11_11/README.md), reconcile the source dates, GDP and exchange-rate units. The joint IMF optimum remains unidentified. |
| B. Exchange-rate and monetary transmission | Auction pairs, projections, 199 refits of the rejected specification, calibrated paths and sensitivities | The [56-meeting predictive test](../reports/r3_rate_rule/README.md) is separate from the rejected exchange-rate model. Its meeting-level forecasts and 16 holdout errors are outside this candidate. If reported, reproduce them separately from the calibrated policy response. |
| C. Reserve liquidity and financing | Seven three-month IMF principal comparisons, coupon, liquidity thresholds, timing, funding, first-loss discounting and bond pricing | Check any additional [payment horizons or receipt timing](../reports/buffer_validation/README.md) against their own information sets. A principal match leaves the settlement account unknown. |
| D. Household exposure | Corrected 2024 national and transfer-recipient aggregates, basket saving, conversion loss and offsetting currency share | Trace the [corrected category mapping](../reports/r5_2026_11_13/AUDIT.md) and [survey weights](../reports/r5_2026_11_13/README.md#reproduction). The package starts with weighted means. Any new subgroup estimates or sampling errors need separate checks. |

### Appendix A.2 additions after 1.0.0-rc.2

Reconstruct Table A1 from [monthly net purchases](package/data/intervention.csv), [quarter-end stocks](../data/derived/episode_2026_11_09/reserve_stocks_monthly.csv) and [reserve transactions](../data/derived/episode_2026_11_09/bop_bpm6.csv) in row 39. Check the [six complete quarters](../reports/r1_2026_11_10/reserve_flow_bridge.csv) before rounding. Leave transactions and both residuals missing in 2026Q3. The spending amount that closes Table 1 equals net purchases plus government inflows less reserve transactions.

The [November 9, 2026 source manifest](../data/source_manifest.json) identifies the full `bop_bpm6` workbook. The following cells on `BOP–BPM6` are reported observations in USD million, outside the candidate’s short-form extract.

| Series | Period | Cells | Reported value |
|---|---|---|---:|
| Interest on reserve assets | 2025 | EA379 | 153.30183848 |
| Net monetary gold transactions | 2025Q1–Q4 | DW838:DZ838 | 0 in each quarter |
| Net monetary gold transactions | 2026Q2 | EC838 | 100.00002818 |

Subtract net monetary gold transactions from the change in the OIR gold stock to obtain gold’s contribution to the stock–flow residual. Keep the [audited and statistical gold values](../reports/r1_2026_11_10/gold_source_concordance.csv) separate.

### Appendix A.3 additions after 1.0.0-rc.2

For Table A2, use the [Section 4.6 inputs](package/data/observations.json) and check the [weighted components](../reports/r2_2026_11_11/ara_components.csv) before rounding. Divide the December 2025 GEL balances by 2.6951 GEL per USD. The [QEDS series](../data/derived/r2_2026_11_11/qeds.csv) are in dollars. Sum the 2025Q4 sector principal payments, verify the total and exclude intercompany lending. Preserve the conflicting zero in the supplementary position series.

For the [published comparisons](../reports/r2_2026_11_11/ara_vintage_concordance.csv), use the [April 2026 DataMapper observation](../data/derived/episode_2026_11_09/imf_ara_published.csv) as a ratio. Divide the December reserve stock by each published coverage fraction to obtain the implied denominators. For [bank liquidity](../reports/r2_2026_11_11/bank_buffer_sensitivity.csv), subtract 30% of the accessible amount from the M3 denominator. Use 0%, 50% and 100% of [short-term external assets](../data/derived/r2_2026_11_11/bank_exposures.csv) in IIP cells DB48 and DB80, capped by DB261 and eligible principal. Keep the 15% component and gross reserves fixed.

### Appendix A.4 additions after 1.0.0-rc.2

The candidate checks the spread change, dollarization share and crisis loss. Compare [all seven calculations](../reports/r2_2026_11_11/model_equation_checks.csv) with [the model functions](../src/r2_model.py) and [their tests](../tests/test_r2.py). The [source register](../archive/legacy/reports/paper/sources.json) identifies Cangul and Abel (2026) as `CA2026`. Printed pages 10–12 correspond to PDF pages 13–15.

- For (A4), verify that a zero term premium gives private debt plus the crisis loss as a share of GDP. For (A5), check the expected utility derivative with positive consumption in both states. For (A6), set the probability and illustrative loss share to 0.10 and the spread slope to 0.0575. Solve for the minimum of the required intercept and verify the number of positive roots on each side.
- For (A7), divide the unrounded December 2025 reserve stock by USD 38,100 million. Negate the loss derivative and multiply by the crisis odds and 10,000 for the carrying-rate equivalent in basis points. Keep the sign in the printed cost equation separate from the benefit calculation. Leave the [unreproduced targets](../reports/r2_2026_11_11/model_target_status.csv) unset.

### Appendix B.1 additions after 1.0.0-rc.2

The candidate checks the seven-day means in Section 3.1. For Table B1, select matches separately at 1, 7, 28, and 84 calendar days using the existing [auction dates](package/data/auctions.csv) and [quotes](package/data/quotes.csv). Select dates before reading subsequent returns. The union of the matched pairs’ endpoints requires 207 additional dates from the [daily series](../data/derived/r3_fx_response/daily.csv). Verify the [pairs](../reports/r3_fx_response/auction_pairs.csv), including unmatched purchases, and the [summary statistics](../reports/r3_fx_response/auction_comparison.csv).

For the [additional seven-day checks](../reports/r3_fx_response/audit_diagnostics.json), first keep the original matches and count later auctions only on days 1–6. Separately require the comparison return to end at least 28 days before the purchase and rematch without excluding later auctions. Neither check needs additional quotes.

### Appendix B.2 additions after 1.0.0-rc.2

The candidate fits three of the 21 regressions in Table B2. Reuse [net flows](package/data/history.csv), [month-end quotes](package/data/quotes.csv) through November 2024, the [December close](package/data/market.csv), [dollar changes](package/data/global.csv), and the [locally prepared VIX means](package/code/local_series.py). Build lags before selecting starting dates. Apply the [monthly design](../research/R3_FX_RESPONSE_DESIGN.md) and compare both slopes, Bartlett standard errors, month counts, and equal partial R² values with the [estimates](../reports/r3_fx_response/monthly_projections.csv). For the four year deletions at horizon 18, drop regression rows by year of month $t$ after forming outcomes. Check the [refits](../reports/r3_fx_response/audit_diagnostics.json).

For the timing check, move the USD 10 million purchase, USD 60 million sale, and USD 32.305 million sale from October 2018, October 2021, and September 2022 to the preceding months, respectively. Use only these [three auction amounts](../data/derived/r3_fx_response/auctions.csv) and their [monthly offsets](../reports/r3_fx_response/auction_reconciliation.csv). Rebuild signed lags and both flow magnitudes. Check the purchase-month estimate against `full_dated_sensitivity` at horizon zero.

### Appendix B.3 additions after 1.0.0-rc.2

The [candidate](package/code/rejected.py) checks the primary endpoint and the 199 refits. For Table B3, reuse its monthly inputs, the [alternative GDP scale](package/data/observations.json), and the nominal coefficients in [Table A11, columns 1, 4, 7, and 10](../research/r3_reopen_calibration.json). For zero and reversed effects, change only the four intervention coefficients before refitting. Compare 24 [one-month predictions](../reports/r3_reopen_2026_11_16/hindcasts.csv) per specification with the lagged log rate. The two GDP scales share predictions. Check the [seven endpoints](../reports/r3_reopen_2026_11_16/model_comparison.csv), the primary intervention slope, March 2026 sale, largest root modulus, and minimum reserve balance. Verify all 199 [classifications](../reports/r3_reopen_2026_11_16/bootstrap.csv), including the 157 stable refits. Keep these paths out of Figure 1 and the welfare calculations.

Reproduce the [separate rate test](../src/r3_rate_rule.py) from the [dated rate decisions](../archive/legacy/reports/nbg_policy_decisions_2008_onward.csv) and the [28 quarterly reports’ extracted values](../data/derived/r3_rate_rule/vintages.csv). Retain decision dates and rates from January 2018 through December 2024, including the initial rate for the first lag. Use only the report month, actual and projected inflation, and forecast growth. Reconstruct the [56 meetings](../reports/r3_rate_rule/meetings.csv), [16 predictions](../reports/r3_rate_rule/predictions.csv), [pooled errors](../reports/r3_rate_rule/scores.csv), and [stability and sign checks](../reports/r3_rate_rule/coefficients.csv). The rule supplies no inputs to the calibrated policy response.

### Appendix B.4 additions after 1.0.0-rc.2

Rebuild Table B4 from the [monthly intervention legs](package/data/intervention.csv), [quotes](package/data/market.csv), [annual GDP](package/data/gdp.csv), and [alternative scale](package/data/observations.json). The candidate checks the central fixed-rate endpoint. For all six rows, keep sales and policy rates common and compare the 21 quotes with the [three principal paths](../reports/r3_fixed_rate/monthly.csv) and [sensitivity paths](../reports/r3_fixed_rate/sensitivities.csv). For the last row use only the [column 4 coefficients](package/code/rejected.py) to generate the [lag weights](../reports/r3_reopen_2026_11_16/external_kernels.csv). Check the third-month responses and the first lag below half the initial impact. Compute September gaps as 100 times the log of the ratio of the simulated quote to the observed quote. Check conversion gains against the [endpoint results](../reports/r3_fixed_rate/endpoints.csv).

For May–August 2026, divide minimum purchases by the episode total. For the contribution to the September gap, weight those same four purchases at lags 4 through 1 and divide by the full weighted sum, using the ten-month half-life. Compare [2020–24 net purchases](package/data/history.csv) scaled by each year’s GDP with episode flows scaled by 2024 GDP. Count exceedances before rounding. No new series are required.

### Appendix B.5 additions after 1.0.0-rc.2

Use the [policy model](package/code/policy.py) and the existing [price relatives](package/data/cpi.csv) to check Table B5. Compare the two inflation coefficients and the responses to separate January 2025 currency and rate shocks with the [calibration](../reports/r3_policy_feedback/calibration.csv) and [impulse responses](../reports/r3_policy_feedback/impulses.csv). Distinguish the prescribed rate path used to calibrate domestic demand from the one-time tightening followed by the meeting rule.

For each of the three calibrations, compare the [monthly results](../reports/r3_policy_feedback/monthly.csv) under fixed and responsive rates. Use purchases through August for the September 2026 forecast and through September for the month-end quote. Check the two inflation components, the contribution of expected rates and the [price-level ratio](../reports/r7_synthesis/monthly_accounts.csv) from the September 2025 and 2026 inflation rates. Repeat with a 300-month horizon. No new series are required.

### Appendix B.6 additions after 1.0.0-rc.2

Check Table B6 against the [central results](../reports/r3_policy_feedback/endpoints.csv) and all 14 [alternative specifications](../reports/r3_policy_feedback/sensitivities.csv). Use the [policy model](package/code/policy.py) to vary the parity horizon, price lag, domestic demand coefficient and policy response separately. For the 15-month lag, keep the original pass-through coefficient in one run and match the 24-month target again in the other. Average monthly conversion gains before rounding.

Start the weighted [net purchases](package/data/history.csv) at zero in December 2019, using each year’s [GDP](package/data/gdp.csv) through 2024. Check the signed historical extreme, first crossing under observed purchases and September marginal effect. For (B9) decay the two paths separately before applying the nonlinear function to each forecast. For (B8) compare the 0, −1, 0.5, 1 and 2 impact multiples with the [September results](../reports/r7_synthesis/fx_reversals.csv). Apply the extra depreciation only to the terminal quote and check that the break-even value restores the observed rate. No new series are required.

### Appendix C.1 additions after 1.0.0-rc.2

For Table C1, reverse the signs of the September 2026 [NBG template cells](../data/derived/episode_2026_11_09/reserve_liquidity_cells.csv) in columns E–G. Row 54 gives net payments by interval. Rows 55 and 56 give principal and interest. Check the three intervals against the first value and successive differences of the cumulative [liquidity inputs](package/data/liquidity.csv). The candidate omits the component split. Subtract cumulative payments from the [simulated opening balance](../reports/r7_synthesis/monthly_accounts.csv) before rounding.

For the timing comparison, keep the scaled sales sequence and opening assets fixed. In the [monthly cash calculation](package/code/reserves.py), allocate the three public amounts to months 1, 3 and 12, then to months 1, 2 and 4. Check the first uncovered month, the gap in that month and the peak twelve-month requirement against the September 2026 [stress results](../reports/r7_synthesis/reserve_stresses.csv) for `scaled_sales` and `early_public_dues`.

### Appendix C.2 additions after 1.0.0-rc.2

The [candidate inputs](package/data/payments.csv) cover three-month principal due and repaid. For Table C2, check [schedule coverage](../reports/buffer_validation/schedule_coverage.csv) at all seven openings and reconcile the [dated transactions](../reports/buffer_validation/imf_events.csv) with [annual totals](../reports/buffer_validation/transaction_coverage.csv). Use only [financing known at the opening](../reports/buffer_validation/origins.csv) when comparing the two rules. For the last column, group repayments less drawings by day, accumulate in date order and take the maximum including zero. Check the January and March 2010 dates, [all three horizons](../reports/buffer_validation/imf_scores.csv) and [single-quarter omissions](../reports/buffer_validation/leave_one_out.csv).

For the separate dollar comparison, add the final semiannual coupon to principal and compare with the 2021Q2 securities row in Ministry of Finance of Georgia (2021, table 6). Use the [quarterly rounding interval](../reports/buffer_validation/bond_outcomes.csv). Reproduce both comparisons with the [historical validation routine](../src/validate_historical_buffer.py).

### Appendix C.3 additions after 1.0.0-rc.2

For Table C3, use the September [asset components and cumulative payments](package/data/liquidity.csv), [gross reserves and gold](package/data/observations.json) and the scaled sales in C.1. In the [coverage calculation](package/code/reserves.py), keep the month-end payment schedule fixed. For external financing halve each positive public payment. Add any separate bank claim in month one. Take the maximum cumulative draw including zero.

Apply (C2) at USD 5 billion and at full purchases. Set the securities discount to one for the deposits-only case. Subtract the peak draw from usable assets at USD 5 billion and apply (C3) only if full purchases suffice. Check the [separate thresholds](../reports/r7_frontier/coverage_thresholds.csv) at twelve months and the [joint stress](../reports/study_audit_2026_11_25/checks.json). Reconcile the month-eleven balance with the last public payment and the final scaled sale. Divide the resulting shortfall by the usable share of an extra dollar before rounding.

### Appendix C.4 additions after 1.0.0-rc.2

For Table C4, use the [monthly purchase limits](package/data/intervention.csv) and the dollar yields prepared for Table 2. In the [timing calculation](package/code/reserves.py), record purchases, dollar interest and the closing dollar balance for each schedule. Check the terminal value against USD 5 billion less gross reserves under suspension. Multiply each closing balance by the remaining interest factor in (C4). Verify that the earliest and latest schedules attain the upper and lower bounds in (C5) at all 21 dates.

For each opening, subtract usable assets under suspension and the retained balance from the [twelve-month requirement](../reports/r7_synthesis/reserve_stresses.csv) for `scaled_sales`, flooring the result at zero. Report the maximum and its opening month by schedule. Compare the earliest schedule with full purchases date by date. Check the purchase totals, first and last purchase dates, and counts of positive shortfalls against the [Table 2 calculations](../reports/study_audit_2026_11_25/checks.json). For the September joint stress, use (C2) at both stocks with the 5 percent discount and compare each balance with the requirement including the separate bank claim.

### Appendix C.5 additions after 1.0.0-rc.2

For Table C5, use the [Table 3 calculation](package/code/value.py) with the [month-end quotes and rates](package/data/market.csv), minimum [purchases](package/data/intervention.csv) and monthly dollar yields. For displaced lending, retain the rate path from each of the three [policy simulations](package/code/policy.py). Apply each rate to opening lari principal. Divide accrual-date reserve income by full financing expense for the break-even share. Set the share to one-half for the remaining columns.

Check (C8) both by summing monthly changes in the quote times opening dollars and by subtracting principal and income from closing asset value. Compare costs and break-even quotes with the [funding accounts](../reports/r7_synthesis/funding_accounts.csv) before rounding. For the certificate check, restrict the [effective interest calculation](package/code/evidence.py) to 2025, including issues already outstanding. Check the [interest and closing balance reconciliation](../reports/r4_2026_11_12/cd_reconciliation.csv) against notes 23 and 27 of the NBG’s 2025 financial statements.

### Appendix C.6 additions after 1.0.0-rc.2

For Table C6, compound the [monthly CPI relatives](package/data/cpi.csv) and apply each [simulated inflation gap](package/code/policy.py) to the observed twelve-month rate. In (C9), use the price level under suspension twelve months earlier, retaining observed history through December 2024. For each calibration, value the [opening dollar balances](../reports/r7_synthesis/monthly_accounts.csv) at that month’s simulated quote and price level. Discount monthly returns from each month-end and subsequent annual returns from each September anniversary back to December 2024.

Compare (C10) with the [exposure calculations](../reports/r7_synthesis/resource_frontier.csv). Multiply the acquisition and total exposure columns by 0.01 and subtract the first from the second to recover the continuation cost. Reconcile the central row with the [Table 3 calculation](package/code/value.py) and the proportional increment with [policy costs](../reports/r7_frontier/insurance_hurdles.csv). For the earliest and latest comparisons, subtract the dollar balances under each [Table 2 schedule](package/code/reserves.py) from full holdings month by month. Keep the central suspension prices fixed. The continuation costs must agree.

### Appendix C.7 additions after 1.0.0-rc.2

Cross the three [annual risks and loss shares](../research/r6_assumptions.json) for each comparison in Table C7. Multiply the loss share by the [2025 GDP benchmark](package/data/observations.json) in USD millions. Use the unrounded September conversion in (C9) and the corresponding costs in (C10). Solve (C12) on the interval from zero to the starting risk using the [first-loss calculation](package/code/value.py) with the loss and starting risk varied by cell. Report the difference in annual probabilities in percentage points. If cost exceeds the starting expected loss, no reduction suffices.

Check the overlapping cases against the [full purchase results](../reports/r7_synthesis/resource_frontier.csv) and [increments above USD 5 billion](../reports/r7_frontier/insurance_hurdles.csv). Compute five-year probabilities from the unrounded annual roots. For the minimum starting risk under suspension, set the ending risk to zero and solve for the starting risk. To vary the exchange-rate calibration, recompute both the conversion factor and the opportunity cost under each path from C.6.

### Appendix C.8 additions after 1.0.0-rc.2

Use the December 2025 balance from (C6) and subtract it from observed gross reserves to obtain the suspension stock. The candidate’s [valuation code](package/code/value.py) reports the full yield increase in basis points and the three proceeds gains. For Table C8, apply (C13) and (C14) to the [issue terms](../research/r6_bond_terms.json) at zero, half and full sensitivity. Divide proceeds by face value and multiply by 100 to check the quoted price. Compute gains before rounding. Compare the two original issues using the [yield and spread changes](../reports/r6_2026_11_15/issuance_comparison.csv).

For (C15), take the two annual rates from the [rolling GEL CD row at an unchanged exchange rate](../reports/r4_2026_11_12/conditional_carry.csv) and convert percentages to decimals. Discount each year’s net interest over two semiannual periods per year. Solve for the funding share in each row, then evaluate the left side at a share of 0.5 and subtract the full-slope gain. Compare the results with [bond_test](../src/r7_synthesis.py) and its [output](../reports/r7_synthesis/bond_channel.csv). The output records settlement as the issue date. Use the pricing date for the reserve cutoff.

### Appendix D.1 additions after 1.0.0-rc.2

The candidate starts with weighted means. For the [2024 survey estimates](../reports/r5_2026_11_13/groups.csv), follow the [survey reconstruction and independent audit](../reports/r5_2026_11_13/README.md#reproduction). Join the schedule, family size, expenditure and income files by `UID` (household-quarter). Count distinct `DiaryID` values for households. Pool quarters using `Weights` in (D1). For quintiles, sort by `MTlianimoxmareba_EqAdScale` and then `UID`. Assign each observation by the midpoint of its cumulative weight interval. The [estimation code](../src/r5_exposure.py) sums weighted deviations within each household before computing the variance of the group mean.

Classify each record by whether `Ucxoetidan` is positive. Add the positive and zero groups’ distinct household counts and subtract the [overall count](../reports/r5_2026_11_13/survey_validation.csv) to recover the overlap. Divide the positive group’s weight sum by total weight and multiply this share by its mean receipts, retaining full precision. Check the resulting national mean and the consumption mean against the [published comparisons](../reports/r5_2026_11_13/geostat_checks.csv) and National Statistics Office of Georgia (2025c, tables 4.2 and 4.5). For the response rate, divide 13,105 completed interviews by 17,280 sampled interviews (2025b, sec. 13.2).

### Appendix D.2 additions after 1.0.0-rc.2

For Table D1, use the 2024 [category means](../reports/r5_2026_11_13/category_exposures.csv) and [group estimates](../reports/r5_2026_11_13/groups.csv). Match by year, group and level. Sum `survey_gel` over the nine categories to obtain the matched amount in (D2). Subtract it from `consumption_gel` and check that the residual equals `unmatched_mixed_gel` plus `misc_gel` plus `noncash_gel`. For the seven direct matches omit CPI divisions 4 and 5 from matched spending. Divide each residual by total consumption and multiply by 100. For the separate urban and rural cash coverage calculation, divide the nine-category sum by total consumption less noncash consumption. Round only after aggregation. The candidate contains the national and recipient category means. The other groups require the survey estimates above.

In the [survey reconstruction](../reports/r5_2026_11_13/README.md#reproduction), sum `Paid` by `UID` for five-digit diary codes beginning with 11, 12 and 21. Keep all household-quarters, including the 337 without purchase rows. Leave the single six-digit code unallocated. Use the [corrected matches](../reports/r5_2026_11_13/crosswalk.csv) by CPI level, code and label. Codes 11 and 12 identify food and nonalcoholic beverages at level 3, rows 8 and 9 on the Georgia sheet. The [independent audit](audit_r5.py) checks the category and group estimates. Recombine the three diary categories with the mixed residual to compare with National Statistics Office of Georgia (2025c, table 4.5).

### Appendix D.3 additions after 1.0.0-rc.2

Use the [monthly inflation paths](../reports/r3_policy_feedback/monthly.csv) with `policy=endogenous`. For (D3), divide one plus simulated twelve-month inflation by one plus observed inflation, both in decimals. Multiply by the price ratio twelve months earlier, starting from one through December 2024. Check all three paths against the [monthly accounts](../reports/r7_synthesis/monthly_accounts.csv). The candidate’s [CPI calculation](package/code/exhibits.py) uses [monthly price relatives](package/data/cpi.csv) and the central inflation gaps. September 2026 uses the September 2025 ratio.

Apply (D4) to the nine 2024 survey-price means in [observations.json](package/data/observations.json) for all households and positive transfer recipients. Use the unrounded ratio from (D3) and round only the final amounts. For the sensitivity, replace the price decline with $0.25(1-E_t^S/E_t)$ using the central and observed month-end rates in lari per dollar. Check the central saving against `matched_saving_survey_gel` in the [household results](../reports/r7_synthesis/household_incidence.csv). Recover the alternative saving by adding `all_usd_receipts_loss_survey_gel` to `r5_quarter_pass_net_survey_gel`. Keep the December-valued basket separate.

For the [category regressions](../reports/r5_2026_11_13/price_diagnostics.csv), use the [corrected survey and CPI reconstruction](../reports/r5_2026_11_13/README.md#reproduction) and [independent audit](audit_r5.py). Average the daily exchange rate and broad dollar index within each month before taking log changes. For each price series, regress monthly log price growth on the two signed exchange-rate changes and the broad dollar change at a single common lag, one lag of price growth and calendar-month indicators. The food series is level 3, code 11. The zero-, one- and three-month fits use 59, 58 and 56 observations.

### Appendix D.4 additions after 1.0.0-rc.2

For the September 2026 recipient example, use the [2024 mean receipts and category amounts](package/data/observations.json), the [central path](package/code/exhibits.py) and the [valuation calculation](package/code/value.py). Multiply USD 100 by $E_t/E_t^S$ for the sender adjustment. For (D5), multiply mean receipts by $1-E_t^S/E_t$ for the loss at full exposure. Subtract it from the unrounded matched saving in (D4). Divide the saving by the full loss for (D6) and multiply the resulting fraction by mean receipts for the break-even amount in lari. For the alternative price response, divide one quarter of matched spending at survey prices by mean receipts.

For other groups, take the 2024 `remittances_gel` field from the [group estimates](../reports/r5_2026_11_13/groups.csv). Hold the 2024 survey means fixed and vary the monthly price and exchange-rate ratios as in D.3. Check the losses, balances and shares against the [household results](../reports/r7_synthesis/household_incidence.csv) using the two annual inflation rates at their published precision in the [policy paths](../reports/r3_policy_feedback/monthly.csv). Leave the share undefined when the denominator vanishes. A zero saving with a positive loss gives a zero threshold. The `r5_quarter_pass_net_survey_gel` column assumes full dollar exposure.

### Appendix D.5 additions after 1.0.0-rc.2

For Table D2, apply (D2)–(D6) to the 2024 [category amounts](../reports/r5_2026_11_13/category_exposures.csv) and [group estimates](../reports/r5_2026_11_13/groups.csv), using the central September 2026 [price and exchange-rate paths](../reports/r7_synthesis/monthly_accounts.csv). Divide mean basket saving by mean total consumption within each group. The transfer loss assumes full exposure. For the break-even percentage, divide the saving by this loss and multiply by 100. Leave it undefined for zero receipts. For Table D3, use all three responsive policy paths and the two price assumptions in D.3. Evaluate (D5) at zero and full exposure for all households and for positive recipients separately. Use the annual rates in D.3 to preserve precision. Round only final entries.

Check each result against the [household calculations](../reports/r7_synthesis/household_incidence.csv). Reconstruct the national mean separately from each partition in Table D2 using the groups’ shares of total survey weight. For the contribution of each receipt group to the central alternative at full exposure, multiply its unrounded balance by its weight share. Use the positive and zero receipt groups only.

For the standard errors in Tables D2 and D3, multiply `loss_se` and `two_channel_se`, respectively, by the absolute proportional change in lari per dollar divided by 0.01. The latter statistic already combines the two components within households at survey prices. Compare with `receipt_loss_survey_cluster_se` and `r5_quarter_pass_net_cluster_se`. The [independent survey audit](audit_r5.py) reconstructs the underlying errors by household identifier. The December-valued basket error applies to a different price basis. These subgroup calculations and sampling errors use the research files beyond the release candidate.

## Direct source comparisons

Use the paper’s references for quoted facts. The October sale and March BMatch disclosure come from NBG (2024a, 2025a). The gold attribution and audited interest totals use NBG (2026a, p. 27, financial statements p. 6 and notes 8 and 26). The transferred response uses Adler, Lisack and Mano (2015, table A11, column 4) and the 2024 GDP series from World Bank (2026). Abel et al. (2025, para. 19, figure 13 and paras. 23–29) supply the inflation benchmark and historical interpretation. The adequacy weights and range use IMF (2016, para. 19 and Annex I). The reported optima and spread calibration use Cangul and Abel (2026, paras. 1–4, 12–13 and Annex I). The loss scale uses IMF (2026b, table 1) and bond pricing uses Ministry of Finance (2026a, pp. 3–4 and 2026b, cover and “Overview”).
