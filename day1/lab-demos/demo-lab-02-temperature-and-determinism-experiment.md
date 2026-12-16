# Lab 2 demo prompts: Temperature and determinism experiment

Ready to copy and paste. Sample data is already inserted. All data is synthetic.

Full lab guide: `lab-guides/lab-02-temperature-and-determinism-experiment.md`

## 1. Prompt 1: creative task (run 3 times at temp 0, then 3 times at temp 1.2)

**Model:** gpt-4.1-mini  
**Settings:** Temperature 0, then 1.2. Regenerate or new chat each run.

```text
Suggest five alternative names for a Java method that lists a customer's orders
with a configurable sort column. Return only the five names, one per line.
```

## 2. Prompt 2: analytical task (run 3 times at temp 0, then 3 times at temp 1.2)

**Model:** gpt-4.1-mini  
**Settings:** Temperature 0, then 1.2.

```text
In the Java method below, is the sortBy parameter safe? Answer "Safe" or "Unsafe"
on the first line, then explain in no more than three sentences.

@GetMapping
public List<Map<String, Object>> listOrders(@RequestParam String customerId,
                                            @RequestParam(defaultValue = "created_at") String sortBy) {
    String sql = "SELECT * FROM orders WHERE customer_id = ? ORDER BY " + sortBy;
    return jdbc.queryForList(sql, customerId);
}
```

## 3. Prompt 2 on the reasoning model (twice at low effort, once at high)

**Model:** gpt-5.4-mini  
**Settings:** Reasoning effort low, then high, if available. Do not set temperature.

```text
In the Java method below, is the sortBy parameter safe? Answer "Safe" or "Unsafe"
on the first line, then explain in no more than three sentences.

@GetMapping
public List<Map<String, Object>> listOrders(@RequestParam String customerId,
                                            @RequestParam(defaultValue = "created_at") String sortBy) {
    String sql = "SELECT * FROM orders WHERE customer_id = ? ORDER BY " + sortBy;
    return jdbc.queryForList(sql, customerId);
}
```
