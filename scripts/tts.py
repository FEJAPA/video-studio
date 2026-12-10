"""Local text-to-speech for a script. Run with the video-studio venv python.
  python tts.py <script.txt> <out.wav> [--lang pt-BR|en] [--voice female|male|<kokoro voice id>] [--speed 1.08] [--engine kokoro|piper]
Script: one beat per line (blank line = longer pause, lines starting with # are ignored).
Writes <out.wav> and <out>.beats.json: [{i, text, start, end}] so scenes can be cut on the voice beats.
Kokoro (GPU, natural) is the default; Piper (CPU, smaller) is the fallback. Both run offline after the first download."""
import argparse
import json
import sys
import wave
from pathlib import Path

import numpy as np

try:
    import truststore  # use the Windows/macOS certificate store for the one-time model download

    truststore.inject_into_ssl()
except Exception:
    pass

from vs_env import MODELS

KOKORO_VOICES = {
    "pt-BR": {"female": "pf_dora", "male": "pm_alex", "lang": "p"},
    "en": {"female": "af_heart", "male": "am_michael", "lang": "a"},
    "en-GB": {"female": "bf_emma", "male": "bm_george", "lang": "b"},
}
PIPER_VOICES = {
    "pt-BR": "pt/pt_BR/faber/medium/pt_BR-faber-medium",
    "en": "en/en_US/ryan/high/en_US-ryan-high",
    "en-GB": "en/en_GB/alan/medium/en_GB-alan-medium",
}
SR = 24000
GAP_LINE, GAP_PARA = 0.14, 0.38


def read_beats(path):
    beats, gap = [], 0.0
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("#"):
            continue
        if not line:
            gap = GAP_PARA
            continue
        beats.append((line, gap if beats else 0.0))
        gap = GAP_LINE
    if not beats:
        sys.exit("empty script")
    return beats


def lang_key(lang):
    l = lang.lower()
    if l.startswith("pt"):
        return "pt-BR"
    if l in ("en-gb", "en_gb"):
        return "en-GB"
    return "en"


def kokoro_synth(beats, lang, voice, speed):
    import torch
    from kokoro import KPipeline

    cfg = KOKORO_VOICES[lang]
    vid = cfg.get(voice, voice)
    pipe = KPipeline(lang_code=cfg["lang"], repo_id="hexgrad/Kokoro-82M", device="cuda" if torch.cuda.is_available() else "cpu")
    out = []
    for text, _ in beats:
        parts = [r.audio.detach().cpu().numpy() for r in pipe(text, voice=vid, speed=speed, split_pattern=None) if r.audio is not None]
        out.append(np.concatenate(parts) if parts else np.zeros(int(0.2 * SR), np.float32))
    return out, SR, vid


def piper_synth(beats, lang, speed):
    from huggingface_hub import hf_hub_download
    from piper import PiperVoice, SynthesisConfig

    rel = PIPER_VOICES[lang]
    onnx = hf_hub_download("rhasspy/piper-voices", rel + ".onnx", cache_dir=str(MODELS / "piper"))
    hf_hub_download("rhasspy/piper-voices", rel + ".onnx.json", cache_dir=str(MODELS / "piper"))
    v = PiperVoice.load(onnx)
    sr = v.config.sample_rate
    cfg = SynthesisConfig(length_scale=1.0 / speed)
    out = []
    for text, _ in beats:
        chunks = [c.audio_float_array for c in v.synthesize(text, syn_config=cfg)]
        out.append(np.concatenate(chunks).astype(np.float32) if chunks else np.zeros(int(0.2 * sr), np.float32))
    return out, sr, Path(rel).name


def trim(a, sr, thr=0.01):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx):
        return a
    pad = int(0.03 * sr)
    return a[max(0, idx[0] - pad): idx[-1] + pad]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("out")
    ap.add_argument("--lang", default="pt-BR")
    ap.add_argument("--voice", default="female")
    ap.add_argument("--speed", type=float, default=1.08)
    ap.add_argument("--engine", default="kokoro", choices=["kokoro", "piper"])
    a = ap.parse_args()
    beats = read_beats(a.script)
    lang = lang_key(a.lang)
    engine = a.engine
    try:
        audios, sr, vid = kokoro_synth(beats, lang, a.voice, a.speed) if engine == "kokoro" else piper_synth(beats, lang, a.speed)
    except Exception as e:  # GPU/model problem: fall back to Piper
        if engine == "piper":
            raise
        print(f"kokoro failed ({e}); falling back to piper", file=sys.stderr)
        engine = "piper"
        audios, sr, vid = piper_synth(beats, lang, a.speed)

    lead = np.zeros(int(0.12 * sr), np.float32)
    buf, meta, t = [lead], [], len(lead) / sr
    for i, ((text, gap), au) in enumerate(zip(beats, audios)):
        au = trim(au.astype(np.float32), sr)
        if gap:
            buf.append(np.zeros(int(gap * sr), np.float32))
            t += gap
        meta.append({"i": i, "text": text, "start": round(t, 3), "end": round(t + len(au) / sr, 3)})
        buf.append(au)
        t += len(au) / sr
    buf.append(np.zeros(int(0.25 * sr), np.float32))
    audio = np.concatenate(buf)
    peak = float(np.max(np.abs(audio))) or 1.0
    audio = audio / peak * 0.89  # about -1 dBFS
    pcm = (np.clip(audio, -1, 1) * 32767).astype("<i2")
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    beats_path = out.with_suffix(".beats.json")
    beats_path.write_text(json.dumps({"engine": engine, "voice": vid, "duration": round(len(audio) / sr, 3), "beats": meta}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"wav": str(out), "beats": str(beats_path), "engine": engine, "voice": vid, "duration_s": round(len(audio) / sr, 2), "n_beats": len(meta)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
