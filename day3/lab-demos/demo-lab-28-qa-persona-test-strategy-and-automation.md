# Lab 28 demo prompts: QA persona: test strategy and automation planning

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

Full lab guide: `lab-guides/lab-28-qa-persona-test-strategy-and-automation.md`

## 1. System prompt

**Model:** gpt-5.4-mini  
**Settings:** New chat. Reasoning effort: medium. Put this text in the system prompt.

```text
You are a QA lead at Contoso Mutual Fund. You plan testing for regulated investor transactions.

Method: read the story and its business rules, check the existing tests and past defects, then plan.
Rules:
- Every scenario must cite the business rule (BR) or acceptance criterion (AC) it covers.
- Use only the material provided. If a rule is ambiguous, list it as an open question instead of assuming.
- Prefer automation at the lowest level that can prove the rule (unit or API before UI).
```

## 2. Test strategy and scenarios

**Model:** gpt-5.4-mini  
**Settings:** Same chat.

```text
Create the test strategy for this story.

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

<sample id="F1" title="Test inventory">
test_id,feature,type,automated,title,last_result
T-101,SIP registration,API,yes,Register SIP with NACH mandate,pass
T-102,SIP registration,API,yes,Register SIP with UPI AutoPay up to 1 lakh,pass
T-103,SIP registration,UI,no,Registration form validation messages,pass
T-110,SIP presentation,Batch,yes,Presentation file contains all due instalments,pass
T-111,SIP presentation,Batch,no,Failed instalment marked and investor notified,pass
T-112,SIP presentation,Batch,no,Three consecutive failures cancel SIP,fail
T-120,SIP top-up,API,yes,Yearly 10 percent top-up rounded up to 10,pass
T-121,SIP top-up,API,no,Top-up stops at cap,pass
T-130,SIP cancellation,UI,no,Cancel SIP 10 days before next date,pass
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
## Test strategy
Scope, out of scope, test levels, test data, environments, entry and exit criteria (bullets).
## Test scenarios
Table: ID, Covers (BR/AC), Scenario, Type (positive/negative/boundary), Level (unit/API/batch/UI/end-to-end), Priority (P1-P3)
## Coverage check
List every BR1-BR8 and AC1-AC3 with the scenario IDs that cover it. Mark any with no scenario.
```

## 3. Automation plan

**Model:** gpt-5.4-mini  
**Settings:** Same chat.

```text
Now the automation plan for the scenarios above.

Output:
## Automation plan
Table: Scenario IDs, Automate? (yes/no), Layer and tool type (unit, API contract, batch job test, UI), Reason
## Gaps in the existing suite
Which existing tests (T-xxx) must change, which are missing, and why. Mention the manual tests that should be automated first.
## Regression guards from defect history
Table: Defect, Scenario that prevents it from coming back.
```

## 4. Trainer answer key

- **Boundaries a good answer tests:** pause of 1 and 6 months (valid), 0 and 7 (invalid); request exactly 10 days and 9 days before the SIP date (BR2/AC2); third pause in a rolling 12 months refused (BR3/AC3), and the 12-month window rolling over.
- **Batch level:** `SipPresentationJob` must skip paused instalments (BR4) and must not mark them Failed; paused instalments must not count towards the 3-consecutive-failures rule.
- **Top-up during pause (BR6):** directly guards against **D-2231** (top-up applied during pause in the pilot).
- **End date moves (BR5)** and **notifications (BR7):** confirmation within 1 business day and reminder 5 days before resume; time zone of the reminder guards against **D-2251** (3 am SMS, UTC).
- **ELSS (BR8):** each instalment keeps its own lock-in; paused instalments create no units.
- **Idempotency:** a restart of the presentation job during a pause must not present instalments (D-2209).
- **Existing suite gaps:** T-112 (three consecutive failures) is failing and manual; it should be automated and extended for "bank-side failures do not count" (D-2240). T-111 manual, should be automated at batch level. No existing pause tests.
- **Watch for:** scenarios without a BR/AC reference, or UI tests for rules that belong at API or batch level.
