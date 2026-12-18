-- Contoso Mutual Fund: transaction database (fictional training data)
-- Runs automatically the first time the PostgreSQL container starts.

CREATE TABLE schemes (
    scheme_code        CHAR(4)       PRIMARY KEY,
    scheme_name        VARCHAR(80)   NOT NULL,
    category           VARCHAR(40)   NOT NULL,
    riskometer         VARCHAR(20)   NOT NULL,
    benchmark          VARCHAR(60)   NOT NULL,
    fund_manager       VARCHAR(80)   NOT NULL,
    launch_date        DATE          NOT NULL,
    exit_load_pct      NUMERIC(5,2)  NOT NULL,
    exit_load_days     INTEGER       NOT NULL,
    lock_in_years      INTEGER       NOT NULL,
    min_lumpsum        NUMERIC(12,2) NOT NULL,
    min_sip_monthly    NUMERIC(12,2) NOT NULL,
    ter_regular_pct    NUMERIC(5,2)  NOT NULL,
    ter_direct_pct     NUMERIC(5,2)  NOT NULL
);
COMMENT ON TABLE schemes IS 'The four Contoso Mutual Fund schemes and their key rules.';

CREATE TABLE nav_history (
    scheme_code  CHAR(4)       NOT NULL REFERENCES schemes(scheme_code),
    plan         VARCHAR(7)    NOT NULL CHECK (plan IN ('Regular', 'Direct')),
    nav_date     DATE          NOT NULL,
    nav          NUMERIC(12,4) NOT NULL,
    PRIMARY KEY (scheme_code, plan, nav_date)
);
COMMENT ON TABLE nav_history IS 'Daily Growth-option NAV per scheme and plan, business days only.';

CREATE TABLE branches (
    branch_code  VARCHAR(6)   PRIMARY KEY,
    branch_name  VARCHAR(60)  NOT NULL,
    city         VARCHAR(40)  NOT NULL,
    state        VARCHAR(40)  NOT NULL,
    region       VARCHAR(10)  NOT NULL CHECK (region IN ('North', 'South', 'East', 'West'))
);

CREATE TABLE distributors (
    arn_code          VARCHAR(10)  PRIMARY KEY,
    distributor_name  VARCHAR(80)  NOT NULL,
    distributor_type  VARCHAR(30)  NOT NULL,
    city              VARCHAR(40)  NOT NULL
);
COMMENT ON TABLE distributors IS 'Distributors (ARN holders). Direct-plan folios have no distributor.';

CREATE TABLE investors (
    investor_id     VARCHAR(10)  PRIMARY KEY,
    full_name       VARCHAR(80)  NOT NULL,
    pan_masked      VARCHAR(10)  NOT NULL,
    mobile_masked   VARCHAR(12)  NOT NULL,
    city            VARCHAR(40)  NOT NULL,
    state           VARCHAR(40)  NOT NULL,
    risk_profile    VARCHAR(12)  NOT NULL CHECK (risk_profile IN ('Conservative', 'Moderate', 'Aggressive')),
    kyc_status      VARCHAR(10)  NOT NULL CHECK (kyc_status IN ('Verified', 'Pending', 'Expired')),
    investor_since  DATE         NOT NULL
);
COMMENT ON TABLE investors IS 'Fictional investors. PAN and mobile numbers are stored masked.';

CREATE TABLE folios (
    folio_no     VARCHAR(12)  PRIMARY KEY,
    investor_id  VARCHAR(10)  NOT NULL REFERENCES investors(investor_id),
    scheme_code  CHAR(4)      NOT NULL REFERENCES schemes(scheme_code),
    plan         VARCHAR(7)   NOT NULL CHECK (plan IN ('Regular', 'Direct')),
    arn_code     VARCHAR(10)  REFERENCES distributors(arn_code),
    branch_code  VARCHAR(6)   NOT NULL REFERENCES branches(branch_code),
    opened_on    DATE         NOT NULL,
    status       VARCHAR(8)   NOT NULL CHECK (status IN ('Active', 'Closed'))
);
COMMENT ON TABLE folios IS 'One folio = one investor holding in one scheme and plan.';

