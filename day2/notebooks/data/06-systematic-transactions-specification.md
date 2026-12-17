# Systematic Transactions Specification: SIP, SIP Top-up, SIP Pause, STP and SWP

*Fictional document for training purposes only.*

Document ID: CMF-OPS-SYS · Version 9.1 · Effective 1 October 2026 · Owner: Investor Operations, Contoso Asset Management Ltd.

## 1. Scope

This specification defines the business rules for systematic transactions in all open-ended schemes of Contoso Mutual Fund. Scheme-specific minimum amounts are in each scheme's Scheme Information Document (SID). Where this document and a SID differ, the SID prevails for that scheme.

## 2. Systematic Investment Plan (SIP)

### 2.1 Registration

- Frequencies: monthly and quarterly. Weekly and daily SIPs are not offered.
- SIP date: any date from the 1st to the 28th of the month. If the SIP date is not a business day, the instalment is processed on the next business day.
- Payment mandate: NACH debit mandate or UPI AutoPay mandate. A UPI AutoPay mandate can be used for instalments of up to INR 1,00,000. Larger instalments need a NACH mandate.
- The first instalment must be at least 7 calendar days after the SIP registration date, so that the mandate can be validated.
- Minimum number of instalments and minimum amounts are defined in the SID of each scheme. A SIP with no end date runs until December 2099 or until cancelled.

### 2.2 Failed instalments

- If an instalment fails because of insufficient funds, the AMC does not retry it in the same month.
- If 3 consecutive instalments fail, the SIP is cancelled automatically and the investor is informed by email and SMS within 2 business days.
- The AMC does not charge for failed instalments. The investor's bank may charge a fee.

### 2.3 Cancellation

- An investor can cancel a SIP at any time. The request must be received at least 10 calendar days before the next SIP date to stop that instalment; otherwise cancellation applies from the following instalment.

## 3. SIP Top-up

SIP Top-up increases the SIP instalment automatically at a fixed interval.

| Rule | Value |
|---|---|
| Top-up frequency | Half-yearly or yearly |
| Top-up type | Fixed amount (minimum INR 500, in multiples of INR 100) or percentage (5%, 10%, 15% or 20%) |
| Top-up cap | Optional maximum instalment amount. Once the cap is reached, top-ups stop and the SIP continues at the cap |
| Availability | Monthly SIPs only |
| When it can be chosen | At SIP registration, or later for an existing SIP |
| First top-up date | First SIP date after the chosen interval, counted from the first instalment, or from the date top-up is added for an existing SIP |

Rounding: for percentage top-ups, the new instalment is rounded up to the nearest INR 10.

Example: a monthly SIP of INR 5,000 with a yearly 10% top-up and a cap of INR 7,000 becomes INR 5,500 in year 2, INR 6,050 in year 3, INR 6,660 in year 4 (6,655 rounded up to the nearest 10) and INR 7,000 from year 5 (7,326 capped at 7,000).

If adding a top-up would take an instalment above the UPI AutoPay limit of INR 1,00,000, the investor must register a NACH mandate before the top-up takes effect; otherwise the top-up is not applied and the SIP continues at the current amount.

## 4. SIP Pause

- An investor can pause a monthly SIP for 1 to 6 consecutive instalments.
- A SIP can be paused at most once in any rolling 12-month period.
- The pause request must be received at least 10 calendar days before the first instalment to be paused.
- Paused instalments do not count as failed instalments.
- The SIP end date is not extended because of a pause.
- A SIP Top-up that falls due during a pause is applied to the first instalment after the pause.

## 5. Systematic Transfer Plan (STP)

STP moves a fixed amount from a source scheme to a target scheme at regular intervals.

| Rule | Value |
|---|---|
| Source schemes | Debt schemes only (for example CSDF) |
| Target schemes | Any equity or hybrid scheme, except CTSF (ELSS), which is allowed only as a target with monthly frequency |
| Frequencies | Weekly (every Monday) and monthly (any date from 1 to 28) |
| Minimum instalments | 6 |
| Minimum amount per instalment | INR 1,000 |

Each STP instalment is processed as a switch: a redemption from the source scheme and a purchase in the target scheme. Exit load of the source scheme applies to each STP instalment. If the source scheme balance is lower than the STP amount, the available balance is transferred and the STP is then terminated.

## 6. Systematic Withdrawal Plan (SWP)

| Rule | Value |
|---|---|
| Frequencies | Monthly and quarterly |
| Withdrawal date | Any date from 1 to 28 |
| Minimum amount per withdrawal | INR 1,000 |
| Minimum instalments | 6 |
| Not available for | CTSF units within the lock-in period |

Each SWP instalment is a redemption: exit load applies as per the scheme's SID. If the balance is lower than the SWP amount, the full balance is redeemed and the SWP is terminated.

## 7. Notifications

- Registration, modification, pause and cancellation of any systematic plan: confirmation by email and SMS within 1 business day.
- Each successful instalment: account statement by email within 5 business days.

## 8. Change history

| Version | Date | Change |
|---|---|---|
| 9.1 | 1 October 2026 | SIP Pause limited to once in a rolling 12 months (earlier: twice) |
| 9.0 | 1 April 2026 | SIP Top-up rounding rule added; UPI AutoPay limit raised from INR 15,000 to INR 1,00,000 |
