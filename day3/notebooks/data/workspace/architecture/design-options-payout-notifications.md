# Design options: redemption payout notifications

Today investors get no message when their redemption is paid. Complaints about "where is my money" are the second-largest complaint category. Two options were proposed.

## Option A: extend the mainframe batch
- Add a step to MFRED01 that writes a NOTIFY.DAILY file after the payout file is sent at 02:00.
- A new scheduled job on the Notification hub picks up the file at 06:00 and sends email and SMS.
- Effort: 10 weeks (mainframe change queue is 6 weeks). Run cost: low.
- Risks: notifications arrive 4 to 6 hours after payout; MFRED01 change adds to a fragile code base; restart of the 06:00 job may resend messages.

## Option B: event-driven notification service
- A small new service (PAYEVT) reads the bank's payout acknowledgement file as soon as it arrives (usually 02:20) and publishes a PayoutCompleted event per redemption to the event bus.
- The Notification hub subscribes and sends email and SMS. Idempotency key: payout_id.
- Effort: 7 weeks. Run cost: INR 2.2 lakh a year (event bus already exists).
- Risks: first production use of the event bus by Core Ops; needs an operational runbook; the acknowledgement file format is owned by Coastal Bank.
