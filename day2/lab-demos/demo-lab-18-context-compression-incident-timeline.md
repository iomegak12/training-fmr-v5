# Lab 18 demo prompts: Context compression: incident timeline to incident brief

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

## 1. Naive summary

**Model:** gpt-4.1-mini  
**Settings:** New chat. Temperature 0.

```text
Summarise this log in 5 lines.

2026-11-18 18:02:11 IST [fund-acct-batch] INFO  NAV batch started for business date 2026-11-18 (schemes=4, plans=8)
2026-11-18 18:02:12 IST [fund-acct-batch] INFO  Loading equity closing prices from exchange feed EXF-01
2026-11-18 18:02:40 IST [price-loader]    INFO  EXF-01: 1,214 prices loaded
2026-11-18 18:03:05 IST [price-loader]    INFO  Loading debt prices from valuation agency VA-1 and VA-2
2026-11-18 18:03:06 IST [price-loader]    WARN  VA-2 SFTP: file VA2_PRICES_20261118.csv not found, retry 1/5 in 300s
2026-11-18 18:05:00 IST [monitoring]      INFO  Heartbeat OK (cpu=22%, mem=41%)
2026-11-18 18:08:06 IST [price-loader]    WARN  VA-2 SFTP: file not found, retry 2/5 in 300s
2026-11-18 18:10:00 IST [monitoring]      INFO  Heartbeat OK (cpu=19%, mem=41%)
2026-11-18 18:13:06 IST [price-loader]    WARN  VA-2 SFTP: file not found, retry 3/5 in 300s
2026-11-18 18:15:00 IST [monitoring]      INFO  Heartbeat OK (cpu=18%, mem=40%)
2026-11-18 18:18:06 IST [price-loader]    WARN  VA-2 SFTP: file not found, retry 4/5 in 300s
2026-11-18 18:20:00 IST [monitoring]      INFO  Heartbeat OK (cpu=18%, mem=40%)
2026-11-18 18:23:06 IST [price-loader]    WARN  VA-2 SFTP: file not found, retry 5/5 in 300s
2026-11-18 18:28:06 IST [price-loader]    ERROR VA-2 prices unavailable after 5 retries. Debt valuation blocked for CSDF, CBAF
2026-11-18 18:28:07 IST [fund-acct-batch] INFO  Equity-only schemes continue: CBEF, CTSF
2026-11-18 18:31:44 IST [fund-acct-batch] INFO  NAV computed CBEF Regular 88.1043, Direct 95.9922
2026-11-18 18:31:45 IST [fund-acct-batch] INFO  NAV computed CTSF Regular 145.2210, Direct 160.7718
2026-11-18 18:35:00 IST [monitoring]      INFO  Heartbeat OK (cpu=25%, mem=44%)
2026-11-18 18:40:12 IST [maker-checker]   INFO  CBEF, CTSF NAV approved by checker (user fa.officer2)
2026-11-18 18:45:30 IST [publisher]       INFO  Published NAV CBEF, CTSF to AMC website and industry website
2026-11-18 19:02:00 IST [ops-chat]        MSG   fa.officer1: VA-2 not answering phone, emailed their support desk
2026-11-18 19:30:00 IST [monitoring]      INFO  Heartbeat OK (cpu=12%, mem=39%)
2026-11-18 20:15:00 IST [ops-chat]        MSG   fa.officer1: VA-2 says their pricing job failed, ETA 22:30
2026-11-18 21:00:00 IST [monitoring]      INFO  Heartbeat OK (cpu=10%, mem=38%)
2026-11-18 22:41:19 IST [price-loader]    INFO  VA-2 file VA2_PRICES_20261118.csv received (612 rows)
2026-11-18 22:41:20 IST [price-loader]    WARN  VA-2 file has 612 rows, expected 640. 28 ISINs missing
2026-11-18 22:44:02 IST [fund-acct-batch] INFO  Debt valuation started CSDF, CBAF using VA-1 for 28 missing ISINs (single-agency fallback)
2026-11-18 22:52:37 IST [fund-acct-batch] INFO  NAV computed CSDF Regular 31.5532, Direct 33.2510
2026-11-18 22:52:38 IST [fund-acct-batch] INFO  NAV computed CBAF Regular 25.1180, Direct 27.8841
2026-11-18 22:53:10 IST [variance-check]  WARN  CSDF NAV change vs previous day +0.41% exceeds debt threshold 0.30%; benchmark +0.06%. Publication held
2026-11-18 22:58:00 IST [ops-chat]        MSG   fa.officer2: variance hold on CSDF, paging Head of Fund Accounting
2026-11-18 23:00:01 IST [publisher]       WARN  NAV publication deadline 23:00 missed for CSDF, CBAF
2026-11-18 23:00:05 IST [monitoring]      INFO  Heartbeat OK (cpu=15%, mem=40%)
2026-11-18 23:04:00 IST [ops-chat]        MSG   fa.officer2: CBAF passed variance check, waiting for CSDF decision before publishing both
2026-11-18 23:37:45 IST [ops-chat]        MSG   head.fa: investigating CSDF. 3 bonds priced by VA-1 only look stale (last trade 9 days ago)
2026-11-19 00:20:13 IST [ops-chat]        MSG   head.fa: VA-1 price for ISIN INE0XX01234 is 2.1% above VA-2's previous-day price. Using VA-2 previous-day price for 3 ISINs, documented in valuation note VN-219
2026-11-19 00:34:52 IST [fund-acct-batch] INFO  NAV recomputed CSDF Regular 31.4655, Direct 33.1584 (change vs previous day +0.13%)
2026-11-19 00:36:10 IST [variance-check]  INFO  CSDF within threshold
2026-11-19 00:41:00 IST [maker-checker]   INFO  CSDF, CBAF NAV approved by checker (user fa.officer1)
2026-11-19 00:43:27 IST [publisher]       INFO  Published NAV CSDF, CBAF to AMC website and industry website (reason for delay attached)
2026-11-19 09:15:00 IST [ops-chat]        MSG   head.ops: incident INC-4471 opened. Publication was before 10:00 am next day, so not reportable to regulator. Trustees to be informed.
2026-11-19 11:30:00 IST [ops-chat]        MSG   compliance: confirm whether 3 ISIN override (VN-219) was approved by Valuation Committee
```

