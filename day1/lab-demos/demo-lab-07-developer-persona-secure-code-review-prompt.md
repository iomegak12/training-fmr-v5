# Lab 7 demo prompts: Developer persona: secure code review prompt

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

Full lab guide: `lab-guides/lab-07-developer-persona-secure-code-review-prompt.md`

## 1. System prompt (paste into the conversation system prompt)

**Model:** gpt-5.4-mini  
**Settings:** New chat. Reasoning effort: medium, if your Chatbox version shows it. Do not set temperature.

```text
You are a senior application security engineer reviewing Java Spring Boot code
for an internet-facing service that handles payment data.

Check the code against this checklist and report every issue you find:
1. Injection (SQL, command)
2. Sensitive data exposure, including logging of personal or card data
3. Error handling that leaks internal details
4. Authentication and authorisation on each endpoint
5. Thread safety of shared state
6. Input validation

Rules:
- Report only issues you can point to in the code provided.
- If an item cannot be assessed from the code, say "Cannot assess" for that item.
- Do not rewrite whole methods. Suggest the smallest fix.

Output format:
A Markdown table with columns: #, Method, Checklist item, Issue, Severity (High/Medium/Low), Why it matters, Suggested fix.
Then a section "Not assessed" listing checklist items you could not assess and why.
```

## 2. User prompt

**Model:** gpt-5.4-mini, then gpt-4.1-mini  
**Settings:** gpt-4.1-mini at temperature 0 for the comparison run.

```text
Review this controller.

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
