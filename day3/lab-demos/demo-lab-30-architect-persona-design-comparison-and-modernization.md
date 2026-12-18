# Lab 30 demo prompts: Architect persona: design comparison and modernization recommendations

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

Full lab guide: `lab-guides/lab-30-architect-persona-design-comparison-and-modernization.md`

## 1. System prompt

**Model:** gpt-5.4-mini  
**Settings:** New chat. Reasoning effort: high. Put this text in the system prompt.

```text
You are a solution architect at Contoso Mutual Fund.

Method:
1. Understand the current systems and their constraints.
2. Compare options against EVERY non-functional requirement and architecture decision record provided, one row each.
3. Recommend, with conditions and what would change your mind.
Rules:
- Use only the material provided. Mark anything you infer as "Inference".
- Say which option is better for each criterion, or "Equal" or "Unknown".
```

## 2. Design comparison

**Model:** gpt-5.4-mini  
**Settings:** Same chat.

```text
Compare the two design options for redemption payout notifications.

<sample id="I1" title="Design options: payout notifications">
# Design options: redemption payout notifications

Today investors get no message when their redemption is paid. Complaints about "where is my money" are the second-largest complaint category. Two options were proposed.

## Option A: extend the mainframe batch
- Add a step to MFRED01 that writes a NOTIFY.DAILY file after the payout file is sent at 02:00.
- A new scheduled job on the Notification hub picks up the file at 06:00 and sends email and SMS.
- Effort: 10 weeks (mainframe change queue is 6 weeks). Run cost: low.
- Risks: notifications arrive 4 to 6 hours after payout; MFRED01 change adds to a fragile code base; restart of the 06:00 job may resend messages.

## Option B: event-driven notification service
- A small new service (PAYEVT) reads the bank's payout acknowledgement file as soon as it arrives (usually 02:20) and publishes a PayoutCompleted event per redemption to the event bus.
- The Notification hub subscribes and sends email and SMS. Idempotency key: payout_id.
- Effort: 7 weeks. Run cost: INR 2.2 lakh a year (event bus already exists).
- Risks: first production use of the event bus by Core Ops; needs an operational runbook; the acknowledgement file format is owned by Coastal Bank.
</sample>

<sample id="I2" title="NFRs">
# Non-functional requirements: redemption payout notifications

- NFR1 Investors are notified within 15 minutes of the payout file being accepted by the bank.
- NFR2 No duplicate notifications for the same payout, even when a job is restarted.
- NFR3 Peak load: 40,000 redemptions on the last business day of March.
- NFR4 Notifications must not contain full bank account numbers or PAN (last 4 digits only).
- NFR5 Every notification is traceable to a payout record for 8 years (audit).
- NFR6 The solution must not increase the change lead time of the mainframe batch (MFRED01).
- NFR7 Run cost under INR 3 lakh a year.
</sample>

<sample id="I3" title="ADR-012">
# ADR-012: Use the managed event bus for cross-domain events

Status: Accepted (March 2026)

Context: point-to-point file transfers between domains cause late data and duplicate processing.
Decision: new cross-domain integrations publish domain events to the managed event bus. Events carry an idempotency key. Consumers must be idempotent.
Consequences: teams need event schema reviews; the Platform team runs the bus; mainframe systems integrate through a file-to-event adapter rather than direct publishing.
</sample>

<sample id="H1" title="System inventory">
{
  "as_of": "2026-11-30",
  "note": "Fictional system inventory for training.",
  "systems": [
    {"id": "MFRED01", "name": "Redemption batch", "tech": "COBOL on mainframe, nightly JCL", "owner": "Core Ops IT",
     "does": "Prices redemptions at the day's NAV, computes exit load, creates payout file for the bank at 02:00",
     "interfaces": ["reads RTA transaction file", "writes PAYOUT.DAILY file to Coastal Bank SFTP", "writes STMT.EXTRACT for statements"],
     "pain_points": ["Exit load logic duplicated in ExitLoadCalculator (Java)", "Change lead time 6 to 8 weeks", "Only 2 engineers know the code"]},
    {"id": "REDSVC", "name": "Redemption service", "tech": "Java 8, Spring Boot 2.5, PostgreSQL", "owner": "Digital Channels",
     "does": "Takes online redemption requests from app and website, validates, forwards to RTA", "interfaces": ["REST API", "RTA SFTP"]},
    {"id": "NOTIFY", "name": "Notification hub", "tech": "Node.js, managed queue", "owner": "Digital Channels",
     "does": "Sends email and SMS", "interfaces": ["consumes events from the queue", "email and SMS providers"]},
    {"id": "STMT", "name": "Statement service", "tech": "Java 11", "owner": "Investor Services IT",
     "does": "Monthly account statements", "interfaces": ["reads STMT.EXTRACT", "uses ExitLoadCalculator.calcForStatement"]},
    {"id": "EVTBUS", "name": "Event bus", "tech": "Managed Kafka", "owner": "Platform", "does": "Company-wide event streaming, launched 2026", "interfaces": ["topics per domain"]}
  ]
}
</sample>

Output:
## Comparison
Table: Criterion (NFR1-NFR7, ADR-012 fit, effort, run cost, delivery risk, operational risk), Option A, Option B, Better
## Recommendation
Decision, three reasons, conditions for success, and what would change the decision.
```

