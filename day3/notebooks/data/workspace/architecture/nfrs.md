# Non-functional requirements: redemption payout notifications

- NFR1 Investors are notified within 15 minutes of the payout file being accepted by the bank.
- NFR2 No duplicate notifications for the same payout, even when a job is restarted.
- NFR3 Peak load: 40,000 redemptions on the last business day of March.
- NFR4 Notifications must not contain full bank account numbers or PAN (last 4 digits only).
- NFR5 Every notification is traceable to a payout record for 8 years (audit).
- NFR6 The solution must not increase the change lead time of the mainframe batch (MFRED01).
- NFR7 Run cost under INR 3 lakh a year.
