#!/usr/bin/env python3
"""Procedural sound effects for short vertical videos (numpy only).

Usage:
    python sfx.py <out_dir> [--only name1,name2] [--seed 7]

Writes one 16-bit stereo 44.1 kHz WAV per effect into <out_dir> and prints a
JSON list of {name, file, duration_s, hit_s}. hit_s is the `lead` of the cue in timeline.json. Everything is synthesized, nothing is
downloaded or sampled. Output is deterministic for a given --seed.

Every effect is peak-normalized to -3 dBFS and has short fades to avoid clicks.
Parameters follow references/repertoire.md section 7.
"""
import argparse
import json
import os
import sys
import wave
import zlib

import numpy as np

import lib.vs_env  # noqa: F401  accents in the console, short errors

SR = 44100
PEAK = 10 ** (-3 / 20)  # -3 dBFS

NAMES = [
    "whoosh", "swoosh-up", "pop", "click", "riser", "impact",
    "boom", "ding", "glitch", "typing", "swipe", "notify",
]


# --------------------------------------------------------------------------
# DSP helpers
# --------------------------------------------------------------------------
def tvec(n):
    return np.arange(n) / SR


def fft_filter(x, lo=None, hi=None, order=2):
    """Zero-phase Butterworth-shaped filter applied in the frequency domain."""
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


def svf(x, fc, q=1.0, mode="bp"):
    """Time-varying state variable filter (trapezoidal). fc may be an array.

    Plain python loop; effects are short so this stays fast enough.
    """
    n = len(x)
    fc = np.broadcast_to(np.asarray(fc, dtype=float), (n,))
    g = np.tan(np.pi * np.minimum(fc, 0.45 * SR) / SR)
    k = 1.0 / q
    a1 = 1.0 / (1.0 + g * (g + k))
    a2 = g * a1
    a3 = g * a2
    xl, a1l, a2l, a3l = x.tolist(), a1.tolist(), a2.tolist(), a3.tolist()
    out = [0.0] * n
    ic1 = ic2 = 0.0
    for i in range(n):
        v3 = xl[i] - ic2
        v1 = a1l[i] * ic1 + a2l[i] * v3
        v2 = ic2 + a2l[i] * ic1 + a3l[i] * v3
        ic1 = 2.0 * v1 - ic1
        ic2 = 2.0 * v2 - ic2
        if mode == "bp":
            out[i] = v1
        elif mode == "lp":
            out[i] = v2
        else:
            out[i] = xl[i] - k * v1 - v2
    y = np.asarray(out)
    if mode == "bp":
        y = y * k  # roughly unity gain at the centre frequency
    return y


def pink(rng, n):
    w = rng.standard_normal(n)
    spec = np.fft.rfft(w)
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = f[1]
    spec = spec / np.sqrt(f / f[1])
    y = np.fft.irfft(spec, n)
    return y / (np.std(y) + 1e-12)


def white(rng, n):
    return rng.standard_normal(n)


def pan_stereo(x, pan):
    """Equal-power pan. pan in [-1, 1], scalar or per-sample array."""
    ang = (np.asarray(pan, dtype=float) + 1.0) * np.pi / 4.0
    return np.stack([x * np.cos(ang) * np.sqrt(2), x * np.sin(ang) * np.sqrt(2)], axis=1)


def widen(rng, x, delay_ms=14.0, tail_s=0.25, mix=0.12):
    """Mono to stereo: small Haas offset plus a short decorrelated noise tail."""
    d = int(delay_ms * SR / 1000)
    n = int(tail_s * SR)
    t = tvec(n)
    chans = []
    for ch in range(2):
        ir = rng.standard_normal(n) * np.exp(-t * 6.9 / tail_s)
        ir = fft_filter(ir, hi=5000, order=1)
        ir /= np.sqrt(np.sum(ir ** 2)) + 1e-12
        wet = fftconv(x, ir)[: len(x)]
        dry = np.concatenate([np.zeros(d), x[: len(x) - d]]) if (ch == 1 and d) else x
        chans.append(dry + mix * wet * np.std(x) / (np.std(wet) + 1e-12))
    return np.stack(chans, axis=1)


def sat(x, drive):
    return np.tanh(drive * x) / np.tanh(drive)


def env_exp(n, tau, attack=0.001):
    t = tvec(n)
    return np.exp(-t / tau) * np.minimum(1.0, t / max(attack, 1e-5))


