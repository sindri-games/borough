"""Borough's sounds, made from sine waves: a tock for each cell of street and
ten plucks, one key, for homes springing up.

    python3 tools/sounds.py      # writes assets/sounds/*.wav
"""
import math
import struct
import wave
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "sounds"
RATE = 22050
SCALE = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21]


def write(name, seconds, voice):
    count = int(RATE * seconds)
    frames = b"".join(struct.pack("<h", round(max(-1, min(1, voice(i / RATE))) * 32000)) for i in range(count))
    with wave.open(str(OUT / f"{name}.wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(frames)


def pluck(note):
    pitch = 262 * 2 ** (note / 12)

    def voice(t):
        body = sum(math.sin(math.tau * pitch * n * t) / n ** 2 * (-1) ** (n // 2) for n in (1, 3, 5))
        tail = min(1, (0.5 - t) / 0.05)
        return 0.7 * min(1, t / 0.006) * math.exp(-t * 9) * tail * body
    return voice


def tock(t):
    # A falling knock: 320 Hz sinking to 130 in a sixteenth of a second.
    k = math.log(130 / 320) / 0.06
    phase = 320 * (math.exp(k * min(t, 0.06)) - 1) / k + 130 * max(0, t - 0.06)
    return 0.8 * min(1, t / 0.002) * math.exp(-t * 50) * math.sin(math.tau * phase)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    write("tock", 0.12, tock)
    for i, note in enumerate(SCALE):
        write(f"pluck-{i}", 0.5, pluck(note))
