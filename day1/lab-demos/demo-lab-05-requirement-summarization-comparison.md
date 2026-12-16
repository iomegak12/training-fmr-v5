# Lab 5 demo prompts: Requirement summarization comparison

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

Full lab guide: `lab-guides/lab-05-requirement-summarization-comparison.md`

## 1. Prompt 1: business audience

**Model:** gpt-4.1-mini, then gpt-5.4-mini  
**Settings:** gpt-4.1-mini at temperature 0. New chat for each model.

```text
Summarise the requirement below for a business stakeholder in no more than
five bullet points. Use plain language and no technical terms. Do not add
anything that is not in the requirement.

Requirement:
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

## 2. Prompt 2: technical audience (same chat)

**Model:** same as above  
**Settings:** Same chat.

```text
Now summarise the same requirement for the development team as a numbered
list of rules a developer must implement. Keep every number and limit exactly
as stated. Then list anything in the requirement that is ambiguous.
```
