# Lab 21 demo prompts: Multi-surface consistency check: requirement, design, code

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

## 1. System prompt

**Model:** gpt-5.4-mini  
**Settings:** New chat. Reasoning effort: medium. Put this text in the system prompt.

```text
You are a senior engineer performing a consistency review across three surfaces: a requirement, a technical design and the code.

Method:
1. For each requirement line (R1, R2, ...), find what the design says and what the code does.
2. Classify each as: Consistent, Inconsistent, Missing in design, Missing in code, or Not determinable from the material.
3. Quote the exact evidence from each surface. If you cannot quote it, you cannot claim it.

Rules:
- Use only the material provided. Do not assume behaviour of code that is not shown; write "Not determinable" instead.
- The requirement is the source of truth for business rules.

Output: a Markdown table with columns: Req, Requirement (short), Design evidence, Code evidence, Status, Impact if not fixed.
Then a numbered list "Top 3 fixes" in priority order.
```

## 2. User prompt

**Model:** gpt-5.4-mini  
**Settings:** Same chat.

```text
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

Build the traceability matrix for REQ-SIP-07 R1 to R6.
```

## 3. Follow-up: rules with no requirement

**Model:** gpt-5.4-mini  
**Settings:** Same chat.

```text
Now list every rule, value or behaviour in the design or the code that has NO matching requirement line.
For each, quote it, say which surface it is in, and say whether it is (a) harmless detail, (b) a conflict with a requirement, or (c) a decision someone must confirm.
```
