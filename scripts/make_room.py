"""Opens room for the voice inside the music: lowers only the bands the voice is using, only while it speaks.
The music keeps its bass and its presence, and no longer has to be turned down so far (use duck 0.5-0.6 instead of 0.3).
Run with the video-studio venv python.
  python make_room.py <music.wav> <voice.wav> <out.wav> [--start 0] [--depth 9]
--start is the second of the video where the voice begins (minus the start of the music); --depth is the deepest cut in dB."""
import argparse
import json
import subprocess

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d
from scipy.signal import istft, stft

from lib.vs_env import ffmpeg

SR, WIN, HOP = 44100, 2048, 512
EDGES = np.array([180, 280, 420, 630, 950, 1400, 2100, 3200, 4800, 7200])  # speech lives here; below and above stay untouched


def load(path, channels):
    raw = subprocess.run([ffmpeg(), "-v", "error", "-i", str(path), "-ac", str(channels), "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, channels).astype(float)


def follow(x, up, down):
    """Fast towards a cut, slow back, so the music does not pump between syllables."""
    a, b = np.exp(-HOP / SR / up), np.exp(-HOP / SR / down)
    y = np.zeros_like(x)
    for i in range(1, len(x)):
        k = np.where(x[i] > y[i - 1], a, b)
        y[i] = k * y[i - 1] + (1 - k) * x[i]
    return y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("music")
    ap.add_argument("voice")
    ap.add_argument("out")
    ap.add_argument("--start", type=float, default=0)
    ap.add_argument("--depth", type=float, default=9)
    a = ap.parse_args()
    music, voice = load(a.music, 2), load(a.voice, 1)[:, 0]
    if not len(voice) or np.abs(voice).max() < 1e-3:
        ap.exit(1, "the voice file is silent: nothing to make room for\n")
    placed = np.zeros(len(music))
    s = int(max(0, a.start) * SR)
    v = voice[int(max(0, -a.start) * SR):][: max(0, len(music) - s)]
    placed[s:s + len(v)] = v
    kw = dict(fs=SR, nperseg=WIN, noverlap=WIN - HOP)
    f, _, V = stft(placed, **kw)
    _, _, M = stft(music.T, **kw)
    power = np.abs(V.T) ** 2
    bands = np.stack([power[:, (f >= lo) & (f < hi)].mean(axis=1) for lo, hi in zip(EDGES[:-1], EDGES[1:])], axis=1)
    centres = np.sqrt(EDGES[:-1] * EDGES[1:])
    # Speech loses ~3 dB per octave going up, but the ear needs the top to tell the consonants: weigh them evenly.
    level = 10 * np.log10(bands + 1e-14) + 3 * np.log2(centres / 500)
    top = np.percentile(level[level.max(axis=1) > level.max() - 40], 95)
    want = np.clip((level - (top - 24)) / 22, 0, 1) * a.depth  # full cut near the loudest bands, none 24 dB under them
    want = maximum_filter1d(want, 9, axis=0)  # opens ~50 ms before the word
    cut = follow(want, 0.03, 0.25)
    x = np.concatenate([[np.log(EDGES[0] * 0.75)], np.log(centres), [np.log(EDGES[-1] * 1.4)]])
    gain = np.stack([np.interp(np.log(np.maximum(f, 1)), x, np.concatenate([[0], row, [0]])) for row in cut])
    _, y = istft(M * 10 ** (-gain.T / 20)[None], **kw)
    y = y.T[: len(music)]
    peak = np.abs(y).max()
    sf.write(a.out, y / max(1, peak / 0.99), SR, subtype="PCM_16")
    busy = cut.max(axis=1) > 1
    print(json.dumps({"out": a.out, "voice_share": round(float(busy.mean()), 2),
                      "mean_cut_db": [round(float(c), 1) for c in (cut[busy].mean(axis=0) if busy.any() else np.zeros(len(centres)))],
                      "bands_hz": [int(c) for c in centres]}))


if __name__ == "__main__":
    main()
