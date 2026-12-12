from pathlib import Path
import soundfile as sf
import numpy as np
import sys
import ctypes
from faster_whisper import WhisperModel
from kokoro import KPipeline
import time, requests


ENDPOINT = "http://localhost:11434/v1/chat/completions"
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
    model = WhisperModel(size, device="cuda", compute_type=compute_type)

    segments, info = model.transcribe(AUDIO, vad_filter=True, beam_size=5)

    parts = []
    for s in segments:  # work happens here
        parts.append(s.text.strip())

    text = " ".join(parts)  # join all genreated text into one

    with open(f"transcript_{size}.txt", "w", encoding="utf-8") as f:
        f.write(text)

    del model  # free vram.


def transcript_to_summary(prompt):
    response = requests.post(
        ENDPOINT,
        json={
            "model": "qwen2.5:3b",
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"num_ctx": 8192, "temperature": 0.3},
        },
    ).json()

    content = response["choices"][0]["message"]["content"]

    Path("summary.txt").write_text(content, encoding="utf-8")

    return content


def summary_to_audio():
    output_dir = Path("outputs")  # defines the path. For multiple .wav chunk audio
    output_dir.mkdir(exist_ok=True)  # actually created the path. doesnt crash if exists

    pipeline = KPipeline(lang_code="a")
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


start = time.perf_counter()
# 1. create transcript
audio_to_transcript("medium", "int8_float16")

# 2. generate summary
transcript = open("./transcript_medium.txt", encoding="utf-8").read()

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

summary = transcript_to_summary(summary_prompt)

# 3. generate spoken summary

summary_to_audio()
end = time.perf_counter() - start

print("time took:", end)
