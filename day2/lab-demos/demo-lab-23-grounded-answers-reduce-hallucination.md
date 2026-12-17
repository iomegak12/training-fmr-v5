# Lab 23 demo prompts: Grounded answers: reducing hallucination

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

## 1. Naive prompt

**Model:** gpt-4.1-mini  
**Settings:** New chat. Temperature 0.

```text
Answer these questions about the SIP Top-up project.

<document id="BRD-CI-2026-14 part 1">
BRD-CI-2026-14: SIP Top-up and SIP Pause in the Contoso Invest app
Version 0.9 (draft for review) · Product owner: R. Menon · Date: 2 November 2026

1. Background
Contoso Invest lets retail investors buy and manage Contoso Mutual Fund schemes. Today an investor who wants
to increase a SIP must cancel it and register a new one, which needs a new mandate and restarts the minimum
instalment count. Call centre data for July to September 2026 shows 3,412 calls about "increasing my SIP" and
2,180 calls about "skipping a SIP for a few months". About 9% of investors who cancel a SIP say in the exit
survey that they only wanted a short break. Competitor apps offer both features.

2. Goals
G1. Let investors add an automatic yearly or half-yearly increase (Top-up) to a monthly SIP, at registration or later.
G2. Let investors pause a monthly SIP for a short period without cancelling it.
G3. Reduce SIP cancellations by 15% within six months of launch.
G4. Reduce related call centre volume by 40% within three months of launch.

3. Out of scope
- Weekly and daily SIPs (not offered by Contoso).
- Top-up and Pause for quarterly SIPs in this release.
- Changes to STP and SWP.
- Assisted (distributor) channel. The distributor portal will follow in a later release.

4. Users
- Retail investor using the Android app, iOS app or web portal.
- Investor Operations staff using the back-office console to view and, if needed, reverse a request.
- Call centre agents, read-only.
</document>

<document id="BRD-CI-2026-14 part 2">
5. Functional requirements: SIP Top-up
FR-1  An investor can add a Top-up to any active monthly SIP, or choose it at SIP registration.
FR-2  Top-up frequency: half-yearly or yearly.
FR-3  Top-up type: fixed amount (minimum INR 500, multiples of INR 100) or percentage (5, 10, 15 or 20).
FR-4  The investor may set an optional cap (maximum instalment). When the cap is reached, top-ups stop and the SIP
      continues at the cap.
FR-5  Percentage top-ups are rounded UP to the nearest INR 10.
FR-6  The first top-up applies on the first SIP date after the chosen interval, counted from the first instalment, or
      from the date the top-up was added for an existing SIP.
FR-7  If a top-up would take the instalment above INR 1,00,000 and the SIP uses UPI AutoPay, the app must ask the
      investor to register a NACH mandate. If no NACH mandate is active 10 days before the top-up date, the top-up
      is skipped for that cycle and the investor is notified.
FR-8  The app shows a projected instalment schedule for the next 10 years before the investor confirms.
FR-9  An investor can remove a Top-up at any time. Removal takes effect from the next instalment if received at least
      10 calendar days before it.

6. Functional requirements: SIP Pause
FR-10 An investor can pause an active monthly SIP for 1 to 6 consecutive instalments.
FR-11 The pause request must be received at least 10 calendar days before the first instalment to be paused.
FR-12 A SIP can be paused at most once in any rolling 12-month period.
FR-13 Paused instalments do not count as failed instalments for the 3-consecutive-failures cancellation rule.
FR-14 The SIP end date is not extended because of a pause.
FR-15 A Top-up that falls due during a pause is applied to the first instalment after the pause.
FR-16 An investor can cancel a pause (resume early) if the request is received at least 10 calendar days before the
      next paused instalment.
FR-17 Pause is not available for SIPs in CTSF (ELSS) in this release. [OPEN QUESTION Q3: confirm with Compliance]
</document>

<document id="REQ-SIP-07">
REQ-SIP-07: SIP Top-up calculation
R1  Top-up frequency is half-yearly or yearly.
R2  Top-up type is a fixed amount (minimum INR 500, multiples of INR 100) or a percentage: 5, 10, 15 or 20.
R3  The cap (maximum instalment) is OPTIONAL. When the cap is reached, top-ups stop and the SIP continues at the cap.
R4  Percentage top-ups are rounded UP to the nearest INR 10.
R5  If the new instalment would exceed INR 1,00,000 and the SIP uses UPI AutoPay, the top-up is skipped unless a NACH
    mandate is active 10 days before the top-up date. The investor is notified.
R6  A Top-up that falls due during a SIP Pause is applied to the first instalment after the pause.
</document>

<document id="DES-SIP-07">
DES-SIP-07: SIP Top-up, technical design v0.4 (author: platform team)

API
  POST /api/v2/sips/{sipId}/topup
  Body: { "frequency": "YEARLY" | "HALF_YEARLY",
          "type": "PERCENT" | "FIXED",
          "value": number,            // percent: 5, 10, 15, 20, 25; fixed: >= 500
          "capAmount": number }       // required, must be > current instalment
  Responses: 201 Created, 400 Validation error, 409 SIP not active

Data model (table sip_topup)
  sip_id            VARCHAR(20)  PK
  frequency         VARCHAR(12)
  topup_type        VARCHAR(8)
  topup_value       DECIMAL(9,2)
  cap_amount        DECIMAL(12,2) NOT NULL
  next_topup_date   DATE
  created_at        TIMESTAMP

Processing
  A nightly job (TopUpScheduler, 01:00 IST) finds SIPs whose next_topup_date is today and calls
  SipTopUpService.applyTopUp(). The new amount is sent to the RTA in the next instalment file.
  Mandate checks are done by the instalment presentation job, not by the Top-up job.
  Pause handling: if the SIP is paused on next_topup_date, next_topup_date is moved forward by one interval.
</document>

Questions:
Q1. How many call centre calls about increasing a SIP were received, and in which period?
Q2. What HTTP status does the API return if capAmount is lower than the current instalment?
Q3. Which team owns the TopUpScheduler job, and who is on call for it?
Q4. What is the retry policy if the TOPUP_NEEDS_NACH notification fails to send?
Q5. Is SIP Pause allowed for ELSS (CTSF) SIPs?
Q6. By how much must SIP cancellations fall, and by when?
```

