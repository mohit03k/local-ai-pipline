import time
import ctypes
import sys
from pathlib import Path
from faster_whisper import WhisperModel

AUDIO = "../../The_Art_of_Finding_Businesses_to_Buy.mp3"


def load_nvidia_libs():  # use this default loader function, other wise  u would have to export="" lib on every new terminal session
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


# transcribe("small", "float16")

# using medium model with int8_float16. means. store the model weights in half(int8) so memory can load it. but processes/math is done
# float 16 int to preserve accuracy
transcribe(
    "medium", "int8_float16"
)  # for first time . this will download the whipser model from HF. so it might take some time
