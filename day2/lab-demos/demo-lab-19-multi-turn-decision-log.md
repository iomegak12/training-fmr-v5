# Lab 19 demo prompts: Multi-turn context: decision log and clean restart

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

## 0. Conversation script (send one message at a time)

**Model:** gpt-4.1-mini  
**Settings:** New chat. Temperature 0. Send each message separately and wait for the reply.

```text
Message 1:
We are designing the "SIP Pause" feature for the Contoso Invest app. Investors should be able to pause a monthly SIP for 1 to 3 instalments. Suggest the main screens.

Message 2:
Change of plan: the business wants 1 to 6 instalments, not 1 to 3. Also, the pause request must reach us at least 7 days before the first paused instalment.

Message 3:
Legal says the notice period must be 10 calendar days, not 7. Keep everything else.

Message 4:
We will not support pausing quarterly SIPs at all. Only monthly.

Message 5:
What happens to a SIP Top-up that falls due during a pause? The business decided: apply it to the first instalment after the pause.

Message 6:
How many times can an investor pause? Operations proposes twice a year, but risk wants once in any rolling 12 months. Risk wins.

Message 7:
One more: the SIP end date should NOT be extended because of a pause.

Message 8:
Unrelated question: what is a good colour palette for the confirmation screen?

Message 9:
Now write the acceptance criteria for SIP Pause in Given/When/Then format.
```

## 1. Decision log (same chat, after message 9)

**Model:** gpt-4.1-mini  
**Settings:** Same chat. Temperature 0.

```text
Stop. Before we continue, write a decision log for the SIP Pause feature from this whole conversation.

Format: a Markdown table with columns: ID, Decision topic, CURRENT value, Superseded values (if any), Turn where it was last changed.
Rules:
- Only include decisions, not suggestions you made.
- Where a later message changed an earlier decision, the CURRENT value must be the latest one.
- Exclude topics unrelated to the SIP Pause business rules.
After the table, list any topic where you are unsure what the current decision is.
```

## 2. Clean restart with the decision log only

**Model:** gpt-5.4-mini  
**Settings:** NEW chat. Reasoning effort: low.

```text
You are a business analyst for the Contoso Invest app.

Here is the agreed decision log for the SIP Pause feature. It is the only source of truth.

<paste the decision log table from Prompt 1 here>

Write acceptance criteria for SIP Pause in Given/When/Then format.
- One scenario per rule, plus at least two negative scenarios.
- Use the exact values from the decision log.
- Do not add rules that are not in the log. If something is needed but missing, list it under "Questions for the product owner".
```