## 2. Structured compression

**Model:** gpt-5.4-mini  
**Settings:** New chat. Reasoning effort: low.

```text
You compress incident logs into an incident brief that will be the ONLY input to a later root cause analysis step. Nothing that the RCA needs may be lost.

MUST PRESERVE exactly as written (never paraphrase): business date, incident ID, timestamps of key events, scheme codes, NAV values, thresholds and percentages, file names, ISINs, user roles, valuation note IDs, deadlines.
MUST PRESERVE: every decision, who made it, and every open question.
DROP: monitoring heartbeats, repeated retry lines (summarise them as one line with the count and time range), and chat lines with no new fact.

Output format (Markdown):
1. Header: incident ID, business date, schemes affected, impact in one sentence.
2. Timeline: a table with Time (IST), Event, Source. At most 15 rows.
3. Key figures: a bullet list of every number that matters, with its meaning.
4. Decisions: who decided what, and when.
5. Open questions.
6. Compression note: original line count, lines kept as timeline rows, and what was dropped.

Log:
2026-11-18 18:02:11 IST [fund-acct-batch] INFO  NAV batch started for business date 2026-11-18 (schemes=4, plans=8)
2026-11-18 18:02:12 IST [fund-acct-batch] INFO  Loading equity closing prices from exchange feed EXF-01
2026-11-18 18:02:40 IST [price-loader]    INFO  EXF-01: 1,214 prices loaded
2026-11-18 18:03:05 IST [price-loader]    INFO  Loading debt prices from valuation agency VA-1 and VA-2
2026-11-18 18:03:06 IST [price-loader]    WARN  VA-2 SFTP: file VA2_PRICES_20261118.csv not found, retry 1/5 in 300s
2026-11-18 18:05:00 IST [monitoring]      INFO  Heartbeat OK (cpu=22%, mem=41%)
2026-11-18 18:08:06 IST [price-loader]    WARN  VA-2 SFTP: file not found, retry 2/5 in 300s
2026-11-18 18:10:00 IST [monitoring]      INFO  Heartbeat OK (cpu=19%, mem=41%)
2026-11-18 18:13:06 IST [price-loader]    WARN  VA-2 SFTP: file not found, retry 3/5 in 300s
2026-11-18 18:15:00 IST [monitoring]      INFO  Heartbeat OK (cpu=18%, mem=40%)
2026-11-18 18:18:06 IST [price-loader]    WARN  VA-2 SFTP: file not found, retry 4/5 in 300s
2026-11-18 18:20:00 IST [monitoring]      INFO  Heartbeat OK (cpu=18%, mem=40%)
2026-11-18 18:23:06 IST [price-loader]    WARN  VA-2 SFTP: file not found, retry 5/5 in 300s
2026-11-18 18:28:06 IST [price-loader]    ERROR VA-2 prices unavailable after 5 retries. Debt valuation blocked for CSDF, CBAF
2026-11-18 18:28:07 IST [fund-acct-batch] INFO  Equity-only schemes continue: CBEF, CTSF
2026-11-18 18:31:44 IST [fund-acct-batch] INFO  NAV computed CBEF Regular 88.1043, Direct 95.9922
2026-11-18 18:31:45 IST [fund-acct-batch] INFO  NAV computed CTSF Regular 145.2210, Direct 160.7718
2026-11-18 18:35:00 IST [monitoring]      INFO  Heartbeat OK (cpu=25%, mem=44%)
2026-11-18 18:40:12 IST [maker-checker]   INFO  CBEF, CTSF NAV approved by checker (user fa.officer2)
2026-11-18 18:45:30 IST [publisher]       INFO  Published NAV CBEF, CTSF to AMC website and industry website
2026-11-18 19:02:00 IST [ops-chat]        MSG   fa.officer1: VA-2 not answering phone, emailed their support desk
2026-11-18 19:30:00 IST [monitoring]      INFO  Heartbeat OK (cpu=12%, mem=39%)
2026-11-18 20:15:00 IST [ops-chat]        MSG   fa.officer1: VA-2 says their pricing job failed, ETA 22:30
2026-11-18 21:00:00 IST [monitoring]      INFO  Heartbeat OK (cpu=10%, mem=38%)
2026-11-18 22:41:19 IST [price-loader]    INFO  VA-2 file VA2_PRICES_20261118.csv received (612 rows)
2026-11-18 22:41:20 IST [price-loader]    WARN  VA-2 file has 612 rows, expected 640. 28 ISINs missing
2026-11-18 22:44:02 IST [fund-acct-batch] INFO  Debt valuation started CSDF, CBAF using VA-1 for 28 missing ISINs (single-agency fallback)
2026-11-18 22:52:37 IST [fund-acct-batch] INFO  NAV computed CSDF Regular 31.5532, Direct 33.2510
2026-11-18 22:52:38 IST [fund-acct-batch] INFO  NAV computed CBAF Regular 25.1180, Direct 27.8841
2026-11-18 22:53:10 IST [variance-check]  WARN  CSDF NAV change vs previous day +0.41% exceeds debt threshold 0.30%; benchmark +0.06%. Publication held
2026-11-18 22:58:00 IST [ops-chat]        MSG   fa.officer2: variance hold on CSDF, paging Head of Fund Accounting
2026-11-18 23:00:01 IST [publisher]       WARN  NAV publication deadline 23:00 missed for CSDF, CBAF
2026-11-18 23:00:05 IST [monitoring]      INFO  Heartbeat OK (cpu=15%, mem=40%)
2026-11-18 23:04:00 IST [ops-chat]        MSG   fa.officer2: CBAF passed variance check, waiting for CSDF decision before publishing both
2026-11-18 23:37:45 IST [ops-chat]        MSG   head.fa: investigating CSDF. 3 bonds priced by VA-1 only look stale (last trade 9 days ago)
2026-11-19 00:20:13 IST [ops-chat]        MSG   head.fa: VA-1 price for ISIN INE0XX01234 is 2.1% above VA-2's previous-day price. Using VA-2 previous-day price for 3 ISINs, documented in valuation note VN-219
2026-11-19 00:34:52 IST [fund-acct-batch] INFO  NAV recomputed CSDF Regular 31.4655, Direct 33.1584 (change vs previous day +0.13%)
2026-11-19 00:36:10 IST [variance-check]  INFO  CSDF within threshold
2026-11-19 00:41:00 IST [maker-checker]   INFO  CSDF, CBAF NAV approved by checker (user fa.officer1)
2026-11-19 00:43:27 IST [publisher]       INFO  Published NAV CSDF, CBAF to AMC website and industry website (reason for delay attached)
2026-11-19 09:15:00 IST [ops-chat]        MSG   head.ops: incident INC-4471 opened. Publication was before 10:00 am next day, so not reportable to regulator. Trustees to be informed.
2026-11-19 11:30:00 IST [ops-chat]        MSG   compliance: confirm whether 3 ISIN override (VN-219) was approved by Valuation Committee
```

## 3. Verification (same chat as Prompt 2)

**Model:** gpt-5.4-mini  
**Settings:** Same chat. Reasoning effort: medium.

```text
Now check your brief against the original log above, line by line.
List:
A. Any statement in the brief that is not supported by the log (quote the brief and explain).
B. Any fact from the log that the later RCA would need but the brief does not contain.
C. Any number, time or ID in the brief that differs from the log.
If a list is empty, write "None found".
```
