#!/usr/bin/env python3
"""Procedural instrumental music beds for short vertical videos (numpy only).

Usage:
    python music.py <out.wav> --duration 30 --mood hype [--bpm 128] [--seed 7]

Moods: hype, tech, chill, dramatic, upbeat, mystery.

Writes a 16-bit stereo 44.1 kHz WAV of exactly the requested duration (with a
1.5 s fade-out) and <out.wav>.beats.json with {bpm, beats, bars} (seconds) so an
editor can cut on the beat. Everything is synthesized; nothing is sampled.
Output is deterministic for a given (mood, bpm, duration, seed).

The bed is mixed to sit under a voice: about -17 dBFS RMS, peak below -1 dBFS,
synths low-passed.
"""
import argparse
import json
import math
import os
import sys
import wave
import zlib

import numpy as np

import lib.vs_env  # noqa: F401  accents in the console, short errors

SR = 44100
FADE_OUT = 1.5
TARGET_RMS_DB = -17.0
PEAK_CEIL = 10 ** (-1.2 / 20)

MOODS = {
    "hype": 128,
    "tech": 112,
    "chill": 88,
    "dramatic": 76,
    "upbeat": 118,
    "mystery": 90,
}

CHORDS = {
    "min": [0, 3, 7],
    "maj": [0, 4, 7],
    "m7": [0, 3, 7, 10],
    "M7": [0, 4, 7, 11],
    "dom7": [0, 4, 7, 10],
    "m9": [0, 3, 7, 10, 14],
    "M9": [0, 4, 7, 11, 14],
    "d9": [0, 4, 7, 10, 14],
    "dim7": [0, 3, 6, 9],
    "sus2": [0, 2, 7],
    "add9": [0, 4, 7, 14],
}


# --------------------------------------------------------------------------
# DSP helpers
# --------------------------------------------------------------------------
def tvec(n):
    return np.arange(n) / SR


def mtof(m):
    return 440.0 * 2.0 ** ((m - 69.0) / 12.0)


def fft_filter(x, lo=None, hi=None, order=2):
    """Zero-phase Butterworth-shaped filter in the frequency domain (1-D or (n, 2))."""
    if x.ndim == 2:
        return np.stack([fft_filter(x[:, c], lo, hi, order) for c in range(x.shape[1])], axis=1)
    n = len(x)
    size = 1 << max(1, (n - 1).bit_length())
    spec = np.fft.rfft(x, size)
    f = np.fft.rfftfreq(size, 1 / SR)
    h = np.ones_like(f)
    if hi:
        h = h / np.sqrt(1 + (f / hi) ** (2 * order))
    if lo:
        h = h / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * order))
    return np.fft.irfft(spec * h, size)[:n]


def fftconv(x, ir):
    n = len(x) + len(ir) - 1
    size = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[:n]


def env(n, a=0.004, r=0.02, tau=None):
    """Attack ramp, optional exponential decay, release ramp at the end."""
    t = tvec(n)
    e = np.minimum(1.0, t / max(a, 1e-4))
    if tau:
        e = e * np.exp(-t / tau)
    rn = min(int(r * SR), n)
    if rn > 0:
        e[n - rn:] *= np.linspace(1.0, 0.0, rn)
    return e


def sat(x, drive):
    return np.tanh(drive * x) / np.tanh(drive)


# band-limited wavetables ----------------------------------------------------
_TABN = 4096
_KS = [1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128]
_TABLES = {}


def _table(kind, K):
    key = (kind, K)
    if key not in _TABLES:
        k = np.arange(1, K + 1)
        if kind == "saw":
            w = 1.0 / k
        else:  # square: odd harmonics
            w = np.where(k % 2 == 1, 1.0 / k, 0.0)
        # smooth taper over the top 30% of harmonics to avoid a brick-wall ring
        edge = max(1.0, 0.7 * K)
        taper = np.where(k <= edge, 1.0, np.cos(0.5 * np.pi * (k - edge) / max(K - edge + 1, 1)) ** 2)
        ph = 2 * np.pi * np.arange(_TABN) / _TABN
        tab = (np.sin(np.outer(k, ph)) * (w * taper)[:, None]).sum(axis=0)
        tab = tab / (np.max(np.abs(tab)) + 1e-12)
        _TABLES[key] = np.concatenate([tab, tab[:1]])
    return _TABLES[key]


def k_for(f, cutoff):
    k = max(1, min(128, int(cutoff / max(f, 1.0))))
    best = 1
    for q in _KS:
        if q <= k:
            best = q
    return best


def osc(freq, n, kind="saw", K=16, phase0=0.0):
    tab = _table(kind, K)
    ph = (phase0 + freq * np.arange(n) / SR) % 1.0
    idx = ph * _TABN
    i0 = idx.astype(np.int64)
    fr = idx - i0
    return tab[i0] * (1.0 - fr) + tab[i0 + 1] * fr


def stamp(buf, x, t, gain=1.0, pan=0.0):
    i = int(round(t * SR))
    if i < 0:  # note starts before 0 (pre-roll): drop the part before the start
        x = x[-i:]
        i = 0
    if i >= len(buf) or len(x) == 0:
        return
    m = min(len(x), len(buf) - i)
    if m <= 0:
        return
    if x.ndim == 1:
        ang = (pan + 1.0) * np.pi / 4.0
        buf[i:i + m, 0] += x[:m] * gain * math.cos(ang) * math.sqrt(2)
        buf[i:i + m, 1] += x[:m] * gain * math.sin(ang) * math.sqrt(2)
    else:
        buf[i:i + m] += x[:m] * gain


