# Guide: SIPs and Payment Mandates

*Fictional guide for training purposes only.*

Guide ID: PG-OPS-SIP · Version 2.2 · Effective 1 October 2026 · Audience: investor service and operations

This guide summarises the SIP rules that business users ask about most. The full rules are in the Systematic Transactions Specification (CMF-OPS-SYS).

## 1. SIP basics

- A SIP invests a fixed amount every month on the chosen SIP day: 1, 5, 10, 15, 20 or 25.
- Minimum monthly amount: CBEF INR 500, CSDF INR 1,000, CBAF INR 1,000, CTSF INR 500.
- The first instalment is at least 7 calendar days after registration, so the mandate can be validated.

## 2. Mandates

| Mandate | Limit per instalment | Set-up time | Notes |
|---|---|---|---|
| NACH debit mandate | As registered with the bank | 7 to 10 days | Has an end date; instalments fail with "Mandate expired" after it |
| UPI AutoPay | Up to INR 1,00,000 | Same day | The investor can revoke it in their UPI app at any time |

## 3. Sponsor banks

Contoso presents SIP debits to investors' banks through a **sponsor bank**. Each SIP registration records the sponsor bank used (`sponsor_bank`). Current sponsor banks: Coastal Bank, Northern Trust Bank, Harbour Bank, Union Co-operative Bank and Metro City Bank. If a sponsor bank rejects a day's presentation file, every instalment in that file fails on that day, whatever the investor's balance.

## 4. SIP statuses

| Status | Meaning |
|---|---|
| Active | Instalments are being presented every month |
| Paused | The investor paused instalments for 1 to 6 months. Pause requests must arrive 10 days before the first paused instalment |
| Cancelled | Stopped by the investor, or automatically after 3 consecutive failed instalments |
| Completed | All registered instalments have been made |

## 5. Handling failed instalments

1. A single failed instalment does not cancel the SIP. The next instalment is presented as usual.
2. After 3 consecutive failures the SIP is cancelled automatically and the investor is informed by email and SMS within 2 business days.
3. **Bank-side failures** ("Sponsor bank file rejected") are not counted towards the 3 consecutive failures. Operations re-presents them within 5 business days once the bank confirms the fix, and sends affected investors an apology message.
4. Report bank-side failure clusters to the Head of Operations on the same day, with: date, sponsor bank, count of failed instalments, total amount and affected schemes.

## 6. Useful measures

- **SIP book**: total monthly amount of Active SIPs.
- **SIP success rate**: Processed SIP instalments ÷ all presented SIP instalments (Processed + Failed) for a period.
- **Failure rate by reason**: helps separate investor-side problems (insufficient funds) from process problems (sponsor bank, mandate).
