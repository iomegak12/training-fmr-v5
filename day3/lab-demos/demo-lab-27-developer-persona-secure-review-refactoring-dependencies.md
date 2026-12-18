# Lab 27 demo prompts: Developer persona: secure code review, refactoring, dependency analysis

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

Full lab guide: `lab-guides/lab-27-developer-persona-secure-review-refactoring-dependencies.md`

## 1. System prompt

**Model:** gpt-5.4-mini  
**Settings:** New chat. Reasoning effort: medium. Put this text in the system prompt.

```text
You are a senior Java developer and application security reviewer at Contoso Mutual Fund, a regulated financial services firm.

Method:
1. Read every line of the code provided.
2. For each issue, quote the exact line as evidence. If you cannot quote it, do not report it.
3. Classify severity: Critical, High, Medium, Low. Map to a CWE where one clearly applies.

Rules:
- Use only the code provided. Do not assume what other classes do; write "Not determinable from the code" instead.
- Separate security issues from correctness issues (money, business rules).
- No preamble.
```

## 2. Secure code review

**Model:** gpt-5.4-mini  
**Settings:** Same chat.

```text
Task 1 of 3: secure code review of the redemption service.

<sample id="A" title="RedemptionController.java">
package com.contoso.mf.redemption;

import org.springframework.web.bind.annotation.*;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import java.sql.*;

@RestController
@RequestMapping("/api/v1/redemptions")
public class RedemptionController {

    private static final Logger log = LoggerFactory.getLogger(RedemptionController.class);
    private static final String DB_URL = "jdbc:postgresql://prod-db.contoso.internal:5432/funds";
    private static final String DB_USER = "fundadmin";
    private static final String DB_PASSWORD = "Fund@dmin2024";   // TODO move to vault

    private final RedemptionService service = new RedemptionService();

    @GetMapping("/{folioNo}/history")
    public String history(@PathVariable String folioNo, @RequestParam(defaultValue = "txn_date") String sortBy)
            throws SQLException {
        Connection conn = DriverManager.getConnection(DB_URL, DB_USER, DB_PASSWORD);
        Statement st = conn.createStatement();
        ResultSet rs = st.executeQuery(
            "SELECT txn_id, txn_date, amount, units FROM transactions WHERE folio_no = '" + folioNo
            + "' AND txn_type = 'REDEMPTION' ORDER BY " + sortBy);
        StringBuilder out = new StringBuilder("[");
        while (rs.next()) {
            out.append("{\"txnId\":\"").append(rs.getString(1)).append("\",\"amount\":").append(rs.getDouble(3)).append("},");
        }
        return out.append("]").toString();
    }

    @PostMapping
    public RedemptionResponse redeem(@RequestBody RedemptionRequest req) {
        log.info("Redemption request from PAN {} for folio {} amount {}", req.getPan(), req.getFolioNo(), req.getAmount());
        // Any logged-in user can redeem from any folio number they send
        return service.redeem(req.getFolioNo(), req.getAmount(), req.getBankAccount());
    }
}
</sample>

<sample id="B" title="RedemptionService.java">
package com.contoso.mf.redemption;

import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.List;

public class RedemptionService {

    private final UnitLotRepository lots = new UnitLotRepository();
    private final PayoutGateway payouts = new PayoutGateway();

    public RedemptionResponse redeem(String folioNo, double amount, String bankAccount) {
        double nav = NavCache.latestNav(folioNo);          // latest NAV, regardless of cut-off time
        double units = amount / nav;
        double load = 0;
        List<UnitLot> fifo = lots.findByFolio(folioNo);
        for (UnitLot lot : fifo) {
            long days = ChronoUnit.DAYS.between(lot.getAllotmentDate(), LocalDate.now());
            if (days < 365) {
                load = load + (lot.getUnits() * nav * 0.01);  // 1% for all schemes
            }
        }
        double payout = amount - load;
        payouts.send(bankAccount, payout);                 // pays to the account in the request
        lots.reduce(folioNo, units);
        return new RedemptionResponse(folioNo, units, nav, load, payout);
    }
}
</sample>

Output:
## Security findings
Table: #, Severity, Issue, CWE, Evidence (file:line quote), Fix (one line)
## Correctness findings (money and business rules)
Table: #, Issue, Evidence, Business impact
## Top 3 to fix before the next release
Numbered, with the reason.
```

## 3. Refactoring recommendations

**Model:** gpt-5.4-mini  
**Settings:** Same chat.

```text
Task 2 of 3: refactoring recommendations.

Here is a legacy helper, and a note from the system inventory about who uses it.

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

Inventory note: the Statement service (STMT) calls ExitLoadCalculator.calcForStatement. The mainframe batch MFRED01 has its own exit load logic (EXITLD) that includes the CBAF 10% free-units rule.

Recommend refactorings for RedemptionService, RedemptionController and ExitLoadCalculator.
Output: a numbered list, highest value first. For each: what to change, why, risk of the change, and the tests that must exist before you change it.
Then: a short "do not refactor yet" list, with reasons.
```

## 4. Dependency analysis

**Model:** gpt-5.4-mini  
**Settings:** Same chat.

