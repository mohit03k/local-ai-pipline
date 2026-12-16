## Preview

[![Demo GIF](./assets/pipeline.gif)](https://www.loom.com/share/68777001ba994eef998e76717a21b044)
[Watch the pipeline demo](https://www.loom.com/share/68777001ba994eef998e76717a21b044)

## Setup

The pipeline uses faster-whisper (Small, INT8), Qwen2.5 3B through Ollama, and
Kokoro-82M. Inference runs locally. Internet access is needed initially to download
dependencies and model files.

Requirements: Python 3.12, Ollama, and an NVIDIA GPU with a working driver for the
default GPU run. The GPU experiments used an RTX 3050 laptop with 4 GB VRAM.

**Note:** For a CPU-only run, see [Run the pipeline](#run-the-pipeline).

From the repository root, create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install torch faster-whisper kokoro soundfile numpy requests "av<19"
python -m pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"
```

On Ubuntu/Debian, install the speech and audio system dependencies:

```bash
sudo apt-get install espeak-ng libsndfile1
```

Install Ollama, then start its local server in a separate terminal if it isn't
already running:

```bash
ollama serve
```

Download the summary model:

```bash
ollama pull qwen2.5:3b
```

Whisper and Kokoro download their required model files on first use. Initial
downloads and model loading can make the first run slower than subsequent runs.

## Run the pipeline

With the virtual environment active, run from the pipeline directory so the
script's relative input and output paths resolve correctly:

```bash
cd src/pipeline
python pipeline.py
```

The script reads the included 10-minute `The_Art_of_Finding_Businesses_to_Buy.mp3`
from the repository root, then transcribes it, generates five key points and
action items, and converts the summary to speech. It prints each stage's elapsed
time and the total time.

Outputs are saved in `src/pipeline/`: `transcript_small.txt`, `summary.txt`, and
`summary.wav`. Running the script again overwrites these outputs.

For a CPU-only run, change the three stage calls in `src/pipeline/pipeline.py` to
`audio_to_transcript(whisper_model_size, "int8", "cpu")`,
`transcript_to_summary(summary_prompt, cpu=True)`, and
`summary_to_audio(device="cpu")`. Update the printed results heading to CPU,
then run the same command. Device selection currently requires editing these
calls; there is no command-line device flag.

See the [pipeline results](./src/pipeline/README.md) for CPU/GPU benchmarks and
larger-model experiments.

## Results

### Individual model tests

| Model | Device | Time taken | VRAM used | Quality notes |
|---|---|---|---|---|
| STT — Whisper Small | RTX 3050 (4 GB) | 30.6s | 824 (MiB) | Successful transcription; misrecognized "Sourcely AI". |
| STT — Whisper Medium | RTX 3050 (4 GB) | 71s | 1430 (MiB) | Similar quality to Small on this clear audio; also misrecognized "Sourcely AI". |
| Text LLM — Qwen2.5 3B | RTX 3050 (4 GB) | 11.5s; 76.6 tokens/sec | 2308 (MiB) | Generated five key points and an action-items section. |
| Coding model — Qwen2.5-Coder 3B | RTX 3050 (4 GB) | A: 5.744s; B: 3.947s; C: 2.448s | 2156 (MiB) | 2/3 passed: CSV and SQL passed; bug fix retained the negative-total bug. |
| Vision model — Qwen2.5-VL 3B | RTX 3050 (4 GB) | 16.3s | 2844 (MiB) | Extracted JSON matched the invoice after image resizing. |
| Vision model — Moondream 1.8B | RTX 3050 (4 GB) | 2.1s | 2174 (MiB) | 1/5 checks correct; JSON generation failed, and caption output gave the wrong company and total. |
| TTS — Kokoro-82M | RTX 3050 (4 GB) | 4.4s | 1068 (MiB) | Clear and understandable, but somewhat synthetic; chunks combined into one WAV. |

VRAM values are observed peaks from `nvidia-smi`.
The coding row shows the highest peak across its three tasks. LLM tokens/sec
measures output generation speed; response times include loading and prompt processing.

Detailed model tests:

- [Speech-to-text results](./src/stt/Readme.md)
- [Text LLM results](./src/llm/Readme.md)
- [Coding model results](./src/coding-model/Readme.md)
- [Vision model results](./src/vision/Readme.md)
- [Text-to-speech results](./src/tts/Readme.md)

### CPU vs GPU pipeline

| Metric | CPU only | GPU |
|---|---|---|
| STT time (s) | 166.83s | 50.14s |
| LLM time (s) | 86.94s | 16.67s |
| TTS time (s) | 49.16s | 10.37s |
| Total time (s) | 302.93s | 77.18s |
| Peak GPU memory observed (MiB) | No GPU usage observed | 3515 (MiB) |

- [Detailed pipeline results](./src/pipeline/README.md#cpu-vs-gpu-comparison)

The largest model tested was Qwen2.5 14B, running at 2.99 tokens/sec with partial
CPU/GPU offloading because it exceeded the laptop's 4 GB VRAM. See the
[larger-model experiments](./src/pipeline/README.md#larger-model-experiment).

## What broke, what I fixed, and what's next

### What broke and how I fixed it

- **CPU inference:** Initially, my Ollama model was still using the GPU even when I intended to run the pipeline on CPU. GPU allocation wasn't being disabled as expected through the OpenAI-compatible endpoint. I switched to Ollama's native `/api/chat` endpoint and used `num_gpu: 0`. I then verified that no GPU usage was observed during the CPU run.
- **TTS output:** Kokoro generated multiple audio chunks, so I added logic to combine them into one `summary.wav`.
- **GPU memory:** I released the Whisper model after transcription to free up memory before the next stages.

### What I learned

- Models larger than VRAM can still run using CPU/GPU offloading, but they're slower.
- Measuring each stage helps identify performance bottlenecks.

### What's next

- Add better error handling and logging.
- Test more models and quantization settings.
