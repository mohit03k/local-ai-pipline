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
| Speech-to-Text | faster-whisper | Medium, INT8 Float16, CUDA |
| LLM | Qwen 2.5 3B | Ollama local API |
| Text-to-Speech | Kokoro | `am_adam`, 24 kHz |

## GPU Test Results

**Test configuration:** GPU inference

| Metric | Result |
|---|---:|
| Input audio duration | 10 minutes |
| Total pipeline execution time | 114.76 seconds |
| Peak GPU memory usage | 2208 MiB |
| Execution mode | GPU |

The pipeline processed 10 minutes of audio in approximately 1 minute and 55 seconds, completing faster than real time.

## Execution

Start the Ollama server:

```bash
ollama serve
```

Run the pipeline:

```bash
python main.py
```

Make sure the required Ollama model has been downloaded:

```bash
ollama pull qwen2.5:3b
```

## Observations

- The complete pipeline successfully ran locally using the GPU.
- Intermediate outputs, including the transcript and summary, are saved for easier debugging and reproducibility.
- The final spoken summary is saved as `summary.wav`.

## Future Work

- Run the complete pipeline using CPU inference and compare execution time.
