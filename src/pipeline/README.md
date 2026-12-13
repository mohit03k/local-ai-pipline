# End-to-End AI Pipeline

## Overview

This task connects the individual components into a single local AI pipeline:

1. **Audio → Transcript:** Transcribes the input audio using faster-whisper.
2. **Transcript → Summary:** Generates exactly 5 key points and action items using Qwen 2.5 3B through Ollama.
3. **Summary → Audio:** Converts the generated summary into speech using Kokoro TTS.

All inference runs locally without relying on external AI APIs.

## Implementation

| Component | Model / Library | Configuration |
|---|---|---|
| Speech-to-Text | faster-whisper | Small, INT8, CUDA (GPU) / Small, INT8, CPU |
| LLM | Qwen 2.5 3B | Ollama local API |
| Text-to-Speech | Kokoro | `am_adam`, 24 kHz |

## GPU Test Results

**Test configuration:** GPU

| Metric | Result |
|---|---:|
| Input audio duration | 10 minutes |
| Whisper model | Small, INT8 |
| STT time | 50.14 seconds |
| LLM time | 16.67 seconds |
| TTS time | 10.37 seconds |
| Total pipeline execution time | 77.18 seconds |
| Peak GPU memory observed | 3515 MiB |

The GPU pipeline processed 10 minutes of audio in approximately 1 minute and 17 seconds, completing faster than real time.

## CPU Test Results

**Test configuration:** CPU-only

| Metric | Result |
|---|---:|
| Input audio duration | 10 minutes |
| Whisper model | Small, INT8 |
| LLM | Qwen 2.5 3B, CPU |
| TTS | Kokoro, CPU |
| STT time | 166.83 seconds |
| LLM time | 86.94 seconds |
| TTS time | 49.16 seconds |
| Total pipeline execution time | 302.93 seconds |
| Peak Python process RAM (RSS) | 2.47 GiB |
| GPU usage | No GPU usage observed |

The CPU pipeline processed 10 minutes of audio in approximately 5 minutes and 3 seconds.

## CPU vs GPU Comparison

Both tests used the same Whisper model and quantization configuration, making this a more consistent comparison of CPU and GPU execution.

| Metric | CPU | GPU |
|---|---:|---:|
| STT | 166.83s | 50.14s |
| LLM | 86.94s | 16.67s |
| TTS | 49.16s | 10.37s |
| **Total** | **302.93s** | **77.18s** |

The GPU pipeline completed approximately **3.93 times faster** than the CPU pipeline.

**Memory measurement notes:**
- CPU RAM is the peak of the Python process. It does not include Ollama's separate process.
- GPU memory is the total usage reported by `nvidia-smi`, so it may include memory used by other applications and system processes.
- No GPU usage was observed during the CPU-only test.

## Execution

Make sure Ollama is installed and the required model has been downloaded:

```bash
ollama pull qwen2.5:3b
```

Start the Ollama server if it is not already running:

```bash
ollama serve
```

Run the pipeline:

```bash
python pipeline.py
```
or

```bash
python3 pipeline.py

```

## Observations

- The complete pipeline successfully ran locally using both CPU and GPU.
- GPU significantly reduced execution time across all three stages.
- Outputs, including the transcript and summary, are saved for easier debugging and reproducibility.
- The final spoken summary is saved as `summary.wav`.
- Peak GPU memory observed during the GPU run was 3515 MiB, which is close to the laptop's 4 GB VRAM capacity.


## Larger Model Experiment

To explore the limits of the laptop's 4 GB VRAM, tested larger versions of Qwen 2.5 using Ollama.

| Metric | Qwen 2.5 7B | Qwen 2.5 14B |
|---|---:|---:|
| Model size | 5.2 GB | 10.0 GB |
| Processor allocation | 55% CPU / 45% GPU | 77% CPU / 23% GPU |
| Peak GPU memory observed | 2294 MiB | 2272 MiB |
| Generation speed | 8.04 tokens/second | 2.99 tokens/second |
| Result | Successful | Successful |

Both models ran despite exceeding the laptop's 4 GB VRAM capacity. Ollama automatically distributed model execution between the CPU and GPU through 
partial GPU offloading.

The 14B model required more CPU offloading, which reduced generation speed from 8.04 to 2.99 tokens per second compared to the 7B model.

**Observation:** The largest model I successfully tested was Qwen 2.5 14B. It ran with partial GPU offloading, demonstrating that models larger than available VRAM can still run on the laptop, although at a lower generation speed.
