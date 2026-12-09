import time

from faster_whisper import WhisperModel

AUDIO = "../../The_Art_of_Finding_Businesses_to_Buy.mp3"


def transcribe(size, compute_type, device="cuda"):
    # load the model
    model = WhisperModel(size, device=device, compute_type=compute_type)

    start = time.perf_counter()
    # vad filter to deal with silent space between voice and model doesnt fill with junk text instead
    segments, info = model.transcribe(AUDIO, vad_filter=True, beam_size=3)
    parts = []
    for s in segments:  # work happens here
        parts.append(s.text.strip())

    text = " ".join(parts)  # join all genreated text into one
    elapsed = time.perf_counter() - start
    real_time_factor = elapsed / info.duration
    print(f"{size} | {compute_type} | {device}")
    print(f"  language: {info.language}, audio: {info.duration:.0f}s")
    print(f"  time: {elapsed:.1f}s")
    print(f"Real-time factor: {real_time_factor:.2f}x")

    with open(f"transcript_{size}.txt", "w", encoding="utf-8") as f:
        f.write(text)

    del model  # free vram.


transcribe("small", "float16")
