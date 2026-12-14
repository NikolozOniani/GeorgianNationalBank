# Calculation notes

## Table 1

Table 1 amounts are in USD millions. [Monthly records](../data/intervention.csv) use the National Bank of Georgia (NBG) perspective. The workbook reports commercial banks’ non-auction purchases, so the extract reverses their sign once. Positive values denote NBG purchases. The monthly disclosures do not identify execution dates.

### Panel A

The [calculation](table1.py) checks that auction purchases and sales, options exercised and swaps are zero throughout January 2025–September 2026. In this episode the signed non-auction flow is therefore the market net flow. Its positive part gives minimum purchases. The positive part of its negative gives minimum sales. Sum these bounds separately across months. Actual gross turnover is unidentified.

### Panel B

The [reserve accounts](../data/reserve_accounts.csv) give December stocks and annual transactions for 2025. Subtract 2024 year-end reserves from 2025 year-end reserves. Subtract balance-of-payments reserve transactions from that change to obtain the combined residual for valuation, other volume changes and revisions.

The annual report gives approximate government inflows and expenditure, both as positive magnitudes. Subtract 2025 market purchases and government inflows from reserve transactions and add back expenditure to obtain remaining transactions. Their composition is unidentified.

All differences use decimal inputs before display rounding. The approximation sign identifies the two government amounts and the residual that depends on them.

## Reading the outputs

[Monthly results](exhibits.py) cover January 2025 through September 2026. Dollar and lari aggregates are in millions unless stated. Rates are annual percentages. A quote is GEL per USD. Each row records the observed quote and policy rate, and a lower bound on gross purchases. The local VIX and SOFR inputs are excluded from generated tables and monthly output. The three alternative quotes, the alternative policy rate and the relative and rebased CPI are conditional simulations. The purchased lot includes reinvested income. Usable balances, peak needs and gaps refer to separate forward windows. Never sum overlapping shortfalls.

| Section | Processed inputs and calculation |
|---|---|
| 2.2, 3.5, 5.5 | [Other results](value.py) use `observations.json` for reserve and monetary gold stocks, audited ounces, USD prices and values, two groups of monthly 2024 household means in GEL and the January 2026 issue terms. Category keys are the nine matched CPI groups. The currency of transfers is unknown. The full, half and zero spread effects on proceeds are scenarios. |
| 3.1 | [Historical estimates](evidence.py) match `auctions.csv` to earlier same-year weekdays using `quotes.csv` at valid dates. Purchase indicators are one for purchases and zero for other auction dates. For the monthly regressions, `history.csv` starts in November 2015 to supply lags. Each result lists sample size, purchase coefficient, its standard error, sale coefficient and its standard error. Bartlett weights cover h + 1 lags at horizon h, with the n/(n − k) adjustment. The coefficients measure associations. |
| 3.1 | [Rejected model](rejected.py) combines the 2020–24 history with `global.csv` (policy, log change in the broad dollar index times 100 and episode reserves excluding gold and SDRs) and the locally prepared monthly VIX means. Six-month blocks, 57 fitted months, 199 draws, seed 20261116. U denotes instability, R a remaining reserve failure and A an admissible draw. The model fails the 90 percent criterion. Its endpoint never enters Figure 1. |
| 3.2–3.5, Figure 1 | [Policy feedback](policy.py) uses `market.csv` for valid month-end quotes and policy decisions, `gdp.csv` for annual USD GDP, and `cpi.csv` for national monthly price relatives (previous month = 100). December 2024 is the opening quote. Each purchase revision has a 180-month projection. The accounting interface retains the research convention of nine decimal places for model series. |
| 4.1, 4.6, 5.1 | [Checks](evidence.py) sum scheduled and subsequent three-month principal in `payments.csv` (SDR, a blank day denotes no payment). The 2011 coupon follows [Ministry of Finance (2011)](https://www.rns-pdf.londonstockexchange.com/rns/6239E_-2011-4-8.pdf), conditions 4–5. `certificates.csv` contains issue and maturity dates, face and settlement amounts in GEL. Accrual uses effective daily compounding through September 30. The attributable share is unknown. |
| 4.2–4.5, Figure 2, Table 2 | [Coverage and timing](reserves.py) use locally calculated SOFR means for returns, `liquidity.csv` for opening assets and cumulative net calls at 1, 3 and 12 months, `history.csv` for the April 2020–March 2021 sales and `imports.csv` for two lagged months of merchandise imports. Each schedule is revalued at its own simulated quotes and rates. |
| 4.6 | December 2025 exports, broad money, debt and liabilities in `observations.json` are USD millions. Apply [IMF (2016), paragraph 19](https://www.imf.org/external/np/pp/eng/2016/060316.pdf#page=14). The September 2026 denominator is unavailable. The checks of Cangul and Abel (2026), Annex I, cover the spread, dollarization and loss equations. Their joint optimum remains unidentified. |
| 5.1–5.4, Table 3 | [Valuation](value.py) separates nominal interest flows from opportunity costs at December 2024 prices. Base assumptions include a 3 percent real discount rate, five years of continuation, 10 percent annual initial hazard and a first loss equal to 10 percent of 2025 GDP (USD 38.1 billion, IMF 2026, table 1). Required changes in risk are break-even conditions. Achieved changes are unknown. |

The exchange-rate response in Adler, Lisack and Mano (2015), table A11, column 4, is the external calibration. Figure 1 uses one-quarter, one-half and all of the 1.913 impact with half-lives of 3, 10 and 20 months. The policy responses and inflation targets in `CASES` are assumptions informed by Abel et al. (2025), paragraph 19 and figure 13. The intervention response for Georgia remains unidentified. The [linked manuscript](https://github.com/NikolozOniani/GeorgianNationalBank/blob/8050e98692cc615292c9120b056d9c662badd1cc/manuscript/PAPER.md) gives the bibliographic references and scenario definitions.
