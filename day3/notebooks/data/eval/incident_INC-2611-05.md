# Incident INC-2611-05: SIP instalments rejected by sponsor bank

*Fictional incident record for training. Status as of 5 November 2026, 18:00 IST.*

Priority: P2 · Service: SIP presentation · Incident manager: Operations duty manager · Opened: 5 Nov 2026 09:10

## Timeline (IST)

| Time | Event |
|---|---|
| 4 Nov 21:30 | Release 2026.11.1 of the SIP file generator deployed. Change list includes "header date in ISO format" |
| 5 Nov 06:10 | SipPresentationJob creates the presentation files for 5 November. Coastal Bank file: 60 instalments, INR 2,69,500 |
| 5 Nov 06:12 | Files for the other four sponsor banks sent and accepted |
| 5 Nov 07:45 | Coastal Bank SFTP returns REJECT: "HDR-03 invalid date in header" for the whole file |
| 5 Nov 08:30 | Operations sees 60 instalments with status Failed, reason "Sponsor bank file rejected" |
| 5 Nov 09:10 | Incident opened, P2 |
| 5 Nov 10:40 | Cause found: release 2026.11.1 changed the header date from DDMMYYYY to YYYYMMDD. Coastal Bank's validator only accepts DDMMYYYY. The other banks accept both |
| 5 Nov 12:15 | Header date change reverted in production (hotfix 2026.11.1a) |
| 5 Nov 15:30 | Coastal Bank confirms a corrected file can be presented on 10 Nov (their next re-presentation window) |
| 5 Nov 17:20 | Apology SMS and email to affected investors drafted; waiting for Compliance approval |

## Impact

- 60 SIP instalments failed, total INR 2,69,500, for 59 investors.
- All four schemes affected: CBAF 18 instalments, CTSF 15, CBEF 14, CSDF 13.
- Units were not allotted on 5 November. When re-presented, units will be allotted at the NAV of the date the money is realised.
- These failures are bank-side. Per the SIP and Mandates Guide, they do **not** count towards the 3-consecutive-failures auto-cancellation rule.
- No other sponsor bank was affected. No redemptions or lump-sum purchases were affected.

## Log extract

```
2026-11-05T06:10:02 INFO  SipPresentationJob bank=COASTAL file=SIP_COASTAL_20261105.txt records=60 amount=269500.00
2026-11-05T06:10:03 INFO  SipPresentationJob header=HDR|20261105|CONTOSOMF|060
2026-11-05T06:12:40 INFO  SftpSender bank=NORTHERN status=ACCEPTED
2026-11-05T06:12:41 INFO  SftpSender bank=HARBOUR status=ACCEPTED
2026-11-05T07:45:19 ERROR SftpReceiver bank=COASTAL file=SIP_COASTAL_20261105.txt status=REJECT code=HDR-03 msg="invalid date in header"
2026-11-05T07:45:20 WARN  InstalmentUpdater marking 60 instalments FAILED reason="Sponsor bank file rejected"
2026-11-05T12:15:44 INFO  Deploy version=2026.11.1a change="revert header date format to DDMMYYYY"
```

## Open actions

1. Re-present the 60 instalments on 10 Nov (owner: SIP Operations).
2. Send the apology message after Compliance approval (owner: Investor Services).
3. Add a contract test per sponsor bank file format to the release pipeline (owner: Payments Engineering).
4. Check that the auto-cancellation job ignores bank-side failures (see defect D-2240) (owner: QA).

## Not yet known

- Whether any affected investor has complained.
- Whether the 10 Nov re-presentation will need a fresh mandate check for UPI AutoPay instalments.
