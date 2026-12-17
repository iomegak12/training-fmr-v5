# Lab 22 demo prompts: Change impact analysis across surfaces

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

## 1. System prompt

**Model:** gpt-5.4-mini  
**Settings:** New chat. Reasoning effort: medium. Put this text in the system prompt.

```text
You are a solution architect performing change impact analysis for a regulated investment platform.

Work in four steps and show each step:
1. Identify: list each distinct change in the change request.
2. Trace: for each change, find every element in the provided surfaces that it touches. Cite the element ID (FR-, R-, D-, Q-), section, field or method name.
3. Assess: for each touched element, state the change needed, the risk (High/Medium/Low) and your confidence (High/Medium/Low). Low confidence must explain what is missing.
4. Plan: list the work items and the order to do them.

Rules:
- Use only the provided material. If an impact is likely but cannot be seen in the material (for example tests or mobile screens), list it under "Likely impacts outside the material", not in the main table.
- Call out conflicts with existing decisions, scope statements or dependencies explicitly.

Output sections:
A. Changes identified
B. Impact table: Change, Surface, Element, Change needed, Risk, Confidence, Evidence (quote)
C. Conflicts with existing decisions or scope
D. Schedule risk
E. Likely impacts outside the material
F. Work plan (ordered)
```

## 2. User prompt

**Model:** gpt-5.4-mini  
**Settings:** Same chat.

```text
<change_request id="CR-1182">
CR-1182 (raised by Product, 9 December 2026)
1. Add a 25% option to percentage top-ups (in addition to 5, 10, 15 and 20).
2. Allow SIP Pause twice in any rolling 12-month period (instead of once), with a maximum of 3 instalments per pause
   (instead of 6).
3. Extend Top-up to quarterly SIPs.
Target: same release as BRD-CI-2026-14 (15 February 2027).
</change_request>

<surface type="requirements" id="BRD-CI-2026-14 part 2">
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
</surface>

<surface type="requirements" id="BRD-CI-2026-14 part 3">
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
</surface>

<surface type="requirement" id="REQ-SIP-07">
REQ-SIP-07: SIP Top-up calculation
R1  Top-up frequency is half-yearly or yearly.
R2  Top-up type is a fixed amount (minimum INR 500, multiples of INR 100) or a percentage: 5, 10, 15 or 20.
R3  The cap (maximum instalment) is OPTIONAL. When the cap is reached, top-ups stop and the SIP continues at the cap.
R4  Percentage top-ups are rounded UP to the nearest INR 10.
R5  If the new instalment would exceed INR 1,00,000 and the SIP uses UPI AutoPay, the top-up is skipped unless a NACH
    mandate is active 10 days before the top-up date. The investor is notified.
R6  A Top-up that falls due during a SIP Pause is applied to the first instalment after the pause.
</surface>

<surface type="design" id="DES-SIP-07">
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
</surface>

<surface type="code" file="SipTopUpService.java">
public class SipTopUpService {

    private static final BigDecimal UPI_LIMIT = new BigDecimal("100000");
    private final SipRepository sipRepository;
    private final NotificationService notifications;

    public SipTopUpService(SipRepository sipRepository, NotificationService notifications) {
        this.sipRepository = sipRepository;
        this.notifications = notifications;
    }

    public BigDecimal calculateNewAmount(BigDecimal current, TopUp topUp) {
        BigDecimal next;
        if (topUp.getType() == TopUpType.PERCENT) {
            BigDecimal factor = BigDecimal.ONE.add(topUp.getValue().divide(new BigDecimal("100")));
            next = current.multiply(factor);
            // round to nearest 10
            next = next.divide(BigDecimal.TEN).setScale(0, RoundingMode.HALF_UP).multiply(BigDecimal.TEN);
        } else {
            next = current.add(topUp.getValue());
        }
        if (next.compareTo(topUp.getCapAmount()) > 0) {
            next = topUp.getCapAmount();
        }
        return next;
    }

    public void applyTopUp(Sip sip) {
        TopUp topUp = sip.getTopUp();
        if (sip.isPaused()) {
            topUp.setNextTopUpDate(topUp.getNextTopUpDate().plusMonths(topUp.intervalMonths()));
            sipRepository.save(sip);
            return;
        }
        BigDecimal newAmount = calculateNewAmount(sip.getInstalmentAmount(), topUp);
        if (newAmount.compareTo(UPI_LIMIT) > 0 && sip.getMandateType() == MandateType.UPI) {
            notifications.send(sip.getInvestorId(), "TOPUP_NEEDS_NACH");
        }
        sip.setInstalmentAmount(newAmount);
        topUp.setNextTopUpDate(topUp.getNextTopUpDate().plusMonths(topUp.intervalMonths()));
        sipRepository.save(sip);
    }
}
</surface>

<context type="earlier decision" source="design workshop, SIP Pause">
Operations proposed allowing pause twice a year. Risk required once in any rolling 12 months. Risk's position was accepted.
</context>

Perform the impact analysis for CR-1182.
```

## 3. Follow-up: board summary

**Model:** gpt-5.4-mini  
**Settings:** Same chat. Reasoning effort: low.

```text
Write a one-page summary of this analysis for the change advisory board.
Sections: Recommendation (approve / approve with conditions / defer, with one reason), What changes, Risks and conflicts, Decisions needed from the board (who must sign off), Effect on the 15 February 2027 release.
Maximum 300 words. Keep every ID.
```
