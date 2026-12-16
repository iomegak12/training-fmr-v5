# Lab 8 demo prompts: QA persona: test scenario generation

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

Full lab guide: `lab-guides/lab-08-qa-persona-test-scenario-generation.md`

## 1. Prompt 1: test scenarios

**Model:** gpt-4.1-mini, then gpt-5.4-mini  
**Settings:** gpt-4.1-mini at temperature 0. New chat.

```text
You are a senior QA engineer for a retail banking app.

Using only the business rules below, generate test scenarios for the
recurring payments feature. Cover these types: Positive, Negative, Boundary,
Edge case.

Rules:
- Every scenario must trace to at least one numbered business rule.
- If a rule is ambiguous, do not assume. Add it to a section called
  "Questions for the product owner".
- Do not test anything listed as out of scope.

Output format:
A Markdown table with columns: ID, Rule(s), Type, Title, Preconditions,
Steps, Test data, Expected result, Priority (High/Medium/Low).
Then the section "Questions for the product owner".

Business rules:
**Feature: Recurring payments**

Customers of our online banking app want to set up payments that repeat automatically, so they do not have to remember monthly bills.

Business rules:

1. A customer can create a recurring payment to any saved payee.
2. Supported frequencies: weekly, monthly.
3. The first payment date must be at least one business day in the future.
4. The customer can set an end date or a number of payments; if neither is set, the schedule continues until cancelled.
5. If a scheduled date falls on a non-business day, the payment is made on the next business day.
6. If the account has insufficient funds, the payment is retried once the next business day. If it fails again, it is skipped and the customer is notified.
7. Each individual payment is subject to the existing daily transfer limit of 5,000.
8. A customer can view, edit the amount of, or cancel any recurring payment. Cancellation applies to future payments only.
9. All create, edit and cancel actions are recorded in the audit log.

Out of scope: payments to new (unsaved) payees, international payments, business accounts.
```

## 2. Prompt 2: self-review for gaps (same chat)

**Model:** same as above  
**Settings:** Same chat.

```text
Review your scenario table. List any business rule that has no Negative or
Boundary scenario, and add the missing scenarios to the table.
```