## 2. Grounded prompt

**Model:** gpt-4.1-mini, then gpt-5.4-mini  
**Settings:** New chat each. gpt-4.1-mini at temperature 0; gpt-5.4-mini at reasoning effort low.

```text
You answer questions strictly from the documents provided. You are being evaluated on accuracy, not on helpfulness.

For each question:
1. Evidence: quote the exact sentence(s) from the documents that answer it, with the document ID. If there is no such sentence, write "No evidence".
2. Answer: based only on the evidence.
   - If there is no evidence, the answer is exactly: NOT FOUND IN DOCUMENTS.
   - If the answer requires a step of reasoning beyond the quote, start it with "Inference:" and explain the step.
3. Confidence: High (directly stated), Medium (inferred), or None (not found).

Never use general knowledge about APIs, banks, mutual funds or software teams to fill a gap.

<document id="BRD-CI-2026-14 part 1">
BRD-CI-2026-14: SIP Top-up and SIP Pause in the Contoso Invest app
Version 0.9 (draft for review) · Product owner: R. Menon · Date: 2 November 2026

1. Background
Contoso Invest lets retail investors buy and manage Contoso Mutual Fund schemes. Today an investor who wants
to increase a SIP must cancel it and register a new one, which needs a new mandate and restarts the minimum
instalment count. Call centre data for July to September 2026 shows 3,412 calls about "increasing my SIP" and
2,180 calls about "skipping a SIP for a few months". About 9% of investors who cancel a SIP say in the exit
survey that they only wanted a short break. Competitor apps offer both features.

2. Goals
G1. Let investors add an automatic yearly or half-yearly increase (Top-up) to a monthly SIP, at registration or later.
G2. Let investors pause a monthly SIP for a short period without cancelling it.
G3. Reduce SIP cancellations by 15% within six months of launch.
G4. Reduce related call centre volume by 40% within three months of launch.

3. Out of scope
- Weekly and daily SIPs (not offered by Contoso).
- Top-up and Pause for quarterly SIPs in this release.
- Changes to STP and SWP.
- Assisted (distributor) channel. The distributor portal will follow in a later release.

4. Users
- Retail investor using the Android app, iOS app or web portal.
- Investor Operations staff using the back-office console to view and, if needed, reverse a request.
- Call centre agents, read-only.
</document>

<document id="BRD-CI-2026-14 part 2">
5. Functional requirements: SIP Top-up
FR-1  An investor can add a Top-up to any active monthly SIP, or choose it at SIP registration.
FR-2  Top-up frequency: half-yearly or yearly.
FR-3  Top-up type: fixed amount (minimum INR 500, multiples of INR 100) or percentage (5, 10, 15 or 20).
FR-4  The investor may set an optional cap (maximum instalment). When the cap is reached, top-ups stop and the SIP
      continues at the cap.
FR-5  Percentage top-ups are rounded UP to the nearest INR 10.
FR-6  The first top-up applies on the first SIP date after the chosen interval, counted from the first instalment, or
      from the date the top-up was added for an existing SIP.
FR-7  If a top-up would take the instalment above INR 1,00,000 and the SIP uses UPI AutoPay, the app must ask the
      investor to register a NACH mandate. If no NACH mandate is active 10 days before the top-up date, the top-up
      is skipped for that cycle and the investor is notified.
FR-8  The app shows a projected instalment schedule for the next 10 years before the investor confirms.
FR-9  An investor can remove a Top-up at any time. Removal takes effect from the next instalment if received at least
      10 calendar days before it.

6. Functional requirements: SIP Pause
FR-10 An investor can pause an active monthly SIP for 1 to 6 consecutive instalments.
FR-11 The pause request must be received at least 10 calendar days before the first instalment to be paused.
FR-12 A SIP can be paused at most once in any rolling 12-month period.
FR-13 Paused instalments do not count as failed instalments for the 3-consecutive-failures cancellation rule.
FR-14 The SIP end date is not extended because of a pause.
FR-15 A Top-up that falls due during a pause is applied to the first instalment after the pause.
FR-16 An investor can cancel a pause (resume early) if the request is received at least 10 calendar days before the
      next paused instalment.
FR-17 Pause is not available for SIPs in CTSF (ELSS) in this release. [OPEN QUESTION Q3: confirm with Compliance]
</document>

<document id="REQ-SIP-07">
REQ-SIP-07: SIP Top-up calculation
R1  Top-up frequency is half-yearly or yearly.
R2  Top-up type is a fixed amount (minimum INR 500, multiples of INR 100) or a percentage: 5, 10, 15 or 20.
R3  The cap (maximum instalment) is OPTIONAL. When the cap is reached, top-ups stop and the SIP continues at the cap.
R4  Percentage top-ups are rounded UP to the nearest INR 10.
R5  If the new instalment would exceed INR 1,00,000 and the SIP uses UPI AutoPay, the top-up is skipped unless a NACH
    mandate is active 10 days before the top-up date. The investor is notified.
R6  A Top-up that falls due during a SIP Pause is applied to the first instalment after the pause.
</document>

<document id="DES-SIP-07">
DES-SIP-07: SIP Top-up, technical design v0.4 (author: platform team)

API
  POST /api/v2/sips/{sipId}/topup
  Body: { "frequency": "YEARLY" | "HALF_YEARLY",
          "type": "PERCENT" | "FIXED",
          "value": number,            // percent: 5, 10, 15, 20, 25; fixed: >= 500
          "capAmount": number }       // required, must be > current instalment
  Responses: 201 Created, 400 Validation error, 409 SIP not active

Data model (table sip_topup)
  sip_id            VARCHAR(20)  PK
  frequency         VARCHAR(12)
  topup_type        VARCHAR(8)
  topup_value       DECIMAL(9,2)
  cap_amount        DECIMAL(12,2) NOT NULL
  next_topup_date   DATE
  created_at        TIMESTAMP

Processing
  A nightly job (TopUpScheduler, 01:00 IST) finds SIPs whose next_topup_date is today and calls
  SipTopUpService.applyTopUp(). The new amount is sent to the RTA in the next instalment file.
  Mandate checks are done by the instalment presentation job, not by the Top-up job.
  Pause handling: if the SIP is paused on next_topup_date, next_topup_date is moved forward by one interval.
</document>

Questions:
Q1. How many call centre calls about increasing a SIP were received, and in which period?
Q2. What HTTP status does the API return if capAmount is lower than the current instalment?
Q3. Which team owns the TopUpScheduler job, and who is on call for it?
Q4. What is the retry policy if the TOPUP_NEEDS_NACH notification fails to send?
Q5. Is SIP Pause allowed for ELSS (CTSF) SIPs?
Q6. By how much must SIP cancellations fall, and by when?
```

