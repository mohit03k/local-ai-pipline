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
- **Device:** GPU
- **Compute type:** float16
- **Audio duration:** 10 minutes

<u>Whisper</u>: `Whisper is Speech-to-text model released by OpenAI. It's a transformer encoder-decoder model. It was trained on 680,000 hours of audio, making it work well on messy real world audio.` 

<u>faster-whipser</u>: `A python library built on top of CTranslate2, on optimized inference engine. Supports Int8 and fp16 quantization, with lower memory usage. It only supports Nvidia CUDA and CPU unlike Whisper.cpp which supports cross platforms like Apple silicon, AMD/INTEL.`

## Benchmark Results

| Metric | Result |
|---|---:|
| Processing time | 30.6 seconds |
| Audio duration | 600 seconds / 10 minutes |
| Real-time factor | 0.05x |
| Baseline VRAM | 646 MiB |
| Peak VRAM observed | 824 MiB |
| Post-run VRAM | 792 MiB |

<small>Note: Real-time factor - measures transcription speed as the ratio of processing time to audio duration.  Below 1.0 means that in 1 second of real-world time, it processes more than 1 second of spoken audio.</small>

## Notes

- Transcription completed successfully.
- Peak VRAM was observed using `nvidia-smi`.
- VRAM readings represent total GPU memory usage.

