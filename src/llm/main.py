import time, requests

transcript = open("../stt/transcript_medium.txt", encoding="utf-8").read()

prompt = f"""Summarize this transcript into:
    1. Exactly 5 key points
2. A list of action items (write "None" if there are none)

Transcript:
    {transcript}"""


start = time.perf_counter()
r = requests.post(
    "http://localhost:11434/api/chat",  # ollama native endpoint
    json={
        "model": "qwen2.5:3b",
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "options": {"num_ctx": 8192, "temperature": 0.3},
    },
).json()
elapsed = time.perf_counter() - start

print(r["message"]["content"])
tps = r["eval_count"] / (r["eval_duration"] / 1e9)
print(f"\nGenerated {r['eval_count']} tokens at {tps:.1f} tokens/sec")
print(f"total time: {elapsed:.1f}s")
