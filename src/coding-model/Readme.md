## Implmentation

- **Model:** qwen2.5-coder 3B
- **Quantization:** Q4_K_M

## Results

| Task | Response time (total duration) | Peak VRAM | Result |
|---|---:|---:|---|
| A: CSV column total | 5.744 s | 2154 MiB | Pass |
| B: Bug fix | 3.947 s | 2156 MiB | Fail |
| C: Top 5 customers SQL | 2.448 s | 2156 MiB | Pass |

**Overall: 2 of 3 tasks passed.** Times are Ollama `--verbose` total durations,
including model loading, prompt processing, and response generation, rather than
execution time of the generated code. Peak VRAM was observed using `nvidia-smi`.

#### Task A: Write a function that reads a CSV and totals a column

**Status:** Code passes and working correct. Model gave the correct code which produces
  right answer, which is `218163` according to [Sales_CSV](./sales_100.csv)

#### Task B: Find and fix the bug in a short code snippet 

 [Task File](./task_b.ts) (original buggy code)

 [Model-generated attempt](./task_b_model.ts) (preserved as generated, including its incorrect output comment)

 **Goal**: Identify and fix a negative-balance edge case when applying a flat $20 discount (SAVE20) to a $10 cart before tax calculation.

 **Status**: Model hallucinated or failed.

- Missed Root Cause: Failed to catch that subtotal - 20 produces a negative number (-10) when the subtotal is smaller than the flat 
discount, resulting in tax of -1 and a final total of -11. It did not apply a floor/clamp (Math.max(0, subtotal - 20)).

- The generated attempt keeps the same subtraction bug. Its comment claims "Expected: 10, Actual: 11", but the calculation returns -11; the required result is 0.

`Note`: I tried giving model a different buggy code also and it hallucinated again and tried to fix on something else. Maybe with more context about the code or project, model might give better answers.


#### Task C: Write a SQL query that returns the top 5 customers by revenue.

**Status:** Model gave correct response. The query works and gives correct results.

The query model gave:
```sql
SELECT customer_id, customer_name, revenue
FROM customers
ORDER BY revenue DESC
LIMIT 5;
```
