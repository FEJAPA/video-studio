"""Sounds made for the picture: one track with every cue on its exact moment.
Run with the video-studio venv python.
  python foley.py <job>/foley.json <job>/foley.wav --duration 22.6
foley.json is a list of {"do": <sound>, "at": <second or "word" or "word#2">, "plus": 0.1, "v": 0.5, ...}. A word is looked up in the
captions.json next to it, so the sound follows the voice when it is recorded again. Sounds and their options:
  motor  d          belt or machine running for d seconds      thud   f=70 r=0.12     something heavy lands (lower f = bigger)
  beep   f=920 d=.07 machine beep                              bell   f=1318 r=0.3    soft bell; two in a row make a public address chime
  slide  a=400 b=900 d=.2 pitch that runs up or down           air    d=0.4           something passes; its peak is in the middle
  click             small switch or lock                       hum    d=1 f=110       electric field
In timeline.json: {"src": "foley.wav", "at": 0, "volume": 0.3}."""
import argparse
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

import lib.vs_env  # noqa: F401  accents in the console, short errors

SR = 44100
rng = np.random.default_rng(3)


def secs(d):
    return np.arange(int(SR * d)) / SR


def noise(d, lo, hi):
    x = sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), rng.standard_normal(int(SR * d)))
    return x / np.abs(x).max()


def burst(d, lo, hi, r):
    return noise(d, lo, hi) * np.minimum(1, secs(d) / 0.001) * np.exp(-secs(d) / r)


def motor(d=1.0):
    t = secs(d)
    teeth = np.maximum(0, np.sin(2 * np.pi * 13 * t)) ** 12
    x = 0.5 * noise(d, 60, 260) + 0.25 * np.sin(2 * np.pi * 58 * t) + 0.3 * teeth * noise(d, 900, 3500)
    return x * np.minimum(1, t / 0.12) * np.clip((d - t) / 0.1, 0, 1)


def beep(f=920, d=0.07):
    t = secs(d + 0.12)
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(6 * np.pi * f * t)) * np.minimum(1, t / 0.003) * np.where(t < d, 1, np.exp(-(t - d) / 0.03))


def bell(f=1318, r=0.3):
    t = secs(r * 4)
    return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * b / r) for k, a, b in ((1, 1, 1), (2, 0.35, 1.6), (3.01, 0.15, 2.6))) * np.minimum(1, t / 0.004)


def thud(f=70, r=0.12):
    t = secs(0.6)
    return np.sin(2 * np.pi * f * (t + 0.1 * (1 - np.exp(-t / 0.03)))) * np.exp(-t / r) * np.minimum(1, t / 0.002) + 0.5 * burst(0.6, 300, 2500, 0.025)


def slide(a=400, b=900, d=0.2):
    t = secs(d)
    return np.sin(2 * np.pi * np.cumsum(a * (b / a) ** (t / d)) / SR) * np.sin(np.pi * t / d) ** 0.7


def air(d=0.4):
    return noise(d, 500, 5000) * np.sin(np.pi * secs(d) / d) ** 2.5


def click():
    return burst(0.09, 1500, 7000, 0.02)


def hum(d=1.0, f=110):
    t = secs(d)
    return np.sin(2 * np.pi * f * t) * np.sin(np.pi * t / d) * (1 + 0.4 * np.sin(2 * np.pi * 27 * t))


SOUNDS = {f.__name__: f for f in (motor, beep, bell, thud, slide, air, click, hum)}


def when(at, words):
    if not isinstance(at, str):
        return float(at)
    word, _, nth = at.partition("#")
    bare = lambda s: s.lower().strip('.,:;!?"“”')
    hits = [w["start"] for w in words if bare(w["text"]) == bare(word)]
    if len(hits) < int(nth or 1):
        raise SystemExit(f'"{at}" is not in captions.json')
    return hits[int(nth or 1) - 1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cues")
    ap.add_argument("out")
    ap.add_argument("--duration", type=float, required=True)
    a = ap.parse_args()
    cap = Path(a.cues).with_name("captions.json")
    words = json.loads(cap.read_text(encoding="utf-8-sig")) if cap.exists() else []
    mix = np.zeros(int(SR * a.duration))
    for c in json.loads(Path(a.cues).read_text(encoding="utf-8-sig")):
        c = dict(c)
        do, v = c.pop("do"), c.pop("v", 0.5)
        if do not in SOUNDS:
            raise SystemExit(f"unknown sound {do}: use {', '.join(SOUNDS)}")
        opts = {k: q for k, q in c.items() if k not in ("at", "plus")}
        known = SOUNDS[do].__code__.co_varnames[:SOUNDS[do].__code__.co_argcount]
        if set(opts) - set(known) or "at" not in c:
            raise SystemExit(f"{do} at {c.get('at', '?')}: its options are {', '.join(('at', 'plus', 'v', *known))}")
        x, i = SOUNDS[do](**opts) * v, int(max(0, when(c["at"], words) + c.get("plus", 0)) * SR)
        x = x[: max(0, len(mix) - i)]
        mix[i:i + len(x)] += x
    mix = np.tanh(mix * 1.1) * 0.8
    sf.write(a.out, np.stack([mix, mix], 1), SR)
    print(json.dumps({"out": a.out, "peak": round(float(np.abs(mix).max()), 2)}))


if __name__ == "__main__":
    main()
