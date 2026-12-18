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
