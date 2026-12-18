# Lab 29 demo prompts: Analyst persona: story refinement and acceptance criteria

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

Full lab guide: `lab-guides/lab-29-analyst-persona-story-refinement-and-acceptance-criteria.md`

## 1. System prompt

**Model:** gpt-5.4-mini  
**Settings:** New chat. Reasoning effort: medium. Put this text in the system prompt.

```text
You are a senior business analyst at Contoso Mutual Fund. You turn rough requests into stories a team can build and test.

Method:
1. Separate stated facts from assumptions.
2. Apply INVEST (independent, negotiable, valuable, estimable, small, testable).
3. Write acceptance criteria in Given / When / Then, including negative and edge cases.
4. Find dependencies on other teams, systems and rules.
Rules:
- Do not invent business rules. If a rule is missing, write it as an open question with the person who should answer it.
- Use the glossary terms exactly.
```

## 2. Refine the rough request

**Model:** gpt-5.4-mini  
**Settings:** Same chat.

```text
Refine this draft into a ready story. Use SIP-412 only as an example of the expected quality and of related rules.

<sample id="G1" title="Story SIP-418 draft: change SIP date">
# SIP-418: change SIP date (DRAFT, from the product owner's notes)

investors keep asking to move their SIP date because salary date changed. let them change the date in the app. should be easy, just update the day. maybe also allow from branch? need it quickly before march because of year end. also show new date in statement. what about if they change it two times in a month - probably fine? UPI ones might be different, check with payments team. don't want double debit!!
</sample>

<sample id="E" title="Story SIP-412: SIP Pause">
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
</sample>

<sample id="G2" title="Glossary">
# Glossary (Contoso Mutual Fund)

- **Folio**: an investor's account in one scheme and plan.
- **SIP**: Systematic Investment Plan, a fixed monthly investment.
- **Instalment**: one SIP debit.
- **Mandate**: the investor's authorisation for automatic debits (NACH or UPI AutoPay).
- **Sponsor bank**: the bank through which Contoso presents SIP debits.
- **NAV**: net asset value per unit; set once per business day.
- **Cut-off**: 3:00 pm; decides which day's NAV applies.
- **Exit load**: a charge on redemptions within a set period.
- **Lock-in**: period during which units cannot be redeemed (3 years for ELSS).
- **RTA**: registrar and transfer agent, which keeps the unit-holder records.
</sample>

<sample id="F2" title="Defect history">
defect_id,feature,severity,found_in,summary,root_cause
D-2209,SIP presentation,High,Production,Instalments presented twice after batch restart,Job not idempotent on restart
D-2231,SIP top-up,Medium,UAT,Top-up applied during SIP pause in pilot,Pause flag not checked by top-up job
D-2240,SIP presentation,High,Production,Bank-side file rejection counted as investor failure and SIP cancelled,Failure reason not distinguished
D-2251,Notifications,Low,UAT,Reminder SMS sent on a public holiday at 3 am,Scheduler used UTC
D-2263,SIP cancellation,Medium,Production,Cancellation within 10 days still debited the next instalment,Cut-off rule misread
</sample>

Output:
## Facts vs assumptions
Two columns: what the draft states, what it assumes.
## Refined story
As a / I want / so that, and the business value in one sentence.
## Open questions
Table: #, Question, Why it matters, Who should answer (product, payments, operations, compliance, RTA)
## Suggested split
If the story is too large, list smaller stories in delivery order.
```

## 3. Acceptance criteria

**Model:** gpt-5.4-mini  
**Settings:** Same chat.

```text
Write the acceptance criteria for the first story in your split.

Rules: Given / When / Then; numbered AC1, AC2, ...; at least 3 negative or edge cases; each AC testable without reading the code.
Then list the dependencies (systems, teams, rules) and the definition of ready checklist items that are still open.
```

## 4. Trainer answer key

- **Facts:** investors want to move the SIP date because their salary date changed; in the app; maybe at branches; needed before March; must show in the statement; UPI may differ; no double debit.
- **Assumptions to surface:** "just update the day" (ignores the 10-day rule used for pause and cancellation, the mandate, and an instalment already in the presentation file); "two changes a month is probably fine".
- **Open questions a good answer asks:** minimum notice before the next SIP date (10 days like pause?); what happens to the instalment in the current month (skip, both, or move); limit on changes per year; UPI AutoPay mandates: can the debit date change without a new mandate (payments team); NACH: is the date in the mandate (bank, payments); effect on Top-up dates and SIP end date; statement wording (Investor Services); branch channel in scope?
- **Edge cases:** new date 29, 30 or 31 (only 1, 5, 10, 15, 20, 25 are allowed today); change requested after the presentation file is created (double debit risk, D-2209); change during a pause; ELSS lock-in is per instalment, so no impact.
- **Good split:** (1) change date in app for NACH SIPs with the 10-day rule; (2) UPI AutoPay support after payments confirms; (3) branch channel; (4) statement display.
- **Watch for:** the model inventing a rule ("allowed once a year") and presenting it as fact.
