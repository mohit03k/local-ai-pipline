import time, requests


def chat(prompt, temperature=0.3):
    r = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": "qwen2.5:3b",
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"num_ctx": 8192, "temperature": temperature},
        },
    ).json()
    return r


transcript = open("../stt/transcript_medium.txt", encoding="utf-8").read()

# 1- Summary
summary_prompt = f"""Summarize this transcript into:
    1. Exactly 5 key points
2. A list of action items (write "None" if there are none)

Transcript:
    {transcript}"""

start = time.perf_counter()
response_1 = chat(summary_prompt)
elapsed1 = time.perf_counter() - start
summary = response_1["message"]["content"]
open("summary.txt", "w", encoding="utf-8").write(summary)

tps = response_1["eval_count"] / (response_1["eval_duration"] / 1e9)
print(summary)
print(
    f"\nSummary: {response_1['eval_count']} tokens at {tps:.1f} tok/s, {elapsed1:.1f}s"
)

# 2 - Converte summary to spoken script. for tts (kokoro).

spoken_prompt = f"""
Rewrite this summary as a short spoken script for a listener.
Plain sentences only. No markdown, no bullets, no symbols, no numbering.
Say "Point one", "Point two" and so on. Write "5 to 10 percent" instead of "5-10%".
End with the action items, or say "There are no action items.

Summary:
    {summary}
"""

start = time.perf_counter()
response_2 = chat(spoken_prompt, temperature=0.2)
elapsed2 = time.perf_counter() - start
spoken = response_2["message"]["content"]
open("spoken_summary.txt", "w", encoding="utf-8").write(spoken)

print("\n--- Spoken version ---")
print(spoken)
print(f"\nSpoken rewrite: {elapsed2:.1f}s")
