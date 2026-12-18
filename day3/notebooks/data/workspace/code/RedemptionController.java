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
