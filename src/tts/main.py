from kokoro import KPipeline
import soundfile as sf
from pathlib import Path
import numpy as np
import time

text = Path("../llm/spoken_summary.txt").read_text(encoding="utf-8")
pipeline = KPipeline(lang_code="a")

output_dir = Path("outputs")
output_dir.mkdir(exist_ok=True)

generator = pipeline(text, voice="am_adam")

start = time.perf_counter()
for i, (gs, ps, audio) in enumerate(generator):
    # i is chunk number
    # gs - text from this chunk
    # ps - phonemes from this chunk
    # audio contains audio sample
    print(i, gs)
    sf.write(output_dir / f"{i}.wav", audio, 24000)  # type: ignore

generation_time = time.perf_counter() - start

print(f"TTS generation time: {generation_time:.2f} seconds")

# Combine all generated chunks. into one audio
files = sorted(output_dir.glob("*.wav"), key=lambda f: int(f.stem))

audio_chunks = []
for file in files:
    data, sr = sf.read(file)
    audio_chunks.append(data)

combined = np.concatenate(audio_chunks)
sf.write("summary.wav", combined, sr)  # type: ignore

print("Combined audio saved to summary.wav")