# --------------------------------------------------------------------------
# Instruments (each returns a numpy array; the caller stamps it into a stem)
# --------------------------------------------------------------------------
class Voices:
    def __init__(self, rng):
        self.rng = rng
        self.cache = {}

    def noise(self, n):
        return self.rng.standard_normal(n)

    # ---- drums (cached templates) ----
    def kick(self, kind="hard"):
        key = ("kick", kind)
        if key in self.cache:
            return self.cache[key]
        if kind == "hard":
            f0, f1, tp, dec, dur, click, drive = 150.0, 46.0, 0.032, 0.17, 0.40, 0.22, 1.7
        elif kind == "tight":
            f0, f1, tp, dec, dur, click, drive = 170.0, 52.0, 0.022, 0.09, 0.22, 0.30, 1.6
        elif kind == "soft":
            f0, f1, tp, dec, dur, click, drive = 105.0, 48.0, 0.03, 0.10, 0.30, 0.0, 1.2
        else:  # "deep"
            f0, f1, tp, dec, dur, click, drive = 95.0, 38.0, 0.05, 0.30, 0.8, 0.12, 1.4
        n = int(dur * SR)
        t = tvec(n)
        f = f1 + (f0 - f1) * np.exp(-t / tp)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / dec) * np.minimum(1.0, t / 0.0015)
        if click:
            m = int(0.004 * SR)
            c = fft_filter(self.noise(m), lo=2500) * np.exp(-tvec(m) / 0.0012)
            y[:m] += click * c / (np.std(c) + 1e-12) * 0.35
        y = sat(y, drive)
        if kind == "soft":
            y = fft_filter(y, hi=2500)
        y[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
        self.cache[key] = y
        return y

    def clap(self, variant=0):
        key = ("clap", variant)
        if key in self.cache:
            return self.cache[key]
        n = int(0.30 * SR)
        y = np.zeros(n)
        for off, amp in ((0.0, 1.0), (0.011, 0.85), (0.022, 0.8)):
            m = int(0.014 * SR)
            b = self.noise(m) * np.exp(-tvec(m) / 0.004)
            s = int(off * SR)
            y[s:s + m] += amp * b
        m = n - int(0.03 * SR)
        y[int(0.03 * SR):] += 0.55 * self.noise(m) * np.exp(-tvec(m) / 0.07)
        y = fft_filter(y, lo=900, hi=6000, order=2)
        y = y / (np.max(np.abs(y)) + 1e-12)
        y[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
        self.cache[key] = y
        return y

    def snare(self, kind="tight", variant=0):
        key = ("snare", kind, variant)
        if key in self.cache:
            return self.cache[key]
        dec, tone_f, lp = (0.07, 200.0, 9000) if kind == "tight" else (0.11, 175.0, 5500)
        n = int(0.28 * SR)
        t = tvec(n)
        nz = fft_filter(self.noise(n), lo=1200, hi=lp, order=2) * np.exp(-t / dec)
        tone = np.sin(2 * np.pi * np.cumsum(tone_f * (0.9 + 0.1 * np.exp(-t / 0.03))) / SR) * np.exp(-t / 0.05)
        y = nz / (np.std(nz[:2000]) + 1e-12) * 0.6 + tone * 0.9
        y = y / (np.max(np.abs(y)) + 1e-12)
        y *= np.minimum(1.0, t / 0.001)
        y[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
        self.cache[key] = y
        return y

    def hat(self, open_=False, variant=0):
        key = ("hat", open_, variant)
        if key in self.cache:
            return self.cache[key]
        dur = 0.22 if open_ else 0.06
        tau = 0.06 if open_ else 0.012
        n = int(dur * SR)
        y = fft_filter(self.noise(n), lo=7000, hi=12500, order=3) * np.exp(-tvec(n) / tau)
        y = y / (np.max(np.abs(y)) + 1e-12)
        y *= np.minimum(1.0, tvec(n) / 0.0008)
        y[-int(0.005 * SR):] *= np.linspace(1, 0, int(0.005 * SR))
        self.cache[key] = y
        return y

    def tick(self, variant=0):
        key = ("tick", variant)
        if key in self.cache:
            return self.cache[key]
        n = int(0.03 * SR)
        y = fft_filter(self.noise(n), lo=3500, hi=8000, order=2) * np.exp(-tvec(n) / 0.004)
        y = y / (np.max(np.abs(y)) + 1e-12)
        y *= np.minimum(1.0, tvec(n) / 0.0005)
        self.cache[key] = y
        return y

    def tom(self, f=110.0):
        key = ("tom", f)
        if key in self.cache:
            return self.cache[key]
        n = int(0.7 * SR)
        t = tvec(n)
        fr = f * (0.62 + 0.38 * np.exp(-t / 0.06))
        y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.24) * np.minimum(1.0, t / 0.002)
        m = int(0.01 * SR)
        y[:m] += 0.25 * fft_filter(self.noise(m), lo=1500) * np.exp(-tvec(m) / 0.003) / 3.0
        y = fft_filter(sat(y, 1.4), hi=2500)
        y[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
        self.cache[key] = y
        return y

    def crash(self):
        if "crash" in self.cache:
            return self.cache["crash"]
        n = int(1.6 * SR)
        y = fft_filter(self.noise(n), lo=3500, hi=11000, order=2) * np.exp(-tvec(n) / 0.45)
        y = y / (np.max(np.abs(y)) + 1e-12)
        y *= np.minimum(1.0, tvec(n) / 0.002)
        y[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
        self.cache["crash"] = y
        return y

    def impact(self):
        if "impact" in self.cache:
            return self.cache["impact"]
        n = int(2.4 * SR)
        t = tvec(n)
        f = 34.0 + 90.0 * np.exp(-t / 0.08)
        ph = 2 * np.pi * np.cumsum(f) / SR
        y = (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.exp(-t / 0.55) * np.minimum(1.0, t / 0.003)
        tail = fft_filter(self.noise(n), hi=1200, order=2) * np.exp(-t / 0.5)
        y = y + 0.5 * tail / (np.std(tail) + 1e-12) * np.std(y[: int(0.3 * SR)]) * 0.5
        y = sat(y / np.max(np.abs(y)), 1.5)
        y[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
        self.cache["impact"] = y
        return y

    def riser(self, dur):
        """Noise swept upward by weighting octave bands, plus a rising tone."""
        n = int(dur * SR)
        t = tvec(n)
        centers = 300.0 * 2.0 ** np.arange(0, 6)  # 300 Hz .. 9.6 kHz
        sweep = 300.0 * (9000.0 / 300.0) ** (t / dur)
        y = np.zeros(n)
        for fc in centers:
            band = fft_filter(self.noise(n), lo=fc / 1.4, hi=fc * 1.4, order=2)
            band = band / (np.std(band) + 1e-12)
            g = np.exp(-0.5 * ((np.log2(fc) - np.log2(sweep)) / 0.9) ** 2)
            y += band * g
        y = y / (np.std(y) + 1e-12)
        f = 220.0 * (1760.0 / 220.0) ** (t / dur)
        tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6
        out = (0.8 * y + tone) * (t / dur) ** 2
        out[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
        return fft_filter(out, hi=8000, order=1)

    # ---- tonal voices ----
    def pluck(self, f, dur, k_hi=24, k_lo=3, tau_b=0.07, tau_a=0.18, kind="saw"):
        n = int(dur * SR)
        t = tvec(n)
        hi = osc(f, n, kind, k_for(f, k_hi))
        lo = osc(f, n, kind, k_for(f, k_lo))
        a = np.exp(-t / tau_b)
        return (a * hi + (1 - a) * lo) * env(n, 0.002, 0.03, tau_a)

    def pad(self, f, dur, cutoff=1500.0, att=0.5, rel=0.6, det=0.0055):
        n = int(dur * SR)
        K = k_for(f, cutoff)
        ph = self.rng.uniform(0, 1, 4)
        l = osc(f * (1 - det), n, "saw", K, ph[0]) + 0.6 * osc(f * (1 + det * 0.4), n, "saw", K, ph[1])
        r = osc(f * (1 + det), n, "saw", K, ph[2]) + 0.6 * osc(f * (1 - det * 0.4), n, "saw", K, ph[3])
        e = np.minimum(1.0, tvec(n) / att)
        rn = min(int(rel * SR), n)
        e[n - rn:] *= np.linspace(1.0, 0.0, rn) ** 1.5
        return np.stack([l, r], axis=1) * e[:, None] * 0.6

    def bass(self, f, dur, cutoff=700.0, sub=0.8, tau=None, kind="saw"):
        n = int(dur * SR)
        K = k_for(f, cutoff)
        y = osc(f, n, kind, K) * 0.55 + sub * np.sin(2 * np.pi * f * tvec(n))
        return y * env(n, 0.004, 0.025, tau)

    def sine_bass(self, f, dur):
        n = int(dur * SR)
        t = tvec(n)
        y = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
        return sat(y * 0.8, 1.3) * env(n, 0.01, 0.06)

    def epiano(self, f, dur):
        n = int(max(dur, 0.2) * SR)
        t = tvec(n)
        out = np.zeros((n, 2))
        for ch, det in ((0, 0.9983), (1, 1.0017)):
            ff = f * det
            idx = 1.1 * np.exp(-t / 0.35) + 0.12
            ph = 2 * np.pi * ff * t
            y = np.sin(ph + idx * np.sin(ph))
            y += 0.12 * np.sin(2 * np.pi * ff * 7.0 * t + 0.5) * np.exp(-t / 0.04)
            y *= 1.0 + 0.08 * np.sin(2 * np.pi * 4.6 * t + ch)
            out[:, ch] = y
        e = env(n, 0.004, 0.12, 1.0 + dur * 0.6)
        return out * e[:, None] * 0.7

    def bell(self, f, dur=1.2):
        n = int(dur * SR)
        t = tvec(n)
        idx = 2.2 * np.exp(-t / 0.22) + 0.15
        y = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * 3.5 * t))
        return y * env(n, 0.002, 0.08, dur / 4.0)

    def drone(self, f, dur, wob=0.25):
        n = int(dur * SR)
        t = tvec(n)
        y = np.sin(2 * np.pi * f * t) + 0.45 * osc(f * 1.003, n, "saw", k_for(f, 260.0)) + 0.3 * np.sin(4 * np.pi * f * t)
        y *= 1.0 + wob * np.sin(2 * np.pi * 0.17 * t)
        e = np.minimum(1.0, t / 1.2)
        rn = min(int(1.2 * SR), n)
        e[n - rn:] *= np.linspace(1, 0, rn)
        return y * e * 0.7


def reverb(rng, x, secs, mix, damp=4500.0, predelay=0.012):
    """Convolution reverb with decaying noise IR, decorrelated per channel. Returns wet only."""
    n = int(secs * SR)
    t = tvec(n)
    pd = int(predelay * SR)
    wet = np.zeros_like(x, dtype=np.float64)
    for ch in range(2):
        ir = rng.standard_normal(n) * np.exp(-t * 6.9 / secs)
        ir = fft_filter(ir, hi=damp, order=1)
        ir /= np.sqrt(np.sum(ir ** 2)) + 1e-12
        ir = np.concatenate([np.zeros(pd), ir])
        wet[:, ch] = fftconv(x[:, ch].astype(np.float64), ir)[: len(x)]
    return wet * mix


# --------------------------------------------------------------------------
# Song context
# --------------------------------------------------------------------------
class Ctx:
    def __init__(self, mood, bpm, duration, rng):
        self.mood = mood
        self.bpm = float(bpm)
        self.rng = rng
        self.spb = 60.0 / self.bpm
        self.s16 = self.spb / 4.0
        self.bar_len = self.spb * 4.0
        self.n = int(round(duration * SR))
        self.bars = int(math.ceil(duration / self.bar_len)) + 1
        self.len = self.n + int(3.0 * SR)
        self.v = Voices(rng)
        self.stems = {k: np.zeros((self.len, 2), dtype=np.float32)
                      for k in ("drums", "bass", "harm", "lead", "fx")}
        self.kicks = []
        self.build_plan()

    def build_plan(self):
        self.role, self.pos, self.fill, self.start, self.sec = [], [], [], [], []
        last = self.bars - 1
        for b in range(self.bars):
            if b < 2:
                role, sec = "intro", 0
            elif self.bars >= 7 and b >= self.bars - 2:
                role, sec = "outro", (b - 2) // 8
            else:
                sec = (b - 2) // 8
                role = "main" if sec % 2 == 0 else "var"
            p = (b - 2) % 8
            self.role.append(role)
            self.sec.append(sec)
            self.pos.append(p)
            self.fill.append(role in ("main", "var") and (p == 7 or b == self.bars - 3))
            self.start.append(b >= 2 and p == 0 and role != "outro")

    def t(self, bar, step, swing=0.0):
        s = bar * 16 + step
        tt = s * self.s16
        if step % 2 == 1:
            tt += swing * self.s16
        return tt

    def chord_notes(self, key, off, kind, lo=53, hi=77):
        root = key + off
        while root < lo:
            root += 12
        while root >= lo + 12:
            root -= 12
        notes = [root + i for i in CHORDS[kind]]
        return [m - 12 if m > hi else m for m in notes]

    def bass_midi(self, key, off):
        m = key + off
        while m < 29:
            m += 12
        while m > 40:
            m -= 12
        return m

    def kick(self, bar, step, gain=1.0, kind="hard"):
        t = self.t(bar, step)
        stamp(self.stems["drums"], self.v.kick(kind), t, gain * 0.6)
        self.kicks.append(t)

    def hum(self, amount=0.006):
        return self.rng.uniform(-amount, amount)


def pick_chord(prog, bpc, pos):
    return prog[(pos // bpc) % len(prog)]


# --------------------------------------------------------------------------
# Moods
# --------------------------------------------------------------------------
def mood_hype(c):
    key = 57  # A minor
    main = [(0, "min"), (8, "maj"), (3, "maj"), (10, "maj")]
    var = [(0, "min"), (5, "min"), (8, "maj"), (7, "maj")]
    d, b_, h, l, fx = (c.stems[k] for k in ("drums", "bass", "harm", "lead", "fx"))
    for b in range(c.bars):
        role = c.role[b]
        prog = var if role == "var" else main
        off, kind = pick_chord(prog, 1, c.pos[b])
        notes = c.chord_notes(key, off, kind)
        light = role in ("intro", "outro")
        bm = c.bass_midi(key, off)
        # kick: four on the floor (bar 0 only hats/pad, to keep the intro light)
        for s in ((0, 4, 8, 12) if b >= 1 else (8, 12)):
            c.kick(b, s, 1.0)
        # hats on the offbeats, ghost 16ths in the variation
        for s in (2, 6, 10, 14):
            stamp(d, c.v.hat(True), c.t(b, s), 0.20, 0.25)
        if role == "var":
            for s in (1, 3, 5, 7, 9, 11, 13, 15):
                stamp(d, c.v.hat(False), c.t(b, s), 0.09, -0.3)
        elif role == "main":
            for s in (0, 8):
                stamp(d, c.v.hat(False), c.t(b, s), 0.10, -0.2)
        if not light:
            for s in (4, 12):
                stamp(d, c.v.clap(), c.t(b, s), 0.55)
                stamp(d, c.v.snare("tight"), c.t(b, s), 0.22)
        if c.start[b]:
            stamp(fx, c.v.crash(), c.t(b, 0), 0.22)
        if c.fill[b]:
            for i, s in enumerate(range(8, 16)):
                stamp(d, c.v.snare("tight"), c.t(b, s), 0.12 + 0.07 * i)
            r = c.v.riser(2 * c.spb)
            stamp(fx, r, c.t(b, 8), 0.22)
        # off-beat saw bass
        if b >= 1:
            steps = [2, 6, 10, 14] if role != "var" else [2, 3, 6, 10, 11, 14]
            for s in steps:
                f = mtof(bm) * (2.0 if (s in (3, 11)) else 1.0)
                stamp(b_, c.v.bass(f, c.s16 * 1.8, 650.0, 0.9, 0.12), c.t(b, s), 0.7)
        # chord pad underneath
        for m in notes:
            stamp(h, c.v.pad(mtof(m), c.bar_len + 0.1, 1400.0, 0.25, 0.3), c.t(b, 0), 0.07)
        # plucky stabs
        if role != "outro":
            steps = [0, 3, 6, 10] if role != "var" else [0, 3, 6, 8, 10, 14]
            if role == "intro":
                steps = [0, 6]
            for s in steps:
                for m in notes:
                    stamp(h, c.v.pluck(mtof(m), 0.20, 3200.0, 500.0, 0.06, 0.12), c.t(b, s), 0.10, c.rng.uniform(-0.35, 0.35))
        # variation lead: minor-pentatonic plucks
        if role == "var":
            pent = [0, 3, 5, 7, 10]
            for s in (0, 2, 3, 6, 8, 10, 11, 14):
                m = key + 12 + off + pent[int(c.rng.integers(0, 5))]
                stamp(l, c.v.pluck(mtof(m), 0.2, 4500.0, 700.0, 0.08, 0.14), c.t(b, s), 0.12, c.rng.uniform(-0.5, 0.5))
    return dict(duck=0.55, rel=0.16, rev_h=(0.9, 0.12), rev_l=(0.9, 0.15),
                gains=dict(drums=1.0, bass=0.75, harm=1.0, lead=0.9, fx=0.8), lp=7500.0, lp_synth=6000.0)


def mood_tech(c):
    key = 52  # E minor
    main = [(0, "min"), (8, "M7"), (3, "M7"), (10, "maj")]
    var = [(0, "min"), (5, "min"), (8, "M7"), (10, "maj")]
    d, b_, h, l, fx = (c.stems[k] for k in ("drums", "bass", "harm", "lead", "fx"))
    pattern = [0, 1, 2, 3, 2, 1, 2, 3, 0, 1, 2, 4, 3, 2, 1, 2]
    for b in range(c.bars):
        role = c.role[b]
        prog = var if role == "var" else main
        off, kind = pick_chord(prog, 1, c.pos[b])
        base = c.chord_notes(key, off, kind, lo=55, hi=70)
        tones = base + [m + 12 for m in base] + [base[0] + 24]
        bm = c.bass_midi(key, off)
        for s in ((0, 4, 8, 12) if b >= 1 else (8, 12)):
            c.kick(b, s, 0.95, "tight")
        if role in ("main", "var"):
            for s in (4, 12):
                stamp(d, c.v.snare("tight"), c.t(b, s), 0.45)
            stamp(d, c.v.tick(), c.t(b, 10), 0.25, 0.4)
        vel = [1.0, 0.35, 0.65, 0.35]
        for s in range(16):
            open_ = role == "var" and s == 14
            stamp(d, c.v.hat(open_), c.t(b, s), (0.12 if not open_ else 0.16) * vel[s % 4], 0.2 if s % 2 else -0.2)
        if c.start[b]:
            stamp(fx, c.v.crash(), c.t(b, 0), 0.16)
        if c.fill[b]:
            stamp(fx, c.v.riser(c.bar_len), c.t(b, 0), 0.20)
        # sub bass: long notes
        if b >= 1:
            for s, ln in ((0, 7), (8, 6)):
                stamp(b_, c.v.sine_bass(mtof(bm), c.s16 * ln), c.t(b, s), 0.8)
            if role == "var":
                stamp(b_, c.v.sine_bass(mtof(bm + 12), c.s16 * 2), c.t(b, 14), 0.5)
        # pads
        for m in base:
            stamp(h, c.v.pad(mtof(m), c.bar_len + 0.5, 1100.0, 0.6, 0.7), c.t(b, 0) - 0.05, 0.09)
        # 16th arpeggio with ping-pong echoes
        arp_gain = 0.5 if role == "intro" else 1.0
        if role == "outro":
            arp_gain = 0.6
        for s in range(16):
            idx = pattern[s] + (1 if role == "var" and s >= 8 else 0)
            m = tones[idx % len(tones)]
            cut = 2600.0 if role != "var" else 4200.0
            note = c.v.pluck(mtof(m), 0.17, cut, 500.0, 0.05, 0.10, "saw")
            acc = 1.0 if s % 4 == 0 else 0.7
            t0 = c.t(b, s)
            stamp(l, note, t0, 0.17 * arp_gain * acc, -0.25)
            stamp(l, note, t0 + 3 * c.s16, 0.07 * arp_gain * acc, 0.6)
            stamp(l, note, t0 + 6 * c.s16, 0.035 * arp_gain * acc, -0.6)
        # futuristic bell blips
        if role == "var":
            for s in (6, 14):
                m = base[2] + 24
                stamp(l, c.v.bell(mtof(m), 0.9), c.t(b, s), 0.06, 0.4)
    return dict(duck=0.35, rel=0.14, rev_h=(1.2, 0.18), rev_l=(0.8, 0.16),
                gains=dict(drums=0.95, bass=0.85, harm=1.0, lead=1.0, fx=0.8), lp=9000.0, lp_synth=6500.0)


def mood_chill(c):
    key = 48  # C major, ii-V-I-vi
    main = [(2, "m9"), (7, "d9"), (0, "M9"), (9, "m9")]
    var = [(5, "M9"), (4, "m7"), (2, "m9"), (7, "d9")]
    d, b_, h, l, fx = (c.stems[k] for k in ("drums", "bass", "harm", "lead", "fx"))
    sw = 0.32
    pent = [0, 2, 4, 7, 9]
    for b in range(c.bars):
        role = c.role[b]
        prog = var if role == "var" else main
        off, kind = pick_chord(prog, 1, c.pos[b])
        notes = c.chord_notes(key, off, kind, lo=55, hi=76)
        bm = c.bass_midi(key, off)
        if role != "intro" or b == 1:
            for s, g in ((0, 1.0), (7, 0.55), (10, 0.8)):
                c.kick(b, s, g * 0.95, "soft")
        if role in ("main", "var", "outro") or b == 1:
            for s in (4, 12):
                stamp(d, c.v.snare("soft"), c.t(b, s) + c.hum(0.004), 0.5 if role != "outro" else 0.35)
        for s in range(0, 16, 2):
            g = 0.16 if s % 4 == 0 else 0.10
            stamp(d, c.v.hat(False), c.t(b, s, sw) + c.hum(0.004), g * (0.85 + 0.3 * c.rng.random()), 0.15)
        if role == "var":
            for s in (3, 7, 11, 15):
                stamp(d, c.v.hat(False), c.t(b, s, sw), 0.06, -0.2)
            stamp(d, c.v.hat(True), c.t(b, 14), 0.10, 0.3)
        # warm electric piano: strummed chords
        for step, dur, g in ((0, 1.9, 0.19), (10, 0.9, 0.14)):
            if role == "outro" and step == 10:
                continue
            for i, m in enumerate(notes):
                t0 = c.t(b, step, sw) + i * 0.014 + c.hum(0.004)
                stamp(h, c.v.epiano(mtof(m), dur * c.spb), t0, g * (0.9 + 0.2 * c.rng.random()), -0.2 + 0.14 * i)
        # bass
        if role != "intro" or b == 1:
            stamp(b_, c.v.sine_bass(mtof(bm), 1.8 * c.spb), c.t(b, 0), 0.9)
            if role != "outro":
                stamp(b_, c.v.sine_bass(mtof(bm + (7 if kind != "M9" else 0)), 0.9 * c.spb), c.t(b, 10, sw), 0.6)
        # sparse melody in the variation
        if role == "var":
            for s in (2, 6, 11):
                if c.rng.random() < 0.7:
                    m = key + 24 + pent[int(c.rng.integers(0, 5))]
                    stamp(l, c.v.epiano(mtof(m), 0.6 * c.spb), c.t(b, s, sw), 0.10, 0.4)
    # vinyl: hiss plus crackle
    n = c.len
    hiss = fft_filter(c.rng.standard_normal(n), lo=700, hi=4800, order=1)
    hiss = 0.012 * hiss / (np.std(hiss) + 1e-12)
    crackle = np.zeros(n)
    k = int(n / SR * 7)
    idx = c.rng.integers(0, n - 200, k)
    amp = c.rng.uniform(0.2, 1.0, k) * np.where(c.rng.random(k) < 0.15, 1.5, 0.5)
    for i, a in zip(idx, amp):
        crackle[i:i + 60] += a * (c.rng.standard_normal(60) * np.exp(-np.arange(60) / 8.0))
    crackle = fft_filter(crackle, lo=1500, hi=7000, order=1) * 0.03
    fx[:, 0] += (hiss + crackle).astype(np.float32)
    fx[:, 1] += (np.roll(hiss, 3000) + np.roll(crackle, 1700)).astype(np.float32)
    return dict(duck=0.12, rel=0.12, rev_h=(1.3, 0.16), rev_l=(1.0, 0.18),
                gains=dict(drums=0.95, bass=0.8, harm=1.0, lead=0.9, fx=1.0), lp=6200.0, lp_synth=4800.0, sat=1.25)


def mood_dramatic(c):
    key = 48  # C minor
    main = [(0, "min"), (8, "maj"), (3, "maj"), (10, "maj")]
    var = [(0, "min"), (5, "min"), (8, "maj"), (7, "maj")]
    d, b_, h, l, fx = (c.stems[k] for k in ("drums", "bass", "harm", "lead", "fx"))
    for b in range(c.bars):
        role = c.role[b]
        prog = var if role == "var" else main
        off, kind = pick_chord(prog, 2, c.pos[b])
        notes = c.chord_notes(key, off, kind, lo=48, hi=72)
        bm = c.bass_midi(key, off)
        if c.pos[b] % 2 == 0 or b == 0:
            span = 2 * c.bar_len + 0.9
            # a chord spans two bars
            for m in notes:
                stamp(h, c.v.pad(mtof(m), span, 1300.0, 0.9, 1.0, 0.007), c.t(b, 0) - 0.3, 0.10)
            stamp(h, c.v.pad(mtof(notes[0] - 12), span, 700.0, 1.0, 1.0, 0.004), c.t(b, 0) - 0.3, 0.14)
            if role == "var":
                for m in notes[:3]:
                    stamp(l, c.v.pad(mtof(m + 12), span, 1800.0, 1.2, 1.2, 0.009), c.t(b, 0) - 0.4, 0.045)
        # low pulses
        if role != "intro" or b == 1:
            for s in range(0, 16, 2):
                g = 0.55 if s % 8 else 0.8
                if role == "outro":
                    g *= 0.6
                stamp(b_, c.v.bass(mtof(bm), c.s16 * 1.6, 220.0, 1.0, 0.12), c.t(b, s), g * (0.7 if s % 4 else 1.0))
        # big hit every 2 bars
        if role in ("main", "var") and c.pos[b] % 2 == 0:
            stamp(d, c.v.impact(), c.t(b, 0), 1.0)
            c.kicks.append(c.t(b, 0))
            stamp(fx, c.v.crash(), c.t(b, 0), 0.10)
        if b == 1:
            stamp(d, c.v.tom(80.0), c.t(b, 0), 0.9)
        if role == "var":
            for s, f in ((8, 110.0), (10, 98.0), (12, 90.0)):
                stamp(d, c.v.tom(f), c.t(b, s), 0.55, -0.3 + 0.3 * (s - 8) / 4)
        if c.fill[b]:
            stamp(fx, c.v.riser(c.bar_len), c.t(b, 0), 0.30)
            for s in range(8, 16, 2):
                stamp(d, c.v.tom(120.0 - 4 * (s - 8)), c.t(b, s), 0.25 + 0.05 * (s - 8))
        # sparse piano-like notes in the variation
        if role == "var":
            for s in (0, 8):
                m = notes[int(c.rng.integers(0, len(notes)))] + 24
                stamp(l, c.v.bell(mtof(m), 1.6), c.t(b, s), 0.06, 0.5 if s else -0.5)
    return dict(duck=0.30, rel=0.25, rev_h=(2.2, 0.28), rev_l=(2.0, 0.30),
                gains=dict(drums=1.0, bass=0.85, harm=1.0, lead=1.0, fx=0.9), lp=8000.0, lp_synth=5000.0)


def mood_upbeat(c):
    key = 48  # C major
    main = [(0, "maj"), (7, "maj"), (9, "min"), (5, "maj")]
    var = [(5, "maj"), (7, "maj"), (4, "min"), (9, "min")]
    d, b_, h, l, fx = (c.stems[k] for k in ("drums", "bass", "harm", "lead", "fx"))
    melody = [4, 2, 0, 2, 4, 4, 4, None, 2, 2, 2, None, 4, 7, 7, None]
    for b in range(c.bars):
        role = c.role[b]
        prog = var if role == "var" else main
        off, kind = pick_chord(prog, 1, c.pos[b])
        notes = c.chord_notes(key, off, kind, lo=55, hi=77)
        bm = c.bass_midi(key, off)
        kick_steps = [0, 4, 8, 12] if role in ("main", "var") else [0, 8]
        for s in (kick_steps if b >= 1 else (8, 12)):
            c.kick(b, s, 0.9, "tight")
        if role in ("main", "var", "outro") and b >= 1:
            for s in (4, 12):
                stamp(d, c.v.clap(), c.t(b, s), 0.5)
        for s in range(0, 16, 2):
            stamp(d, c.v.hat(s % 4 == 2 and role == "var"), c.t(b, s), 0.13 if s % 4 else 0.09, 0.2)
        if role in ("main", "var"):
            for s in range(1, 16, 2):
                stamp(d, c.v.tick(), c.t(b, s), 0.05, -0.3)
        if c.start[b]:
            stamp(fx, c.v.crash(), c.t(b, 0), 0.16)
        if c.fill[b]:
            for s in range(10, 16):
                stamp(d, c.v.snare("tight"), c.t(b, s), 0.10 + 0.05 * (s - 10))
        # bouncy bass: root / octave
        if b >= 1:
            pat = [(0, 0), (3, 12), (6, 0), (8, 0), (11, 12), (14, 7)]
            for s, o in pat:
                if role == "outro" and s > 8:
                    continue
                stamp(b_, c.v.bass(mtof(bm + o), c.s16 * 2.0, 900.0, 0.8, 0.10), c.t(b, s), 0.75)
        # bright plucks
        steps = [0, 6, 10] if role != "intro" else [0]
        if role == "var":
            steps = [0, 3, 6, 10, 12]
        if role != "outro":
            for s in steps:
                for m in notes:
                    stamp(h, c.v.pluck(mtof(m), 0.24, 5200.0, 900.0, 0.07, 0.13), c.t(b, s), 0.09, c.rng.uniform(-0.4, 0.4))
        for m in notes:
            stamp(h, c.v.pad(mtof(m), c.bar_len + 0.1, 1800.0, 0.2, 0.25), c.t(b, 0), 0.05)
        if role == "var":
            for s, deg in enumerate(melody):
                if deg is None:
                    continue
                m = key + 24 + [0, 2, 4, 5, 7, 9, 11, 12][deg]
                stamp(l, c.v.pluck(mtof(m), 0.2, 6000.0, 1200.0, 0.08, 0.15, "sq"), c.t(b, s), 0.07, 0.3)
    return dict(duck=0.40, rel=0.13, rev_h=(0.9, 0.12), rev_l=(0.9, 0.14),
                gains=dict(drums=1.0, bass=0.8, harm=1.0, lead=1.0, fx=0.8), lp=9000.0, lp_synth=7500.0)


def mood_mystery(c):
    key = 45  # A minor / diminished colours
    main = [(0, "min"), (2, "dim7"), (7, "dom7"), (0, "min")]
    var = [(0, "min"), (1, "maj"), (11, "dim7"), (7, "dom7")]
    d, b_, h, l, fx = (c.stems[k] for k in ("drums", "bass", "harm", "lead", "fx"))
    for b in range(c.bars):
        role = c.role[b]
        prog = var if role == "var" else main
        off, kind = pick_chord(prog, 2, c.pos[b])
        notes = c.chord_notes(key, off, kind, lo=57, hi=81)
        bm = c.bass_midi(key, off)
        if c.pos[b] % 2 == 0 or b == 0:
            span = 2 * c.bar_len + 1.2
            stamp(b_, c.v.drone(mtof(bm - 0), span, 0.3), c.t(b, 0) - 0.4, 0.8)
            for m in notes[:3]:
                stamp(h, c.v.pad(mtof(m), span, 700.0, 1.3, 1.3, 0.004), c.t(b, 0) - 0.4, 0.05)
        # ticking hats
        for s in (0, 4, 8, 12):
            stamp(d, c.v.tick(), c.t(b, s), 0.30 if s == 0 else 0.20, -0.3)
        if role in ("main", "var"):
            for s in (2, 6, 10, 14):
                stamp(d, c.v.tick(1), c.t(b, s), 0.10, 0.35)
            if role == "var":
                for s in range(1, 16, 2):
                    if c.rng.random() < 0.3:
                        stamp(d, c.v.tick(), c.t(b, s), 0.08, c.rng.uniform(-0.7, 0.7))
        # soft heartbeat
        if role != "intro" or b == 1:
            c.kick(b, 0, 0.7, "soft")
            if role in ("main", "var"):
                c.kick(b, 7, 0.4, "soft")
        # sparse bells
        nb = 1 if role in ("main", "outro") else (2 if role == "var" else 0)
        for _ in range(nb):
            s = int(c.rng.choice([2, 6, 8, 10, 13]))
            m = notes[int(c.rng.integers(0, len(notes)))] + 12 + 12 * int(c.rng.integers(0, 2))
            t0 = c.t(b, s)
            note = c.v.bell(mtof(m), 1.3)
            stamp(l, note, t0, 0.09, c.rng.uniform(-0.5, 0.5))
            stamp(l, note, t0 + 0.75 * c.spb, 0.04, c.rng.uniform(-0.8, 0.8))
        if c.fill[b]:
            stamp(fx, c.v.riser(c.bar_len), c.t(b, 0), 0.15)
        if c.start[b] and c.sec[b] > 0:
            stamp(d, c.v.tom(70.0), c.t(b, 0), 0.7)
    return dict(duck=0.2, rel=0.2, rev_h=(2.4, 0.30), rev_l=(2.4, 0.38),
                gains=dict(drums=0.9, bass=0.8, harm=1.0, lead=1.0, fx=0.8), lp=7500.0, lp_synth=5200.0)


MOOD_FUNCS = {
    "hype": mood_hype, "tech": mood_tech, "chill": mood_chill,
    "dramatic": mood_dramatic, "upbeat": mood_upbeat, "mystery": mood_mystery,
}


# --------------------------------------------------------------------------
# Mixdown
# --------------------------------------------------------------------------
def duck_curve(c, depth, rel):
    g = np.ones(c.len, dtype=np.float32)
    m = int(rel * 5 * SR)
    tmpl = (1.0 - depth * np.exp(-tvec(m) / rel)).astype(np.float32)
    # short attack so the dip does not click
    a = int(0.004 * SR)
    tmpl[:a] = np.linspace(1.0, tmpl[a], a)
    for t in c.kicks:
        i = int(round(t * SR))
        if i >= c.len:
            continue
        e = min(c.len, i + m)
        g[i:e] = np.minimum(g[i:e], tmpl[: e - i])
    return g


def mixdown(c, cfg):
    rng = c.rng
    st = c.stems
    duck = duck_curve(c, cfg["duck"], cfg["rel"])
    st["bass"] *= duck[:, None]
    st["harm"] *= duck[:, None] ** 0.8
    lps = cfg["lp_synth"]
    for k in ("bass", "harm", "lead"):
        st[k] = fft_filter(st[k].astype(np.float64), hi=lps, order=2).astype(np.float32)
    st["bass"] = fft_filter(st["bass"].astype(np.float64), lo=28, order=2).astype(np.float32)
    wet_h = reverb(rng, st["harm"], cfg["rev_h"][0], cfg["rev_h"][1])
    wet_l = reverb(rng, st["lead"], cfg["rev_l"][0], cfg["rev_l"][1])
    g = dict(cfg["gains"])
    # spectral balance: keep sub energy from swamping the chords and plucks
    g["bass"] *= 0.5
    g["harm"] *= 1.6
    g["lead"] *= 1.6
    mix = (st["drums"] * g["drums"] + st["bass"] * g["bass"] + st["harm"] * g["harm"]
           + st["lead"] * g["lead"] + st["fx"] * g["fx"] + wet_h * g["harm"] + wet_l * g["lead"])
    mix = mix.astype(np.float64)[: c.n]
    mix = fft_filter(mix, lo=25, hi=cfg["lp"], order=2)
    if cfg.get("sat"):
        mix = sat(mix / (np.max(np.abs(mix)) + 1e-12), cfg["sat"]) * np.max(np.abs(mix))
    # fades: 10 ms in, 1.5 s out (raised cosine)
    fi = int(0.01 * SR)
    mix[:fi] *= (0.5 - 0.5 * np.cos(np.pi * np.arange(fi) / fi))[:, None]
    fo = min(int(FADE_OUT * SR), len(mix))
    mix[-fo:] *= (0.5 + 0.5 * np.cos(np.pi * np.arange(fo) / fo))[:, None]
    # loudness: RMS over the body (before the fade), then a soft limiter for peaks
    body = mix[: max(fi, len(mix) - fo)]
    rms = np.sqrt(np.mean(body ** 2)) + 1e-12
    mix *= 10 ** (TARGET_RMS_DB / 20) / rms
    for _ in range(3):
        pk = np.max(np.abs(mix))
        if pk <= PEAK_CEIL:
            break
        thr = 0.6
        over = np.abs(mix) > thr
        a = np.abs(mix[over])
        mix[over] = np.sign(mix[over]) * (thr + (1 - thr) * np.tanh((a - thr) / (1 - thr)))
        mix *= min(1.0, PEAK_CEIL / (np.max(np.abs(mix)) + 1e-12))
    return mix


def write_wav(path, y):
    pcm = np.clip(np.round(y * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main(argv=None):
    ap = argparse.ArgumentParser(description="Synthesize an instrumental music bed (16-bit stereo 44.1 kHz WAV).")
    ap.add_argument("out", help="output .wav path (beats go to <out>.beats.json)")
    ap.add_argument("--duration", type=float, default=30.0, help="seconds (default 30)")
    ap.add_argument("--mood", choices=sorted(MOODS), default="hype")
    ap.add_argument("--bpm", type=float, default=None, help="override the mood tempo")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    if args.duration < 3:
        print("duration must be at least 3 seconds", file=sys.stderr)
        return 2
    bpm = args.bpm or MOODS[args.mood]
    rng = np.random.default_rng(args.seed * 1000003 + zlib.crc32(args.mood.encode()))
    c = Ctx(args.mood, bpm, args.duration, rng)
    cfg = MOOD_FUNCS[args.mood](c)
    y = mixdown(c, cfg)
    out = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    write_wav(out, y)
    spb = 60.0 / bpm
    beats = [round(i * spb, 4) for i in range(int(args.duration / spb) + 1) if i * spb < args.duration]
    bars = beats[::4]
    beats_path = out + ".beats.json"
    with open(beats_path, "w", encoding="utf-8") as f:
        json.dump({"bpm": bpm, "beats": beats, "bars": bars}, f)
    rms_db = 20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-12)
    pk_db = 20 * np.log10(np.max(np.abs(y)) + 1e-12)
    print(json.dumps({"file": out, "beats_file": beats_path, "mood": args.mood, "bpm": bpm,
                      "duration_s": round(len(y) / SR, 3), "peak_dbfs": round(float(pk_db), 2),
                      "rms_dbfs": round(float(rms_db), 2)}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
