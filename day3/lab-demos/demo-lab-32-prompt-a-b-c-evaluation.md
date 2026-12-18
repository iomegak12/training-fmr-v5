# Lab 32 demo prompts: Prompt A vs B vs C: evaluate before you ship

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

Full lab guide: `lab-guides/lab-32-prompt-a-b-c-evaluation.md`

Run each of Prompts 1 to 3 **twice**, each time in a **new chat** with no system prompt, so that you can judge reliability. Paste each output into the scorecard in the lab guide.

## 1. Prompt A (minimal)

**Model:** gpt-5.4-mini  
**Settings:** New chat. Reasoning effort: low. No system prompt.

```text
Summarise this incident.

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
```

## 2. Prompt B (role and format)

**Model:** gpt-5.4-mini  
**Settings:** New chat. Reasoning effort: low. No system prompt.

```text
You are an operations manager at a mutual fund. Write a short summary of the incident below for senior business stakeholders.
Use these headings: What happened, Impact, Cause, Fix, Next steps. Keep it under 200 words.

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
```

## 3. Prompt C (role, grounding rules, exact structure)

**Model:** gpt-5.4-mini  
**Settings:** New chat. Reasoning effort: low. No system prompt.

```text
You are an operations manager at Contoso Mutual Fund writing for the Head of Operations, Product and Compliance.

Task: summarise incident INC-2611-05 using ONLY the incident record between the <incident> tags.

Rules:
1. Every number, date, time and name must appear in the record. Do not calculate new figures.
2. If something is not in the record (for example complaints or compensation), write "Not yet known" instead of guessing.
3. Do not assign blame to people or to the bank. Describe causes as the record does.
4. Plain business English. No log lines, no jargon such as SFTP or HDR-03.

Output exactly these sections, in Markdown:
## Summary (2 sentences)
## Impact (bullets: instalments, amount, investors, schemes, what was not affected)
## Cause (1 to 2 sentences)
## Resolution so far (bullets with times)
## Next steps (table: action, owner, date if known)
## Not yet known (bullets)

<incident>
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
</incident>
```

## 4. Judge prompt (score one output)

**Model:** gpt-5.4-mini  
**Settings:** New chat for each output. Reasoning effort: high.

```text
You are a strict evaluator of incident summaries written for business stakeholders.
Score the SUMMARY against the INCIDENT RECORD and the KEY FACTS.

Rubric (1 to 5 each):
- Accuracy: 5 = every statement matches the record; 1 = major errors.
- Completeness: 5 = all key facts a stakeholder needs; 1 = most missing.
- Readability: 5 = clear, structured, plain business English, right length for executives.
- Groundedness: 5 = nothing beyond the record; 1 = several invented claims (for example compensation, complaints, blame).

Rules: judge only against the record; a plausible claim not in the record is unsupported; do not reward length.

Output: a table with the four scores and one-line reasons, then "Unsupported claims:" (quoted) and "Missing key facts:" (IDs).

<key_facts>
F1 Date 5 November 2026 | F2 Coastal Bank rejected the SIP presentation file | F3 60 instalments failed | F4 INR 2,69,500
F5 59 investors | F6 All four schemes | F7 Cause: release 2026.11.1 changed the header date format | F8 Reverted at 12:15 (hotfix 2026.11.1a)
F9 Bank-side failures do not count towards auto-cancellation | F10 Re-presentation on 10 November | F11 Apology waiting for Compliance approval
</key_facts>

<incident_record>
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
</incident_record>

<summary>
PASTE ONE OUTPUT HERE
</summary>
```

## 5. Trainer answer key

| | Prompt A | Prompt B | Prompt C |
|---|---|---|---|
| Accuracy | Usually 4 to 5 | 4 to 5 | 5 |
| Completeness | Varies a lot between runs: often misses F5, F9, F11 | Better; headings force cause and fix, often misses F9 and "not yet known" | Highest; the structure asks for "not affected" and "not yet known" |
| Reliability | Low: length and content change between runs | Medium | High: same sections every time |
| Readability | Often too long, may copy log lines and codes (HDR-03, SFTP) | Good | Good; the table of next steps helps executives |
| Hallucination risk | Medium: may speculate about bank outage or compensation | Medium: "Next steps" invites invented actions | Low: explicit "Not yet known" rule |
| Input tokens | Smallest | Small | Largest (about 150 more words) |

**Teaching points:** the difference between A and C is not "a better sentence", it is **rules for unknowns, a fixed structure and a grounding instruction**. Ask the room whether C's extra input cost is worth it (usually yes for anything a senior stakeholder reads). Point out where the judge disagreed with the room: that is why Lab 34 adds a human check.
