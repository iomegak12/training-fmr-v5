# NAV Computation and Cut-off Policy

*Fictional document for training purposes only.*

Document ID: CMF-OPS-NAV · Version 6.0 · Effective 1 October 2026 · Owner: Fund Accounting, Contoso Asset Management Ltd.

Applies to all open-ended schemes of Contoso Mutual Fund, including CBEF, CSDF, CBAF and CTSF.

## 1. Purpose

This policy defines how the net asset value (NAV) of each scheme is computed, valued, published and corrected, and which NAV applies to an investor transaction.

## 2. NAV formula

NAV per unit = (Market or fair value of investments + Current assets, including accrued income - Current liabilities and provisions, including accrued expenses) / Number of units outstanding at the end of the day

- NAV is computed separately for each plan and option.
- NAV is rounded to 4 decimal places. Units are allotted up to 3 decimal places.
- Expenses (TER) are accrued daily, as a proportion of daily net assets.

## 3. Valuation rules

| Asset | Valuation basis |
|---|---|
| Listed equity | Closing price on the principal stock exchange. If not traded that day, the last traded price within the previous 30 days; otherwise fair value set by the Valuation Committee |
| Government securities and corporate bonds | Average of prices provided by the two appointed valuation agencies |
| Money market instruments | Average of prices provided by the two appointed valuation agencies |
| Equity derivatives | Settlement price published by the exchange |
| Units of REITs and InvITs | Closing price on the exchange |
| TREPS and reverse repo with maturity up to 1 day | Amortised cost |

The Valuation Committee meets every month and also within 1 business day of any event that makes a market price unreliable, such as a trading suspension or a default by an issuer.

## 4. NAV publication

- NAV is computed for every business day.
- NAV for all schemes must be published on the AMC website and on the industry association website by 11:00 pm on the same business day.
- If NAV cannot be published by 11:00 pm, Fund Accounting must inform the Head of Operations and the Compliance Officer immediately, and publish the NAV with a reason for the delay by 10:00 am on the next business day.
- A delay beyond 10:00 am on the next business day is a reportable incident and must be reported to the Board of the AMC and to the regulator within 2 business days.

## 5. Cut-off times and applicable NAV

All times are Indian Standard Time and are measured by the time stamp on the application at an official point of acceptance or on the online platform.

| Transaction | Cut-off time | Applicable NAV |
|---|---|---|
| Purchase or switch-in (all amounts) | 3:00 pm | NAV of the business day on which the funds are available for use by the scheme before the cut-off. If funds are realised after the cut-off, the NAV of the next business day |
| Redemption or switch-out | 3:00 pm | Received before cut-off: NAV of the same business day. Received after cut-off: NAV of the next business day |
| SIP instalment | 3:00 pm on the SIP date | NAV of the business day on which the instalment amount is realised |

For a switch, the switch-out leg follows the redemption rule and the switch-in leg follows the purchase rule. Funds for the switch-in are treated as available on the day the switch-out is processed.

Example: an investor submits a purchase of INR 50,000 into CBEF at 2:40 pm on Tuesday, but the bank credits the funds to the scheme account at 3:25 pm on Tuesday. The applicable NAV is Wednesday's NAV, because the funds were realised after the cut-off.

## 6. NAV errors and investor compensation

A NAV error is a difference between the published NAV and the correct NAV.

| Scheme type | Tolerance | Action when error exceeds tolerance |
|---|---|---|
| Equity and hybrid schemes (CBEF, CBAF, CTSF) | 0.50% of the correct NAV | Compensate affected investors and the scheme |
| Debt schemes (CSDF) | 0.25% of the correct NAV | Compensate affected investors and the scheme |

- Errors within tolerance are corrected from the date of detection; past transactions are not reprocessed.
- For errors above tolerance, all transactions processed at the wrong NAV are reprocessed. Investors who received less (redeeming investors when NAV was understated, purchasing investors when NAV was overstated) are compensated by the AMC from its own funds. Excess amounts paid to investors are not recovered from them; the AMC makes good the loss to the scheme.
- Compensation must be paid within 30 days of detection of the error.
- Every NAV error above tolerance is reported to the Trustees within 5 business days, with root cause and corrective actions.

## 7. Controls

1. Daily maker-checker review of the NAV by two Fund Accounting officers before publication.
2. Automated variance check: if a scheme's NAV moves by more than 3% (equity and hybrid) or 0.30% (debt) against the previous day, while its benchmark moves by less than half of that, publication is held until the Head of Fund Accounting approves it.
3. Monthly reconciliation of units outstanding with the registrar.

## 8. Change history

| Version | Date | Change |
|---|---|---|
| 6.0 | 1 October 2026 | Next-day publication deadline of 10:00 am added; variance check threshold for debt schemes changed from 0.50% to 0.30% |
| 5.2 | 1 April 2025 | Compensation timeline changed from 45 to 30 days |
