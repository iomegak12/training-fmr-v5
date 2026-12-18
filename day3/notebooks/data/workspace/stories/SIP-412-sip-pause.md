# SIP-412: SIP Pause (ready for development)

**Epic:** SIP self-service · **Release:** 2027.02 · **Channels:** Mobile App, Website

## Story
As an investor with an active SIP, I want to pause my SIP for 1 to 6 months, so that I can manage a temporary cash shortage without cancelling my SIP.

## Business rules (from the Systematic Transactions Specification, section 4)
- BR1 A SIP can be paused for 1 to 6 consecutive instalments.
- BR2 The pause request must be received at least 10 calendar days before the first instalment to be paused.
- BR3 A SIP can be paused at most twice in a rolling 12-month period.
- BR4 Instalments during the pause are not presented to the bank and are not counted as failures.
- BR5 After the pause, instalments resume automatically on the next SIP date. The SIP end date moves forward by the number of paused instalments.
- BR6 A SIP Top-up that falls due during a pause is applied to the first instalment after the pause.
- BR7 The investor receives an email and SMS confirmation within 1 business day, and a reminder 5 days before instalments resume.
- BR8 ELSS (CTSF) SIPs can be paused; each instalment still has its own 3-year lock-in.

## Acceptance criteria
- AC1 Given an active SIP and a request 10 or more days before the next SIP date, when the investor pauses for 3 months, then the next 3 instalments are skipped and the status shows Paused.
- AC2 Given a request less than 10 days before the next SIP date, when the investor pauses, then the pause starts from the following instalment and the investor is told so.
- AC3 Given a SIP already paused twice in the last 12 months, when the investor requests a third pause, then the request is refused with a clear message.

## Technical notes
- New endpoint POST /api/v2/sips/{sipId}/pause {months: 1..6}
- Batch job SipPresentationJob must skip paused instalments.
- Mandate (NACH or UPI AutoPay) stays registered; nothing is sent to the bank.
