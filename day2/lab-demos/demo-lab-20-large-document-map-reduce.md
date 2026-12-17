# Lab 20 demo prompts: Large documents: map-reduce over a requirements document

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

## 1. Map system prompt (use for all three parts)

**Model:** gpt-5.4-mini  
**Settings:** New chat per part. Reasoning effort: low. Put this text in the system prompt.

```text
You extract facts from ONE PART of a business requirements document. Other parts are processed separately, so do not assume anything about them.

Extract into exactly these sections. Keep every ID (FR-, NFR-, D-, Q-, G-, R-) and every number exactly as written. Write "None in this part" for an empty section.
1. Goals and success measures
2. Scope and out-of-scope items
3. Requirements (ID: one-line summary)
4. Numbers, limits and dates (value: meaning, with the requirement ID)
5. Dependencies (ID: what, who, lead time)
6. Open questions (ID: question, proposed answer if any)
7. Risks you can see in THIS part only (one line each, with the IDs involved)

Do not summarise in prose. Do not add facts that are not in the text.
```

## 2a. Map user prompt: Part 1

**Model:** gpt-5.4-mini  
**Settings:** New chat, Map system prompt.

```text
Document part 1 of 3:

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
```

## 2b. Map user prompt: Part 2

**Model:** gpt-5.4-mini  
**Settings:** New chat, Map system prompt.

```text
Document part 2 of 3:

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
```

## 2c. Map user prompt: Part 3

**Model:** gpt-5.4-mini  
**Settings:** New chat, Map system prompt.

```text
Document part 3 of 3:

7. Non-functional requirements
NFR-1 Top-up and Pause screens must load in under 2 seconds at the 95th percentile on a 4G connection.
NFR-2 All requests must be confirmed by email and SMS within 1 business day (as per CMF-OPS-SYS section 7).
NFR-3 Every request and change must be written to the audit log with user, channel, timestamp and before/after values.
NFR-4 The projected schedule (FR-8) must be calculated by the server, not the app, so that all channels show the same
      numbers.
NFR-5 Accessibility: WCAG 2.2 AA for all new screens.

8. Reporting
R-1  Daily report for Investor Operations: new Top-ups, removed Top-ups, new Pauses, early resumes.
R-2  Monthly report for Product: SIP cancellation rate before and after launch (for goal G3).

9. Dependencies
D-1  Mandate service must expose the active mandate type and limit for a SIP (needed for FR-7).
D-2  Registrar (RTA) file format must carry a "paused" flag, so that paused instalments are not presented to the bank.
     The RTA has said this needs 6 weeks of development and testing on their side.
D-3  Notification service templates for six new messages.

10. Open questions
Q1  Should fixed-amount top-ups also be rounded? (Proposed: no, they are already multiples of INR 100.)
Q2  Can an investor have a Top-up and a Pause request in the same month? (Proposed: yes.)
Q3  Is Pause allowed for ELSS (CTSF) SIPs? Each instalment has its own lock-in, so Compliance must confirm.
Q4  What happens to a Pause if the SIP is cancelled during the pause? (Proposed: the pause ends with the SIP.)

11. Release plan
Target release: 15 February 2027. Top-up and Pause ship together. Beta for 2% of investors from 1 February 2027.
```

## 3. Reduce prompt

**Model:** gpt-5.4-mini  
**Settings:** New chat. Reasoning effort: medium.

```text
You are a delivery lead. Below are structured extracts from the three parts of BRD-CI-2026-14 (SIP Top-up and SIP Pause). Each extract was produced independently.

<extract part="1">
<paste the output of 2a here>
</extract>

<extract part="2">
<paste the output of 2b here>
</extract>

<extract part="3">
<paste the output of 2c here>
</extract>

Question: Is the target release date of 15 February 2027 (beta from 1 February 2027) realistic? What must be resolved first?

Answer format:
1. Verdict in one sentence (Realistic / At risk / Not realistic) with the main reason.
2. Blocking items: a table with ID, Issue, Why it blocks, Owner (if known), Needed by date.
3. Cross-part connections: risks that only appear when you combine parts (name the IDs from different parts).
4. Recommendations: at most five, in priority order.
Use only facts from the extracts, and cite the IDs. Where you infer, say "Inference:".
```

## 4. Optional: query-focused map (Part 3)

**Model:** gpt-5.4-mini  
**Settings:** New chat. Reasoning effort: low.

```text
From the document part below, extract ONLY the facts that help answer this question:
"Is the 15 February 2027 release date realistic, and what must be resolved first?"

Return at most 8 bullets, each with the ID it comes from. If nothing in this part is relevant, reply "Nothing relevant".

Document part 3 of 3:

7. Non-functional requirements
NFR-1 Top-up and Pause screens must load in under 2 seconds at the 95th percentile on a 4G connection.
NFR-2 All requests must be confirmed by email and SMS within 1 business day (as per CMF-OPS-SYS section 7).
NFR-3 Every request and change must be written to the audit log with user, channel, timestamp and before/after values.
NFR-4 The projected schedule (FR-8) must be calculated by the server, not the app, so that all channels show the same
      numbers.
NFR-5 Accessibility: WCAG 2.2 AA for all new screens.

8. Reporting
R-1  Daily report for Investor Operations: new Top-ups, removed Top-ups, new Pauses, early resumes.
R-2  Monthly report for Product: SIP cancellation rate before and after launch (for goal G3).

9. Dependencies
D-1  Mandate service must expose the active mandate type and limit for a SIP (needed for FR-7).
D-2  Registrar (RTA) file format must carry a "paused" flag, so that paused instalments are not presented to the bank.
     The RTA has said this needs 6 weeks of development and testing on their side.
D-3  Notification service templates for six new messages.

10. Open questions
Q1  Should fixed-amount top-ups also be rounded? (Proposed: no, they are already multiples of INR 100.)
Q2  Can an investor have a Top-up and a Pause request in the same month? (Proposed: yes.)
Q3  Is Pause allowed for ELSS (CTSF) SIPs? Each instalment has its own lock-in, so Compliance must confirm.
Q4  What happens to a Pause if the SIP is cancelled during the pause? (Proposed: the pause ends with the SIP.)

11. Release plan
Target release: 15 February 2027. Top-up and Pause ship together. Beta for 2% of investors from 1 February 2027.
```
