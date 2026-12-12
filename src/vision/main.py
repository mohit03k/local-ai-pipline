import ollama, time

start = time.perf_counter()

r = ollama.chat(
    model="moondream:1.8b",
    messages=[
        {
            "role": "user",
            "content": "Describe this image. And give the total from this invoice",
            "images": ["./invoice_small.png"],
        }
    ],
    options={"temperature": 0, "num_ctx": 2048, "num_predict": 100},
)

elapsed = time.perf_counter() - start
print(repr(r["message"]["content"]))
print(r["eval_count"], r["done_reason"], f"{elapsed:.1f}s")
