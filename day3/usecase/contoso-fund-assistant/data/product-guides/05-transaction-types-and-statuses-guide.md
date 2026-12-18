# Guide: Transaction Types, Statuses and Failure Reasons

*Fictional guide for training purposes only.*

Guide ID: PG-OPS-TXN · Version 1.6 · Effective 1 October 2026 · Audience: operations, investor service and business users of the transaction reports

This guide explains what each value in the transaction records means, so that business users can read reports and answers from the Fund Assistant correctly.

## 1. Transaction types

| Type | Meaning | Money direction | Units |
|---|---|---|---|
| PURCHASE | One-time (lump sum) investment, including additional purchases | Investor to fund | Allotted |
| SIP | One instalment of a Systematic Investment Plan | Investor to fund | Allotted |
| REDEMPTION | Investor sells units for money | Fund to investor | Redeemed |
| SWITCH_OUT | Units sold in one scheme as the first leg of a switch | Stays inside Contoso | Redeemed |
| SWITCH_IN | Units bought in another scheme with the switch-out proceeds | Stays inside Contoso | Allotted |

A switch always produces a SWITCH_OUT and a SWITCH_IN of equal value on the same date. When reporting "new money" (gross sales), count PURCHASE and SIP only. Switches move existing money between schemes and are not new money.

## 2. Amounts and units

- `amount` is in Indian rupees (INR).
- For PURCHASE and SIP, `amount` is the money paid by the investor. Stamp duty (0.005%) is deducted before units are allotted: units = (amount − stamp duty) ÷ NAV.
- For REDEMPTION, `amount` is the **net payout** after exit load. Gross redemption value = amount + exit_load_amount.
- `nav_date` is the date whose NAV was applied. It can be later than `txn_date` when the transaction was made on a weekend or after the 3:00 pm cut-off.
- Failed, Rejected and Pending transactions have no units and no NAV.

## 3. Statuses

| Status | Meaning | Does it affect holdings? |
|---|---|---|
| Processed | Completed. Units were allotted or redeemed | Yes |
| Pending | Received, waiting for funds or for the NAV of the applicable day | Not yet |
| Failed | Payment did not succeed (bank or mandate problem). The investor can retry | No |
| Rejected | Stopped by a rule before processing (KYC, minimum amount, lock-in) | No |

Business reports of sales and redemptions must use **Processed** transactions only, unless the question is about failures.

## 4. Failure and rejection reasons

| Reason | Status | Typical cause | Who fixes it |
|---|---|---|---|
| Insufficient funds in bank account | Failed | Investor's account balance was too low on the SIP date | Investor |
| Mandate expired | Failed | NACH mandate end date passed | Investor registers a new mandate |
| UPI AutoPay mandate revoked by investor | Failed | Investor cancelled the mandate in their UPI app | Investor |
| Sponsor bank file rejected | Failed | The sponsor bank rejected the whole presentation file for that day. Not the investor's fault | Operations and the sponsor bank |
| Cheque returned unpaid | Failed | Cheque bounced | Investor |
| KYC not compliant | Rejected | KYC status Pending or Expired | Investor completes KYC |
| Amount below scheme minimum | Rejected | Amount less than the scheme minimum | Investor |
| Units under lock-in | Rejected | ELSS units less than 3 years old | Not fixable until the lock-in ends |

A sudden cluster of "Sponsor bank file rejected" failures on one date, all through the same sponsor bank, points to a bank-side or file-format incident, not to investor behaviour. Operations must re-present those instalments and inform affected investors. See the SIP and Mandates Guide, section 5.

## 5. Channels and payment modes

Channels: Mobile App, Website, Branch, Distributor Platform. Payment modes: UPI, Net Banking, NACH, Cheque, and "Not applicable" for redemptions and switches.

## 6. Privacy rules for reports

- Investor PAN and mobile numbers are stored masked. Never try to unmask them.
- Do not export investor-level lists outside the operations team. Aggregate reports (by scheme, month, channel, branch) are preferred for business users.
