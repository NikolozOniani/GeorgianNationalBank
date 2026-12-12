# Table 1 calculations

All amounts are in USD millions. [Monthly records](../data/intervention.csv) use the National Bank of Georgia (NBG) perspective. The workbook reports commercial banks’ non-auction purchases, so the extract reverses their sign once. Positive values denote NBG purchases. The monthly disclosures do not identify execution dates.

## Panel A

The [calculation](table1.py) checks that auction purchases and sales, options exercised and swaps are zero throughout January 2025–September 2026. In this episode the signed non-auction flow is therefore the market net flow. Its positive part gives minimum purchases. The positive part of its negative gives minimum sales. Sum these bounds separately across months. Actual gross turnover is unidentified.

## Panel B

The [reserve accounts](../data/reserve_accounts.csv) give December stocks and annual transactions for 2025. Subtract 2024 year-end reserves from 2025 year-end reserves. Subtract balance-of-payments reserve transactions from that change to obtain the combined residual for valuation, other volume changes and revisions.

The annual report gives approximate government inflows and expenditure, both as positive magnitudes. Subtract 2025 market purchases and government inflows from reserve transactions and add back expenditure to obtain remaining transactions. Their composition is unidentified.

All differences use decimal inputs before display rounding. The approximation sign identifies the two government amounts and the residual that depends on them.
