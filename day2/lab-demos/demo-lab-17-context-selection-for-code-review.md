# Lab 17 demo prompts: Context selection: curated vs bare context for a code review

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

## 1. Context planner

**Model:** gpt-5.4-mini  
**Settings:** New chat. Reasoning effort: low. Do not set temperature.

```text
You are helping me plan the context for an AI-assisted code review.

Task: review a pull request that changes how the SIP Top-up amount is calculated in SipTopUpService.java.
Budget: about 6,000 tokens of context in total (excluding your instructions and the answer).

Candidate items:
**Task:** review a pull request that changes how the SIP Top-up amount is calculated in `SipTopUpService.java`. Your context budget for the review prompt is about 6,000 tokens.

| # | Candidate context item | Approx. tokens |
|

For each item, classify it as Must, Should, Could or Exclude, with a one-line reason.
Then propose the final selection, its total token count, and the ORDER in which you would place the items in the prompt, with a reason for the order.
Finally, list one item that is missing from the candidates and would improve the review.
```

## 2. Bare context

**Model:** gpt-5.4-mini  
**Settings:** New chat. Reasoning effort: medium.

```text
Review this code for bugs.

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
```

## 3. Curated, labelled context

**Model:** gpt-5.4-mini  
**Settings:** New chat. Reasoning effort: medium.

```text
You are a senior Java reviewer for a mutual fund investor platform. Review the code against the business requirement, the team standard and the product owner's clarification below.

<requirement id="REQ-SIP-07">
REQ-SIP-07: SIP Top-up calculation
R1  Top-up frequency is half-yearly or yearly.
R2  Top-up type is a fixed amount (minimum INR 500, multiples of INR 100) or a percentage: 5, 10, 15 or 20.
R3  The cap (maximum instalment) is OPTIONAL. When the cap is reached, top-ups stop and the SIP continues at the cap.
R4  Percentage top-ups are rounded UP to the nearest INR 10.
R5  If the new instalment would exceed INR 1,00,000 and the SIP uses UPI AutoPay, the top-up is skipped unless a NACH
    mandate is active 10 days before the top-up date. The investor is notified.
R6  A Top-up that falls due during a SIP Pause is applied to the first instalment after the pause.
</requirement>

<team_standard id="JAVA-STD-4.3">
Money and rounding (team Java standard, section 4.3)
- Always use BigDecimal for money. Never double or float.
- Rounding must follow the business rule written in the requirement. Never choose a RoundingMode yourself.
- Every rounding call must have a unit test at the boundary (for example 6,655 and 6,651).
- A null amount is a bug: validate at the service boundary and fail with a clear message.
</team_standard>

<clarification source="product owner">
Slack, #sip-topup, 28 Oct 2026, R. Menon (product owner):
"Reminder for everyone: percentage top-ups always round UP to the next INR 10, never down and never to nearest.
6,655 becomes 6,660 and 6,651 also becomes 6,660. Finance signed this off because investors must never invest
less than the percentage they chose." 
</clarification>

<code file="SipTopUpService.java" status="after the pull request">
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
</code>

Task (restated): find every place where the code does not implement REQ-SIP-07 correctly, then any other defects.
Rules:
- For each finding, quote the code line and the requirement line it violates.
- If the code depends on something not shown (for example the validator or the instalment job), say "Cannot verify" instead of guessing.
Output: a Markdown table with columns #, Requirement, Code quote, Problem, Severity (High/Medium/Low), Suggested fix. Then a short "Cannot verify" list.
```
