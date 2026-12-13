from pathlib import Path
import gc
import torch
import soundfile as sf
import numpy as np
import sys
import ctypes
from faster_whisper import WhisperModel
from kokoro import KPipeline
import time, requests


ENDPOINT = "http://localhost:11434/api/chat"  # using this endpoint since on OpenaAi compatible api "num_option " maybe not applied, hence it was gpu vram.
AUDIO = "../../The_Art_of_Finding_Businesses_to_Buy.mp3"


def load_nvidia_libs():  # use this default loader function to load cuda libs, other wise  u would have to export="" lib on every new terminal session
    if sys.platform != "linux":
        return
    try:
        import nvidia.cublas.lib
        import nvidia.cudnn.lib

        for mod in (nvidia.cublas.lib, nvidia.cudnn.lib):
            for path_str in mod.__path__:
                for so_file in sorted(Path(path_str).glob("*.so*")):
                    try:
                        ctypes.CDLL(str(so_file), mode=ctypes.RTLD_GLOBAL)
                    except OSError:
                        pass
    except ImportError:
        pass


load_nvidia_libs()


def audio_to_transcript(size, compute_type, device="cuda"):
    model = WhisperModel(size, device=device, compute_type=compute_type)

    segments, info = model.transcribe(AUDIO, vad_filter=True, beam_size=5)

    parts = []
    for s in segments:  # work happens here
        parts.append(s.text.strip())

    text = " ".join(parts)  # join all genreated text into one

    with open(f"transcript_{size}.txt", "w", encoding="utf-8") as f:
        f.write(text)

    del model  # free vram.
    gc.collect()
    torch.cuda.empty_cache()


def transcript_to_summary(prompt, cpu: bool = False):
    response = requests.post(
        ENDPOINT,
        json={
            "model": "qwen2.5:3b",
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {
                "num_ctx": 8192,
                "temperature": 0.3,
                **(
                    {"num_gpu": 0} if cpu else {}
                ),  # "num_gpu": 0, Forces 0 layers onto the GPU
            },
        },
    ).json()

    content = response["message"]["content"]

    Path("summary.txt").write_text(content, encoding="utf-8")

    return content


def summary_to_audio(device="cuda"):
    output_dir = Path("outputs")  # defines the path. For multiple .wav chunk audio
    output_dir.mkdir(exist_ok=True)  # actually created the path. doesnt crash if exists
    for file in output_dir.glob("*.wav"):
        file.unlink()
    pipeline = KPipeline(lang_code="a", device=device)
    summary_text = Path("./summary.txt").read_text(encoding="utf-8")
    generator = pipeline(summary_text, voice="am_adam")

    for i, (gs, phonemes, audio) in enumerate(generator):
        # gs - text from this chunk
        # ps - phonemes. smallest unit of sound, distinguish one word with another
        # audio contains audio sample for this chunk
        print(i, gs)
        sf.write(output_dir / f"{i}.wav", audio, 24000)  # type: ignore

    # finds all file in output_dir and sorts them. so audio order doesnt get messed up
    files = sorted(output_dir.glob("*.wav"), key=lambda f: int(f.stem))

    audio_chunks = []
    for file in files:
        # data is numpy array contains audio wave form (floating point numbers)
        data, sample_rate = sf.read(file)
        audio_chunks.append(data)

    # multiple array into one single consec array
    combined = np.concatenate(audio_chunks)
    sf.write("summary.wav", combined, sample_rate)  # type: ignore


whisper_model_size = "small"

total_start = time.perf_counter()
start = time.perf_counter()
# 1. speech-to-text
audio_to_transcript(whisper_model_size, "int8", "cuda")
stt_time = time.perf_counter() - start
print(f"STT completed in {stt_time:.2f} seconds")

# 2. generate summary
transcript = Path(f"./transcript_{whisper_model_size}.txt").read_text(encoding="utf-8")

summary_prompt = f"""
Summarize the following transcript into exactly 5 key points
and a list of action items.

Requirements:
    - Use plain, complete sentences suitable for spoken audio.
- No Markdown, bullets, symbols, or numbered lists.
- Start each key point with "Point one", "Point two", and so on.
- Write percentages as words, e.g. "5 to 10 percent".
- At the end, include the action items.
- If there are no action items, say "There are no action items."

Transcript:
    {transcript}
"""
start = time.perf_counter()
# summary = transcript_to_summary(summary_prompt, True) # use cpu
summary = transcript_to_summary(summary_prompt)
llm_time = time.perf_counter() - start
print(f"LLM completed in {llm_time:.2f} seconds")

# 3. Text-to speech
start = time.perf_counter()
summary_to_audio()  # default uses gpu
tts_time = time.perf_counter() - start
print(f"TTS completed in {tts_time:.2f} seconds")

total_time = time.perf_counter() - total_start
# print("\n--- CPU Pipeline Results ---")
print("\n--- GPU Pipeline Results ---")
print(f"STT time:   {stt_time:.2f} seconds")
print(f"LLM time:   {llm_time:.2f} seconds")
print(f"TTS time:   {tts_time:.2f} seconds")
print(f"Total time: {total_time:.2f} seconds")
