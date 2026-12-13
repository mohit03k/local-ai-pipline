import ollama, time
from pathlib import Path

start = time.perf_counter()

r = ollama.chat(
    model="qwen2.5vl:3b",
    messages=[
        {
            "role": "user",
            "content": (
                "Extract this invoice as JSON with company_name, date, line_items "
                "(description, quantity, unit_price, amount), subtotal, tax, and total. "
                "Copy the values as shown. Use null for missing fields; do not guess."
            ),
            "images": [str(Path(__file__).with_name("invoice_small.png"))],
        }
    ],
    format="json",
    options={"temperature": 0, "num_ctx": 2048, "num_predict": 1024},
)

elapsed = time.perf_counter() - start
print(r["message"]["content"])
print(r["eval_count"], r["done_reason"], f"{elapsed:.1f}s")
