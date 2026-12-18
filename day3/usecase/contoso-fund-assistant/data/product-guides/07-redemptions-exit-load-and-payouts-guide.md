# Guide: Redemptions, Exit Load and Payouts

*Fictional guide for training purposes only. Not investment or tax advice.*

Guide ID: PG-OPS-RED · Version 1.3 · Effective 1 October 2026 · Audience: investor service and operations

## 1. How a redemption works

1. The investor asks to redeem an amount or a number of units, through the Mobile App, Website, Branch or a distributor.
2. The applicable NAV depends on the 3:00 pm cut-off: before cut-off, same business day; after cut-off, next business day.
3. Units are redeemed first-in, first-out (FIFO).
4. Exit load, if any, is deducted from the redemption value.
5. The net payout is credited to the investor's registered bank account.

## 2. Exit load by scheme

| Scheme | Exit load |
|---|---|
| CBEF | 1% within 365 days of allotment; nil after |
| CSDF | 0.25% within 30 days of allotment; nil after |
| CBAF | First 10% of units of each purchase free within 1 year; 1% on the rest within 365 days; nil after |
| CTSF | Nil, but each purchase has a 3-year lock-in |

Exit load is retained in the scheme. It is not income for the AMC.

## 3. Payout timelines

| Scheme | Payout within |
|---|---|
| CSDF | 1 business day of the NAV date |
| CBEF, CBAF, CTSF | 3 business days of the NAV date |

A payout later than this is a service failure. Investor Services logs it, and the investor is paid interest at 15% a year for the delay.

## 4. Reading redemption data

- `amount` = net payout. `exit_load_amount` = load deducted. Gross redemption value = amount + exit_load_amount.
- A redemption with status **Rejected** and reason "Units under lock-in" moved no money.
- A redemption with status **Pending** is waiting for its NAV date or payout file.

## 5. Questions business users often ask

- "How much exit load did we collect last quarter?" Sum `exit_load_amount` of Processed redemptions in the period.
- "Which scheme had the most redemptions in March?" Count or sum Processed REDEMPTION rows by scheme for March.
- "How many ELSS redemptions were rejected?" Count CTSF REDEMPTION rows with status Rejected.
