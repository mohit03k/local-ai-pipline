# Speech-to-Text (STT)

## Requirements

# GPU execute requires these two libs

- cuBLAS 12
- cuDNN

You can install it through 

```bash
pip install nvidia-cublas-cu12 nvidia-cudnn-cu12==9.*

```

Also i received some `av` lib version error so u might have to downgrade it if u
encounter that error:


```bash
pip install "av<19"

```

## Implementation

- **Library:** faster-whisper
- **Model:** Whisper Small
- **Device:** NVIDIA CUDA
- **Compute type:** float16
- **Audio duration:** 10 minutes

## Benchmark Results

| Metric | Result |
|---|---:|
| Processing time | 30.6 seconds |
| Audio duration | 600 seconds |
| Real-time factor | 0.05x |
| Baseline VRAM | 646 MiB |
| Peak total VRAM observed | 824 MiB |
| Post-run VRAM | 792 MiB |

## Notes

- Transcription completed successfully.
- Peak VRAM was observed using `nvidia-smi`.
- VRAM readings represent total GPU memory usage, not isolated process allocation.
- Transcription quality will be evaluated separately.

