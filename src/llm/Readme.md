# Local LLM – Summarization

## Implementation
- **Model:** Qwen 2.5 3B (`qwen2.5:3b`)
- **Task:** Summarize the STT transcript into key points and action items.


<small>The pulled is actually quantized Q4 (Q4_K_M) model. As 3B for consumer machines would be harder to load and run </small>

## Benchmark Results

### Ollama CLI

| Metric | Result |
|---|---:|
| Total duration | 7.99s |
| Model load duration | 1.10ms |
| Output tokens | 514 |
| Evaluation duration | 6.84s |
| Tokens/sec | 75.19 |
| VRAM usage | 2160 MiB |

### Python API

| Metric | Result |
|---|---:|
| Total duration | 11.5s |
| Output tokens | 518 |
| Tokens/sec | 76.6 |
| VRAM usage | 2308 MiB |

## Notes
- Both methods produced similar output lengths and inference speeds.
- VRAM readings are peak GPU memory usage observed during inference.
