# Lab 10 demo prompts: Structured vs unstructured output comparison

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

Full lab guide: `lab-guides/lab-10-structured-vs-unstructured-output-comparison.md`

## 1. Unstructured prompt

**Model:** gpt-4.1-mini  
**Settings:** Temperature 0. New chat.

```text
Review this Java code for security problems and tell me what you think.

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

## 2. Structured prompt (run twice, new chat each time)

**Model:** gpt-4.1-mini  
**Settings:** Temperature 0. New chat.

```text
You are a senior application security engineer.
Review the Java code below for security problems.

Return only JSON, with no text before or after it, in exactly this shape:
{
  "findings": [
    {
      "method": "string",
      "category": "Injection | Data exposure | Error handling | Concurrency | Access control | Validation",
      "severity": "High | Medium | Low",
      "description": "one sentence",
      "fix": "one sentence"
    }
  ],
  "summary": "one sentence"
}

Code:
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