CREATE TABLE sip_registrations (
    sip_id              VARCHAR(12)   PRIMARY KEY,
    folio_no            VARCHAR(12)   NOT NULL REFERENCES folios(folio_no),
    monthly_amount      NUMERIC(12,2) NOT NULL,
    sip_day             INTEGER       NOT NULL CHECK (sip_day IN (1, 5, 10, 15, 20, 25)),
    start_date          DATE          NOT NULL,
    end_date            DATE,
    mandate_type        VARCHAR(12)   NOT NULL CHECK (mandate_type IN ('NACH', 'UPI AutoPay')),
    sponsor_bank        VARCHAR(30)   NOT NULL,
    status              VARCHAR(10)   NOT NULL CHECK (status IN ('Active', 'Paused', 'Cancelled', 'Completed')),
    registered_channel  VARCHAR(25)   NOT NULL
);
COMMENT ON TABLE sip_registrations IS 'Systematic Investment Plan registrations. sponsor_bank is the bank that presents the mandate.';

CREATE TABLE transactions (
    txn_id            VARCHAR(14)   PRIMARY KEY,
    folio_no          VARCHAR(12)   NOT NULL REFERENCES folios(folio_no),
    sip_id            VARCHAR(12)   REFERENCES sip_registrations(sip_id),
    txn_type          VARCHAR(12)   NOT NULL CHECK (txn_type IN ('PURCHASE', 'SIP', 'REDEMPTION', 'SWITCH_IN', 'SWITCH_OUT')),
    txn_date          DATE          NOT NULL,
    nav_date          DATE,
    amount            NUMERIC(14,2) NOT NULL,
    units             NUMERIC(14,4),
    nav               NUMERIC(12,4),
    exit_load_amount  NUMERIC(12,2) NOT NULL DEFAULT 0,
    stamp_duty        NUMERIC(10,2) NOT NULL DEFAULT 0,
    channel           VARCHAR(25)   NOT NULL,
    payment_mode      VARCHAR(15)   NOT NULL,
    status            VARCHAR(10)   NOT NULL CHECK (status IN ('Processed', 'Pending', 'Failed', 'Rejected')),
    failure_reason    VARCHAR(80)
);
COMMENT ON TABLE transactions IS 'Every purchase, SIP instalment, redemption and switch. amount is in INR. For redemptions amount is the net payout after exit load.';

CREATE INDEX ix_txn_date        ON transactions (txn_date);
CREATE INDEX ix_txn_folio       ON transactions (folio_no);
CREATE INDEX ix_txn_type_status ON transactions (txn_type, status);
CREATE INDEX ix_folio_investor  ON folios (investor_id);
CREATE INDEX ix_sip_folio       ON sip_registrations (folio_no);

-- Convenience view: one row per transaction with scheme, plan, investor and branch details.
CREATE VIEW v_transaction_details AS
SELECT t.txn_id, t.txn_date, t.nav_date, t.txn_type, t.status, t.failure_reason,
       t.amount, t.units, t.nav, t.exit_load_amount, t.stamp_duty,
       t.channel, t.payment_mode, t.sip_id,
       f.folio_no, f.scheme_code, s.scheme_name, f.plan,
       i.investor_id, i.full_name AS investor_name, i.city AS investor_city,
       b.branch_code, b.city AS branch_city, b.region,
       f.arn_code, d.distributor_name
FROM transactions t
JOIN folios f        ON f.folio_no = t.folio_no
JOIN schemes s       ON s.scheme_code = f.scheme_code
JOIN investors i     ON i.investor_id = f.investor_id
JOIN branches b      ON b.branch_code = f.branch_code
LEFT JOIN distributors d ON d.arn_code = f.arn_code;
COMMENT ON VIEW v_transaction_details IS 'Transactions joined with folio, scheme, investor, branch and distributor.';