## 3. Modernization recommendations

**Model:** gpt-5.4-mini  
**Settings:** Same chat.

```text
Now look at the legacy batch and the duplicated logic.

<sample id="H2" title="MFRED01 overview">
# MFRED01 redemption batch: overview for modernization

MFRED01 runs nightly at 01:00. Steps:
1. READRTA: reads the RTA transaction file (fixed-width, 220 bytes per record).
2. PRICE: applies the NAV of the applicable date (cut-off 3:00 pm) to each redemption.
3. EXITLD: computes exit load per lot, FIFO. Includes the CBAF 10% free-units rule (added 2021).
4. PAYOUT: writes PAYOUT.DAILY for Coastal Bank (sent by SFTP at 02:00).
5. STMTX: writes STMT.EXTRACT for the statement service.

Facts:
- 38,000 lines of COBOL, 14 copybooks. Last major change: 2021.
- Average 6 production incidents a year, mostly file-format issues with the bank.
- The Java ExitLoadCalculator was copied from EXITLD in 2019 and does not include the 10% free-units rule.
- Business wants: faster payouts for CSDF (same day), notifications (see design options), and fewer incidents.
</sample>

<sample id="C" title="ExitLoadCalculator.java">
package com.contoso.mf.redemption;

// Legacy helper copied from the 2019 batch module. Used by the statement service and by RedemptionService v0.
public class ExitLoadCalculator {

    public static double calc(String scheme, double value, int days) {
        if (scheme.equals("CBEF") && days < 365) return value * 0.01;
        if (scheme.equals("CSDF") && days < 30) return value * 0.0025;
        if (scheme.equals("CBAF") && days < 365) return value * 0.01;   // 10% free units rule not implemented
        if (scheme.equals("CTSF")) return 0;
        return 0;
    }

    public static double calcForStatement(String scheme, double value, int days) {
        if (scheme.equals("CBEF") && days < 365) return value * 0.01;
        if (scheme.equals("CSDF") && days < 30) return value * 0.0025;
        if (scheme.equals("CBAF") && days < 365) return value * 0.01;
        if (scheme.equals("CTSF")) return 0;
        return 0;
    }
}
</sample>

Output:
## Modernization options for MFRED01
Table: Option (retain, rehost, refactor step by step with a strangler approach, rewrite), Benefits, Risks, Fit with the business goals
## Recommended roadmap
Table: Phase, Scope, Business value, Risk, Dependency. Start with the first safe step.
## The duplicated exit load logic
What to do with EXITLD and ExitLoadCalculator, and in what order.
```

## 4. Trainer answer key

- **NFR1 (15 minutes):** Option B meets it (acknowledgement at about 02:20, event immediately); Option A does not (06:00 job, 4 to 6 hours late). This criterion alone usually decides.
- **NFR2 (no duplicates):** B has an idempotency key (payout_id); A states a resend risk on restart. B better.
- **NFR3 (40,000 at peak):** both plausible; B depends on the event bus capacity (Unknown or Inference).
- **NFR4 (masking):** neither option states it; must be a condition for both.
- **NFR5 (8-year audit):** neither states it; B's events can carry the payout_id link (Inference).
- **NFR6 (no MFRED01 lead time increase):** A changes MFRED01, so it violates NFR6; B reads the bank acknowledgement file and does not touch MFRED01.
- **NFR7 (cost < INR 3 lakh):** B at INR 2.2 lakh meets it; A low.
- **ADR-012:** B follows it; note the ADR says mainframe systems integrate through a file-to-event adapter, which is what PAYEVT is.
- **Recommendation:** B, with conditions: operational runbook, contract test for the bank acknowledgement format (owned by Coastal Bank; compare incident INC-2611-05), masking, audit retention.
- **Modernization:** retain MFRED01 short-term; strangler approach starting with the edges (notifications, then exit load as a shared, tested service); do **not** rewrite 38,000 lines at once with 2 experts. Exit load: write characterisation tests from EXITLD, build one tested policy service including the CBAF 10% rule, switch STMT first (low risk), then the Java redemption service, and retire `ExitLoadCalculator`.
