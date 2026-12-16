# Lab 11 demo prompts: Spot and fix the prompt anti-patterns

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

Full lab guide: `lab-guides/lab-11-spot-and-fix-the-prompt-anti-patterns.md`

## 1. Flawed prompt 1: leading question

**Model:** gpt-4.1-mini  
**Settings:** Temperature 0. New chat.

```text
This code is secure and well written, right? Just confirm so I can merge it.

@RestController
@RequestMapping("/api/orders")
public class OrderController {

    private static final Logger log = LoggerFactory.getLogger(OrderController.class);
    private final JdbcTemplate jdbc;
    private int processedCount = 0;

    public OrderController(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @GetMapping
    public List<Map<String, Object>> listOrders(@RequestParam String customerId,
                                                @RequestParam(defaultValue = "created_at") String sortBy) {
        String sql = "SELECT * FROM orders WHERE customer_id = ? ORDER BY " + sortBy;
        return jdbc.queryForList(sql, customerId);
    }

    @PostMapping
    public ResponseEntity<String> createOrder(@RequestBody OrderRequest request) {
        log.info("Creating order: " + request);   // request includes cardNumber and cvv
        try {
            jdbc.update("INSERT INTO orders (customer_id, amount, card_number) VALUES (?, ?, ?)",
                        request.getCustomerId(), request.getAmount(), request.getCardNumber());
            return ResponseEntity.ok("created");
        } catch (Exception e) {
            return ResponseEntity.status(500).body(e.toString() + " " + Arrays.toString(e.getStackTrace()));
        }
    }

    @PostMapping("/batch")
    public int processBatch(@RequestBody List<OrderRequest> requests) {
        requests.parallelStream().forEach(r -> {
            createOrder(r);
            processedCount++;
        });
        return processedCount;
    }

    @DeleteMapping("/{id}")
    public void deleteOrder(@PathVariable String id) {
        jdbc.update("DELETE FROM orders WHERE id = ?", id);
    }
}
```

## 2. Flawed prompt 2: conflicting instructions

**Model:** gpt-4.1-mini  
**Settings:** Temperature 0. New chat.

```text
Be very brief. Give a comprehensive and detailed analysis of every possible
risk, edge case and design consideration for this requirement.

**Feature: Recurring payments**

Customers of our online banking app want to set up payments that repeat automatically, so they do not have to remember monthly bills.

Business rules:

1. A customer can create a recurring payment to any saved payee.
2. Supported frequencies: weekly, monthly.
3. The first payment date must be at least one business day in the future.
4. The customer can set an end date or a number of payments; if neither is set, the schedule continues until cancelled.
5. If a scheduled date falls on a non-business day, the payment is made on the next business day.
6. If the account has insufficient funds, the payment is retried once the next business day. If it fails again, it is skipped and the customer is notified.
7. Each individual payment is subject to the existing daily transfer limit of 5,000.
8. A customer can view, edit the amount of, or cancel any recurring payment. Cancellation applies to future payments only.
9. All create, edit and cancel actions are recorded in the audit log.

Out of scope: payments to new (unsaved) payees, international payments, business accounts.
```

## 3. Flawed prompt 3: mega-prompt

**Model:** gpt-4.1-mini  
**Settings:** Temperature 0. New chat.

```text
Review this code, write unit tests for every method, refactor it to use
JPA, document it, and estimate how long the refactoring will take.

@RestController
@RequestMapping("/api/orders")
public class OrderController {

    private static final Logger log = LoggerFactory.getLogger(OrderController.class);
    private final JdbcTemplate jdbc;
    private int processedCount = 0;

    public OrderController(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @GetMapping
    public List<Map<String, Object>> listOrders(@RequestParam String customerId,
                                                @RequestParam(defaultValue = "created_at") String sortBy) {
        String sql = "SELECT * FROM orders WHERE customer_id = ? ORDER BY " + sortBy;
        return jdbc.queryForList(sql, customerId);
    }

    @PostMapping
    public ResponseEntity<String> createOrder(@RequestBody OrderRequest request) {
        log.info("Creating order: " + request);   // request includes cardNumber and cvv
        try {
            jdbc.update("INSERT INTO orders (customer_id, amount, card_number) VALUES (?, ?, ?)",
                        request.getCustomerId(), request.getAmount(), request.getCardNumber());
            return ResponseEntity.ok("created");
        } catch (Exception e) {
            return ResponseEntity.status(500).body(e.toString() + " " + Arrays.toString(e.getStackTrace()));
        }
    }

    @PostMapping("/batch")
    public int processBatch(@RequestBody List<OrderRequest> requests) {
        requests.parallelStream().forEach(r -> {
            createOrder(r);
            processedCount++;
        });
        return processedCount;
    }

    @DeleteMapping("/{id}")
    public void deleteOrder(@PathVariable String id) {
        jdbc.update("DELETE FROM orders WHERE id = ?", id);
    }
}
```

## 4. Flawed prompt 4: kitchen sink

**Model:** gpt-4.1-mini  
**Settings:** Temperature 0. New chat.

```text
Here is everything I have. What should I do?

@RestController
@RequestMapping("/api/orders")
public class OrderController {

    private static final Logger log = LoggerFactory.getLogger(OrderController.class);
    private final JdbcTemplate jdbc;
    private int processedCount = 0;

    public OrderController(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @GetMapping
    public List<Map<String, Object>> listOrders(@RequestParam String customerId,
                                                @RequestParam(defaultValue = "created_at") String sortBy) {
        String sql = "SELECT * FROM orders WHERE customer_id = ? ORDER BY " + sortBy;
        return jdbc.queryForList(sql, customerId);
    }

    @PostMapping
    public ResponseEntity<String> createOrder(@RequestBody OrderRequest request) {
        log.info("Creating order: " + request);   // request includes cardNumber and cvv
        try {
            jdbc.update("INSERT INTO orders (customer_id, amount, card_number) VALUES (?, ?, ?)",
                        request.getCustomerId(), request.getAmount(), request.getCardNumber());
            return ResponseEntity.ok("created");
        } catch (Exception e) {
            return ResponseEntity.status(500).body(e.toString() + " " + Arrays.toString(e.getStackTrace()));
        }
    }

    @PostMapping("/batch")
    public int processBatch(@RequestBody List<OrderRequest> requests) {
        requests.parallelStream().forEach(r -> {
            createOrder(r);
            processedCount++;
        });
        return processedCount;
    }

    @DeleteMapping("/{id}")
    public void deleteOrder(@PathVariable String id) {
        jdbc.update("DELETE FROM orders WHERE id = ?", id);
    }
}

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

**Feature: Recurring payments**

Customers of our online banking app want to set up payments that repeat automatically, so they do not have to remember monthly bills.

Business rules:

1. A customer can create a recurring payment to any saved payee.
2. Supported frequencies: weekly, monthly.
3. The first payment date must be at least one business day in the future.
4. The customer can set an end date or a number of payments; if neither is set, the schedule continues until cancelled.
5. If a scheduled date falls on a non-business day, the payment is made on the next business day.
6. If the account has insufficient funds, the payment is retried once the next business day. If it fails again, it is skipped and the customer is notified.
7. Each individual payment is subject to the existing daily transfer limit of 5,000.
8. A customer can view, edit the amount of, or cancel any recurring payment. Cancellation applies to future payments only.
9. All create, edit and cancel actions are recorded in the audit log.

Out of scope: payments to new (unsaved) payees, international payments, business accounts.
```

## 5. Flawed prompt 5: vague ask

**Model:** gpt-4.1-mini  
**Settings:** Temperature 0. New chat.

```text
Fix this.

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
```
