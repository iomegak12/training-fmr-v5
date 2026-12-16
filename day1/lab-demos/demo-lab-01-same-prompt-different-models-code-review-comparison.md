# Lab 1 demo prompts: Same prompt, different models: code review comparison

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

Full lab guide: `lab-guides/lab-01-same-prompt-different-models-code-review-comparison.md`

## 1. Prompt 1: structured review

**Model:** gpt-4.1-mini  
**Settings:** Temperature 0. New chat.

```text
You are a senior Java reviewer for an internet-facing order service.
Review the code below. List each issue you find with:
- the method name
- the issue
- severity (High, Medium, Low)
- a one-line suggested fix
Return the list as a Markdown table, ordered by severity.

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

## 2. Prompt 1 again on the reasoning model

**Model:** gpt-5.4-mini  
**Settings:** Reasoning effort: medium, if your Chatbox version shows it. Do not set temperature. New chat.

```text
You are a senior Java reviewer for an internet-facing order service.
Review the code below. List each issue you find with:
- the method name
- the issue
- severity (High, Medium, Low)
- a one-line suggested fix
Return the list as a Markdown table, ordered by severity.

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

## 3. Prompt 2: no role, no format (run on both models)

**Model:** gpt-4.1-mini, then gpt-5.4-mini  
**Settings:** Same settings as above. New chat each time.

```text
Review this code.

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