def finish(y, fade_in=0.005, fade_out=0.005):
    """Stereo float -> normalized to -3 dBFS with fades. Returns (n, 2) float."""
    y = np.asarray(y, dtype=float)
    if y.ndim == 1:
        y = np.stack([y, y], axis=1)
    peak = np.max(np.abs(y)) + 1e-12
    mean = y.mean(axis=0)
    if np.max(np.abs(mean)) > 1e-3 * peak:
        y = y - mean
    fi = min(int(fade_in * SR), len(y) // 4)
    fo = min(int(fade_out * SR), len(y) // 4)
    if fi:
        y[:fi] *= (0.5 - 0.5 * np.cos(np.pi * np.arange(fi) / fi))[:, None]
    if fo:
        y[-fo:] *= (0.5 + 0.5 * np.cos(np.pi * np.arange(fo) / fo))[:, None]
    return y * (PEAK / (np.max(np.abs(y)) + 1e-12))


def write_wav(path, y):
    pcm = np.clip(np.round(y * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def bell_partials(f0, n, partials, tau):
    """Sum of decaying sines. partials: list of (ratio, amp, tau_scale)."""
    t = tvec(n)
    y = np.zeros(n)
    for ratio, amp, ts in partials:
        if f0 * ratio > 0.45 * SR:
            continue
        y += amp * np.sin(2 * np.pi * f0 * ratio * t) * np.exp(-t / (tau * ts))
    return y * np.minimum(1.0, t / 0.002)


# --------------------------------------------------------------------------
# Effects. Each returns (stereo array, fade_in_s). Names must stay stable.
# --------------------------------------------------------------------------
def fx_whoosh(rng):
    d = 0.42
    n = int(d * SR)
    t = tvec(n)
    x = pink(rng, n)
    fc = 400.0 * (5000.0 / 400.0) ** (t / d)  # 400 Hz -> 5 kHz
    y = svf(x, fc, 1.2, "bp")
    a = int(0.6 * n)
    env = np.concatenate([0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a),
                          0.5 + 0.5 * np.cos(np.pi * np.arange(n - a) / (n - a))])
    y = y * env
    st = pan_stereo(y, -0.6 + 1.2 * t / d)
    tail = widen(rng, y, delay_ms=0, tail_s=0.25, mix=0.12)
    return st * 0.85 + tail * 0.15, 0.005


def fx_swoosh_up(rng):
    d = 0.24
    n = int(d * SR)
    t = tvec(n)
    x = white(rng, n)
    fc = 800.0 * (4800.0 / 800.0) ** ((t / d) ** 0.8)
    y = svf(x, fc, 1.4, "bp")
    env = np.minimum(1.0, t / 0.012) * np.exp(-np.maximum(t - 0.06, 0) / 0.07)
    y = y * env
    # faint rising tone for a "lift"
    f = 600 * (2400 / 600) ** (t / d)
    y += 0.25 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env * np.std(y) / 0.7
    st = pan_stereo(y, -0.35 + 0.7 * t / d)
    return st, 0.004


def fx_pop(rng):
    d = 0.12
    n = int(d * SR)
    t = tvec(n)
    pitch = 1.0 + rng.uniform(-0.08, 0.08)
    f = (220.0 + 480.0 * np.exp(-t / 0.02)) * pitch
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * env_exp(n, 0.03, 0.001)
    body += 0.18 * np.sin(2 * ph) * env_exp(n, 0.015, 0.001)
    k = int(0.005 * SR)
    click = np.zeros(n)
    click[:k] = fft_filter(white(rng, k), lo=3000, order=2) * np.exp(-tvec(k) / 0.0015)
    click *= 0.126 * np.std(body) / (np.std(click) + 1e-12) * 3.0
    y = body + click
    return widen(rng, y, delay_ms=10, tail_s=0.15, mix=0.1), 0.001


def fx_click(rng):
    d = 0.03
    n = int(d * SR)
    x = white(rng, n)
    y = fft_filter(x, lo=3500 / 1.8, hi=3500 * 1.8, order=2)
    y *= env_exp(n, 0.006, 0.0003)
    y += 0.35 * np.sin(2 * np.pi * 1200 * tvec(n)) * env_exp(n, 0.003, 0.0003) * np.std(y)
    return pan_stereo(y, 0.0), 0.0007


def fx_riser(rng):
    d = 1.8
    gap = 0.08
    na = int((d - gap) * SR)
    n = int(d * SR)
    t = tvec(na)
    ta = d - gap
    stereo = np.zeros((n, 2))
    fc = 300.0 * (9000.0 / 300.0) ** (t / ta)
    for ch in range(2):
        noise = svf(white(rng, na), fc, 0.9, "hp")
        stereo[:na, ch] = noise / (np.std(noise) + 1e-12)
    f = 200.0 * (1200.0 / 200.0) ** (t / ta)
    tone = np.zeros(na)
    for det, amp in ((0.993, 0.7), (1.0, 1.0), (1.007, 0.7)):
        ph = 2 * np.pi * np.cumsum(f * det) / SR
        for kk in range(1, 6):
            tone += amp * np.sin(kk * ph + rng.uniform(0, 6.28)) / kk
    tone /= np.std(tone) + 1e-12
    for ch, pan in enumerate((-0.25, 0.25)):
        stereo[:na, ch] = 0.55 * stereo[:na, ch] + 0.45 * tone * (1.0 - 0.3 * abs(pan))
    ramp = (t / ta) ** 2
    ramp = 0.18 + 0.82 * ramp  # about -14 dB at the start, up to the peak at the end
    stereo[:na] *= ramp[:, None]
    stereo[:na] = np.tanh(stereo[:na] * 0.9)
    fo = int(0.006 * SR)
    stereo[na - fo:na] *= np.linspace(1, 0, fo)[:, None]
    return stereo, 0.02


def _impact_core(rng, d, f_lo, f_drop, tau_pitch, tau_env, tail_len, tail_lp, drive):
    n = int(d * SR)
    t = tvec(n)
    f = f_lo + f_drop * np.exp(-t / tau_pitch)
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = env_exp(n, tau_env, 0.002)
    y = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * e
    k = int(0.005 * SR)
    click = np.zeros(n)
    click[:k] = fft_filter(white(rng, k), lo=1500, order=2) * np.exp(-tvec(k) / 0.002)
    y += 0.9 * click / (np.std(click[:k]) + 1e-12) * np.std(y[: int(0.2 * SR)]) * 0.5
    nt = int(tail_len * SR)
    tail = fft_filter(white(rng, nt), hi=tail_lp, order=2) * np.exp(-tvec(nt) / (tail_len / 4.0))
    tail /= np.std(tail) + 1e-12
    y[:nt] += 0.22 * tail * np.std(y[: int(0.2 * SR)])
    return sat(y / (np.max(np.abs(y)) + 1e-12), drive)


def fx_impact(rng):
    y = _impact_core(rng, 0.8, 45.0, 95.0, 0.05, 0.25, 0.4, 2000, 1.8)
    return widen(rng, y, delay_ms=8, tail_s=0.4, mix=0.1), 0.001


def fx_boom(rng):
    y = _impact_core(rng, 1.8, 32.0, 80.0, 0.09, 0.6, 1.2, 900, 1.5)
    return widen(rng, y, delay_ms=12, tail_s=0.7, mix=0.14), 0.001


def fx_ding(rng):
    d = 0.95
    n = int(d * SR)
    f0 = 1318.5
    parts = [(1.0, 1.0, 1.0), (2.0, 0.5, 0.8), (2.76, 0.25, 0.6), (5.4, 0.125, 0.35)]
    l = bell_partials(f0 * 0.9996, n, parts, 0.35)
    r = bell_partials(f0 * 1.0004, n, parts, 0.35)
    st = np.stack([l, r], axis=1)
    mono = widen(rng, 0.5 * (l + r), delay_ms=0, tail_s=0.35, mix=0.12)
    return 0.8 * st + 0.2 * mono, 0.002


def fx_notify(rng):
    d = 0.95
    n = int(d * SR)
    parts = [(1.0, 1.0, 1.0), (2.0, 0.35, 0.7), (3.0, 0.12, 0.5), (4.2, 0.06, 0.3)]
    y = np.zeros(n)
    for f0, start in ((987.8, 0.0), (1318.5, 0.14)):
        m = int(0.7 * SR)
        s = int(start * SR)
        note = bell_partials(f0, m, parts, 0.22)
        y[s:s + m] += note[: n - s]
    return widen(rng, y, delay_ms=12, tail_s=0.3, mix=0.14), 0.002


def fx_glitch(rng):
    d = 0.32
    n = int(d * SR)
    out = np.zeros(n)
    pos = 0
    freqs = [220.0, 220.0, 330.0, 110.0, 440.0, 165.0]
    while pos < n:
        seg = int(rng.uniform(0.020, 0.040) * SR)
        seg = min(seg, n - pos)
        if rng.random() > 0.28:
            f = freqs[int(rng.integers(0, len(freqs)))]
            tt = tvec(seg)
            sq = np.sign(np.sin(2 * np.pi * f * tt + 0.01))
            nz = fft_filter(white(rng, seg), hi=6000, order=1)
            out[pos:pos + seg] = 0.75 * sq + 0.35 * nz / (np.std(nz) + 1e-12) * 0.5
        pos += seg
    # stutter: repeat a short slice back over a later part
    sl = out[int(0.10 * SR):int(0.106 * SR)].copy()
    if np.max(np.abs(sl)) > 0:
        a = int(0.20 * SR)
        for i in range(6):
            s = a + i * len(sl)
            if s >= n:
                break
            m = min(len(sl), n - s)
            out[s:s + m] = sl[:m]
    # bit crush: 6 bits, sample-and-hold every 16 samples
    held = np.repeat(out[::16], 16)[:n]
    q = 2 ** 5
    held = np.round(np.clip(held, -1, 1) * q) / q
    fo = int(0.01 * SR)
    held[-fo:] *= np.linspace(1, 0, fo)
    # light high-pass so it does not rumble, then stereo split between two crush phases
    held = fft_filter(held, lo=120, order=2)
    l = held
    r = np.roll(held, 7)
    return np.stack([l, r], axis=1), 0.001


def fx_typing(rng):
    d = 1.25
    n = int(d * SR)
    keys = 10
    gaps = rng.uniform(0.07, 0.15, keys)
    times = np.cumsum(gaps)
    times = 0.03 + times / times[-1] * 1.0
    out = np.zeros((n, 2))
    for i, ts in enumerate(times):
        last = i == keys - 1
        fc = (2300.0 if last else 3500.0) * (1.0 + rng.uniform(-0.10, 0.10))
        m = int(0.045 * SR)
        tt = tvec(m)
        x = fft_filter(white(rng, m), lo=fc / 1.8, hi=fc * 1.8, order=2)
        x = x / (np.std(x) + 1e-12) * np.exp(-tt / (0.009 if last else 0.006)) * min(1.0, 1.0)
        tock = np.sin(2 * np.pi * (170.0 if last else 140.0) * (1 + rng.uniform(-0.1, 0.1)) * tt)
        x += 0.55 * tock * np.exp(-tt / 0.010)
        x *= 10 ** (rng.uniform(-3, 3) / 20) * (1.25 if last else 1.0)
        x[:int(0.0006 * SR)] *= np.linspace(0, 1, int(0.0006 * SR))
        s = int(ts * SR)
        e = min(n, s + m)
        out[s:e] += pan_stereo(x, rng.uniform(-0.3, 0.3))[: e - s]
    return out, 0.0005


def fx_swipe(rng):
    d = 0.16
    n = int(d * SR)
    t = tvec(n)
    x = white(rng, n)
    fc = 3000.0 * (9000.0 / 3000.0) ** (t / d)
    y = svf(x, fc, 0.9, "bp")
    y = fft_filter(y, lo=1800, order=2)
    env = np.minimum(1.0, t / 0.010) * np.exp(-np.maximum(t - 0.015, 0) / 0.045)
    y *= env
    return pan_stereo(y, -0.4 + 0.8 * t / d), 0.003


EFFECTS = {
    "whoosh": fx_whoosh,
    "swoosh-up": fx_swoosh_up,
    "pop": fx_pop,
    "click": fx_click,
    "riser": fx_riser,
    "impact": fx_impact,
    "boom": fx_boom,
    "ding": fx_ding,
    "glitch": fx_glitch,
    "typing": fx_typing,
    "swipe": fx_swipe,
    "notify": fx_notify,
}


def render(name, seed):
    rng = np.random.default_rng(seed * 1000003 + zlib.crc32(name.encode()))
    y, fade_in = EFFECTS[name](rng)
    return finish(y, fade_in=max(fade_in, 0.0), fade_out=0.005)


def hit(name, y):
    """Second at which the effect lands: the loudest moment of the ones that build up, the start of the rest."""
    if name not in ("whoosh", "swoosh-up", "riser"):
        return 0.0
    k = SR // 100
    e = (y[: len(y) // k * k] ** 2).mean(axis=1).reshape(-1, k).mean(axis=1)
    return round(int(np.argmax(e)) * k / SR, 2)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Synthesize sound effects as 16-bit stereo 44.1 kHz WAV.")
    ap.add_argument("out_dir")
    ap.add_argument("--only", default="", help="comma-separated effect names (default: all)")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)

    names = [s.strip() for s in args.only.split(",") if s.strip()] or NAMES
    bad = [s for s in names if s not in EFFECTS]
    if bad:
        print("unknown effect(s): %s. valid: %s" % (", ".join(bad), ", ".join(NAMES)), file=sys.stderr)
        return 2
    os.makedirs(args.out_dir, exist_ok=True)
    result = []
    for name in names:
        y = render(name, args.seed)
        path = os.path.join(args.out_dir, name + ".wav")
        write_wav(path, y)
        result.append({"name": name, "file": os.path.abspath(path), "duration_s": round(len(y) / SR, 3), "hit_s": hit(name, y)})
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
