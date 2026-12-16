# Lab 4 demo prompts: Incident summary across model settings

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

Full lab guide: `lab-guides/lab-04-incident-summary-across-model-settings.md`

## 1. Prompt 1: incident summary (run 3 times: see settings)

**Model:** gpt-4.1-mini (temp 0), gpt-4.1-mini (temp 1.0), gpt-5.4-mini  
**Settings:** New chat for each run. Reasoning effort: medium, if your Chatbox version shows it. Do not set temperature.

```text
You are an incident manager writing for engineering leadership.
Summarise the incident in the log below in no more than six bullet points:
start time, impact, what was observed, probable cause, how it was resolved,
end time. Use only information that appears in the log.

Log:
2026-11-03 02:05:12 INFO  [deploy-agent] Deployment started: order-service config v2.14.0
2026-11-03 02:10:03 INFO  [deploy-agent] Config applied: db.pool.maxSize changed 50 -> 10
2026-11-03 02:10:04 INFO  [order-service] Application restarted, health check OK
2026-11-03 02:11:30 INFO  [batch-scheduler] Nightly settlement batch started (expected 18,000 orders)
2026-11-03 02:12:41 WARN  [order-service] HikariPool-1 - Connection is not available, request timed out after 30000ms (active=10, idle=0, waiting=37)
2026-11-03 02:13:02 WARN  [order-service] HikariPool-1 - Connection is not available (active=10, idle=0, waiting=88)
2026-11-03 02:14:10 ERROR [api-gateway] Upstream order-service timeout on POST /api/orders (504)
2026-11-03 02:14:11 ERROR [api-gateway] Upstream order-service timeout on GET /api/orders (504)
2026-11-03 02:14:30 ERROR [payment-service] Callback to order-service failed: SocketTimeoutException
2026-11-03 02:16:45 WARN  [monitoring] Alert fired: order-service p95 latency > 5s
2026-11-03 02:18:00 INFO  [monitoring] On-call engineer paged
2026-11-03 02:22:17 ERROR [order-service] Settlement batch item failed: CannotGetJdbcConnectionException (x412 in last 5 min)
2026-11-03 02:25:40 INFO  [on-call] Investigating database CPU - normal (23%)
2026-11-03 02:31:05 INFO  [on-call] Investigating DB connections - pool exhausted on order-service
2026-11-03 02:38:22 INFO  [deploy-agent] Rollback started: order-service config v2.13.2
2026-11-03 02:41:09 INFO  [deploy-agent] Rollback complete: db.pool.maxSize 10 -> 50
2026-11-03 02:43:30 INFO  [order-service] HikariPool-1 stats (active=22, idle=28, waiting=0)
2026-11-03 02:47:00 INFO  [monitoring] Alert resolved: order-service p95 latency normal
2026-11-03 02:55:12 INFO  [batch-scheduler] Settlement batch re-run started for 3,140 failed items
2026-11-03 03:20:48 INFO  [batch-scheduler] Settlement batch re-run complete, 0 failures

Change ticket note (synthetic): "CHG-0000 Reduce DB pool size to lower DB licence usage. Risk: low, config only. Testing: none required."
```

## 2. Prompt 2: evidence follow-up (same chat as the weakest summary)

**Model:** same as that run  
**Settings:** Same chat.

```text
Rewrite the summary. For every bullet, add the timestamp of the log line that
supports it in brackets. If a statement is not supported by a log line,
remove it.
```