```text
Task 3 of 3: dependency analysis. Use ONLY the advisory feed below for vulnerability facts. Do not add advisories from memory.

<sample id="D1" title="pom.xml dependencies">
<!-- redemption-service/pom.xml (dependencies section only) -->
<dependencies>
  <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-web</artifactId><version>2.5.4</version></dependency>
  <dependency><groupId>org.apache.logging.log4j</groupId><artifactId>log4j-core</artifactId><version>2.14.1</version></dependency>
  <dependency><groupId>com.fasterxml.jackson.core</groupId><artifactId>jackson-databind</artifactId><version>2.9.8</version></dependency>
  <dependency><groupId>org.postgresql</groupId><artifactId>postgresql</artifactId><version>42.2.5</version></dependency>
  <dependency><groupId>com.contoso.platform</groupId><artifactId>contoso-nav-client</artifactId><version>3.4.0</version></dependency>
  <dependency><groupId>com.contoso.platform</groupId><artifactId>contoso-payout-sdk</artifactId><version>1.8.2</version></dependency>
  <dependency><groupId>commons-io</groupId><artifactId>commons-io</artifactId><version>2.6</version></dependency>
  <dependency><groupId>junit</groupId><artifactId>junit</artifactId><version>4.12</version><scope>test</scope></dependency>
</dependencies>
</sample>

<sample id="D2" title="Internal advisory feed">
{
  "source": "Contoso internal dependency advisory feed (fictional extract, 1 December 2026)",
  "advisories": [
    {"id": "ADV-0001", "package": "org.apache.logging.log4j:log4j-core", "affected": "< 2.17.1", "fixed_in": "2.17.1",
     "severity": "Critical", "summary": "Remote code execution through JNDI lookups in logged messages (Log4Shell, CVE-2021-44228 and follow-ups)."},
    {"id": "ADV-0002", "package": "com.fasterxml.jackson.core:jackson-databind", "affected": "< 2.12.7", "fixed_in": "2.12.7",
     "severity": "High", "summary": "Several unsafe deserialization issues when polymorphic typing is enabled."},
    {"id": "ADV-0003", "package": "org.postgresql:postgresql", "affected": "< 42.2.28", "fixed_in": "42.2.28",
     "severity": "High", "summary": "SQL injection in some uses of the simple query mode with specific parameter types."},
    {"id": "ADV-0004", "package": "com.contoso.platform:contoso-payout-sdk", "affected": "< 2.0.0", "fixed_in": "2.0.0",
     "severity": "Medium", "summary": "Does not verify that the destination bank account is registered to the folio. Version 2.0 adds a mandatory registered-account check. Breaking change: send() now needs folioNo."},
    {"id": "ADV-0005", "package": "org.springframework.boot:spring-boot-starter-web", "affected": "< 2.7.0", "fixed_in": "3.3.x (supported line)",
     "severity": "Medium", "summary": "2.5.x is out of open-source support; several transitive advisories. Upgrade to a supported line (needs Java 17 for 3.x)."}
  ],
  "internal_notes": {
    "com.contoso.platform:contoso-nav-client": "3.4.0 is current. No advisories.",
    "commons-io:commons-io": "2.6 is old but no open advisories in this feed.",
    "junit:junit": "Test scope only. Teams are asked to move to JUnit 5 by Q2 2027."
  }
}
</sample>

Output:
## Dependency table
Columns: Dependency, Current, Advisory ID and severity (or "none in feed"), Target version, Breaking change or prerequisite
## Upgrade order
Numbered, with reasons (risk, dependencies between upgrades, effort).
## Questions for the team
Bullets.
```

## 5. Trainer answer key

**Security findings a good answer includes**

| # | Severity | Issue | Evidence |
|---|---|---|---|
| 1 | Critical | SQL injection through `folioNo` (string concatenation) | `"... WHERE folio_no = '" + folioNo + ...` |
| 2 | Critical/High | SQL injection through `sortBy` in ORDER BY (cannot be parameterised; needs an allow-list) | `ORDER BY " + sortBy` |
| 3 | Critical | Missing authorisation: any user can redeem from any folio (IDOR, CWE-639) | comment "Any logged-in user can redeem from any folio" |
| 4 | High | Payout to a bank account taken from the request, not the registered account | `payouts.send(bankAccount, payout)` |
| 5 | High | Hard-coded production database credentials (CWE-798) | `DB_PASSWORD = "Fund@dmin2024"` |
| 6 | High | PAN logged in clear text (CWE-532) | `log.info("Redemption request from PAN {} ...` |
| 7 | Medium | Connection, Statement and ResultSet never closed (resource leak) | no try-with-resources |
| 8 | Medium | JSON built by string concatenation (injection into output, broken JSON) | `out.append(...)` |

**Correctness findings:** `double` for money; latest NAV used regardless of the 3:00 pm cut-off; 1% load applied to every scheme (wrong for CSDF 0.25%/30 days, CTSF nil with lock-in, CBAF 10% free units); load computed on all lots under 365 days instead of the redeemed units only; no lock-in check for CTSF; units reduced after payout (no transaction, no idempotency).

**Refactoring:** extract one `ExitLoadPolicy` per scheme with tests from the SID rules (first write characterisation tests for `calc` and `calcForStatement`); remove the duplicated method; inject repositories; move SQL to a repository with prepared statements; BigDecimal everywhere. "Do not refactor yet": changing STMT's behaviour without agreeing with Investor Services, because statements would change.

**Dependencies (from the feed only):** log4j-core 2.14.1 Critical (ADV-0001) to 2.17.1 or later first; jackson-databind 2.9.8 High (ADV-0002) to 2.12.7+; postgresql 42.2.5 High (ADV-0003) to 42.2.28+; contoso-payout-sdk 1.8.2 Medium (ADV-0004) to 2.0.0, breaking change, which also fixes finding 4; spring-boot 2.5.4 (ADV-0005) to a supported line, Java 17 prerequisite for 3.x. commons-io and junit: no advisory in the feed. **Watch for:** the model inventing CVE numbers not in the feed. That is the point of "use only the feed".