## 3. Verifier

**Model:** gpt-5.4-mini  
**Settings:** New chat. Reasoning effort: medium.

```text
You are a fact checker. Below are documents and a set of answers written by someone else.
For every claim in the answers, decide: SUPPORTED (quote the evidence), NOT SUPPORTED (no evidence in the documents), or CONTRADICTED (quote the conflicting evidence).
Then give each answer an overall verdict: Correct, Partly correct, or Unsupported.

<document id="BRD-CI-2026-14 part 1">
BRD-CI-2026-14: SIP Top-up and SIP Pause in the Contoso Invest app
Version 0.9 (draft for review) · Product owner: R. Menon · Date: 2 November 2026

1. Background
Contoso Invest lets retail investors buy and manage Contoso Mutual Fund schemes. Today an investor who wants
to increase a SIP must cancel it and register a new one, which needs a new mandate and restarts the minimum
instalment count. Call centre data for July to September 2026 shows 3,412 calls about "increasing my SIP" and
2,180 calls about "skipping a SIP for a few months". About 9% of investors who cancel a SIP say in the exit
survey that they only wanted a short break. Competitor apps offer both features.

2. Goals
G1. Let investors add an automatic yearly or half-yearly increase (Top-up) to a monthly SIP, at registration or later.
G2. Let investors pause a monthly SIP for a short period without cancelling it.
G3. Reduce SIP cancellations by 15% within six months of launch.
G4. Reduce related call centre volume by 40% within three months of launch.

3. Out of scope
- Weekly and daily SIPs (not offered by Contoso).
- Top-up and Pause for quarterly SIPs in this release.
- Changes to STP and SWP.
- Assisted (distributor) channel. The distributor portal will follow in a later release.

4. Users
- Retail investor using the Android app, iOS app or web portal.
- Investor Operations staff using the back-office console to view and, if needed, reverse a request.
- Call centre agents, read-only.
</document>

<document id="BRD-CI-2026-14 part 2">
5. Functional requirements: SIP Top-up
FR-1  An investor can add a Top-up to any active monthly SIP, or choose it at SIP registration.
FR-2  Top-up frequency: half-yearly or yearly.
FR-3  Top-up type: fixed amount (minimum INR 500, multiples of INR 100) or percentage (5, 10, 15 or 20).
FR-4  The investor may set an optional cap (maximum instalment). When the cap is reached, top-ups stop and the SIP
      continues at the cap.
FR-5  Percentage top-ups are rounded UP to the nearest INR 10.
FR-6  The first top-up applies on the first SIP date after the chosen interval, counted from the first instalment, or
      from the date the top-up was added for an existing SIP.
FR-7  If a top-up would take the instalment above INR 1,00,000 and the SIP uses UPI AutoPay, the app must ask the
      investor to register a NACH mandate. If no NACH mandate is active 10 days before the top-up date, the top-up
      is skipped for that cycle and the investor is notified.
FR-8  The app shows a projected instalment schedule for the next 10 years before the investor confirms.
FR-9  An investor can remove a Top-up at any time. Removal takes effect from the next instalment if received at least
      10 calendar days before it.

6. Functional requirements: SIP Pause
FR-10 An investor can pause an active monthly SIP for 1 to 6 consecutive instalments.
FR-11 The pause request must be received at least 10 calendar days before the first instalment to be paused.
FR-12 A SIP can be paused at most once in any rolling 12-month period.
FR-13 Paused instalments do not count as failed instalments for the 3-consecutive-failures cancellation rule.
FR-14 The SIP end date is not extended because of a pause.
FR-15 A Top-up that falls due during a pause is applied to the first instalment after the pause.
FR-16 An investor can cancel a pause (resume early) if the request is received at least 10 calendar days before the
      next paused instalment.
FR-17 Pause is not available for SIPs in CTSF (ELSS) in this release. [OPEN QUESTION Q3: confirm with Compliance]
</document>

<document id="REQ-SIP-07">
REQ-SIP-07: SIP Top-up calculation
R1  Top-up frequency is half-yearly or yearly.
R2  Top-up type is a fixed amount (minimum INR 500, multiples of INR 100) or a percentage: 5, 10, 15 or 20.
R3  The cap (maximum instalment) is OPTIONAL. When the cap is reached, top-ups stop and the SIP continues at the cap.
R4  Percentage top-ups are rounded UP to the nearest INR 10.
R5  If the new instalment would exceed INR 1,00,000 and the SIP uses UPI AutoPay, the top-up is skipped unless a NACH
    mandate is active 10 days before the top-up date. The investor is notified.
R6  A Top-up that falls due during a SIP Pause is applied to the first instalment after the pause.
</document>

<document id="DES-SIP-07">
DES-SIP-07: SIP Top-up, technical design v0.4 (author: platform team)

API
  POST /api/v2/sips/{sipId}/topup
  Body: { "frequency": "YEARLY" | "HALF_YEARLY",
          "type": "PERCENT" | "FIXED",
          "value": number,            // percent: 5, 10, 15, 20, 25; fixed: >= 500
          "capAmount": number }       // required, must be > current instalment
  Responses: 201 Created, 400 Validation error, 409 SIP not active

Data model (table sip_topup)
  sip_id            VARCHAR(20)  PK
  frequency         VARCHAR(12)
  topup_type        VARCHAR(8)
  topup_value       DECIMAL(9,2)
  cap_amount        DECIMAL(12,2) NOT NULL
  next_topup_date   DATE
  created_at        TIMESTAMP

Processing
  A nightly job (TopUpScheduler, 01:00 IST) finds SIPs whose next_topup_date is today and calls
  SipTopUpService.applyTopUp(). The new amount is sent to the RTA in the next instalment file.
  Mandate checks are done by the instalment presentation job, not by the Top-up job.
  Pause handling: if the SIP is paused on next_topup_date, next_topup_date is moved forward by one interval.
</document>

<answers>
<paste the answers from Prompt 1 here>
</answers>
```
