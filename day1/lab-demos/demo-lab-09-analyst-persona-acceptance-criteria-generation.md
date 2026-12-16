# Lab 9 demo prompts: Analyst persona: acceptance criteria generation

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

Full lab guide: `lab-guides/lab-09-analyst-persona-acceptance-criteria-generation.md`

## 1. Prompt 1: acceptance criteria

**Model:** gpt-5.4-mini, then gpt-4.1-mini  
**Settings:** New chat. Reasoning effort: medium, if your Chatbox version shows it. Do not set temperature. gpt-4.1-mini at temperature 0.

```text
You are a senior business analyst in a retail bank.

Rewrite the acceptance criteria for the user story below so that every
criterion is specific and testable.

Rules:
- Use Given / When / Then format.
- Cover the happy path, alternate paths and error conditions.
- Do not invent business rules. Where the story is vague, write the
  criterion using a placeholder such as [TO CONFIRM: maximum period] and
  add the question to the list below.

Output format:
1. Acceptance criteria (Given / When / Then), numbered AC1, AC2, ...
2. Assumptions (numbered)
3. Open questions for the product owner (numbered)

User story:
**Story:** As a retail customer, I want to download my account statement as a PDF, so that I can keep it for my records.

Acceptance criteria (as written by the product owner):

- The customer can choose a statement period.
- The PDF shows all transactions for the period.
- The download should be fast.
- Closed accounts are handled appropriately.
```

## 2. Prompt 2: product owner answers (same chat; fill in your answers)

**Model:** same as above  
**Settings:** Same chat.

```text
Here are the product owner's answers:
- <your answer 1>
- <your answer 2>
- <your answer 3>
Update the acceptance criteria. Remove the placeholders that are now answered.
List any questions that are still open.
```
