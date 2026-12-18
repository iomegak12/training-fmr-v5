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
