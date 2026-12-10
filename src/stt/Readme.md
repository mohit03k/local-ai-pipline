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

<u>Whisper</u>: `Whisper is Speech-to-text model released by OpenAI. It's a transformer encoder-decoder model. It was trained on 680,000 hours of audio, making it work well on messy real world audio.` 

<u>faster-whipser</u>: `A python library built on top of CTranslate2, on optimized inference engine. Supports Int8 and fp16 quantization, with lower memory usage. It only supports Nvidia CUDA and CPU unlike Whisper.cpp which supports cross platforms like Apple silicon, AMD/INTEL.`

## Benchmark Results

### Whipser Small

- **Library:** faster-whisper
- **Model:** Whisper Small
- **Device:** GPU
- **Compute type:** float16
- **Audio duration:** 10 minutes



| Metric | Result |
|---|---:|
| Processing time | 30.6 seconds |
| Audio duration | 600 seconds or 10 minutes |
| Real-time factor | 0.05x |
| Baseline VRAM | 0 MiB |
| Peak VRAM observed | 824 MiB |

<small>Note: Real-time factor - measures transcription speed as the ratio of processing time to audio duration.  Below 1.0 means that in 1 second of real-world time, it processes more than 1 second of spoken audio.</small>

### Whipser Medium

- **Library:** faster-whisper
- **Model:** Whisper Medium 
- **Device:** GPU
- **Compute type:** int8_float16
- **Audio duration:** 10 minutes

`int8_float16`: Model weights are quantized to 8-bit integers. Computations use 16-bit floating-point where applicable. Using float16 with medium would bit hard for 4gb VRAM so use quantized model .

| Metric | Result |
|---|---:|
| Processing time | 71 seconds |
| Audio duration | 600 seconds or 10 minutes |
| Real-time factor | 0.12x |
| Baseline VRAM | 0 MiB |
| Peak VRAM observed | 1430 MiB |

#### Notes

- Transcription completed successfully.
- Peak VRAM was observed using `nvidia-smi`.
- The quality of output text was almost similar in both, maybe because the provided
  audio was clear with less bg noise. However both model failed to get "sourcely
  AI" word correctly.


