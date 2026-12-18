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
