"""Local voiceover for a script. Run with the video-studio venv python.
  python tts.py <script.txt> <voice.wav> [--lang pt-BR|en] [--voice female|male|<saved name>|<recording.wav>]
                [--captions captions.json] [--takes 3] [--engine voxcpm|gemini|kokoro|piper] [--speed 1.0]
                [--style "telling a friend a funny discovery, playful, lively intonation"] [--steps 30] [--raw]
Script: one beat per line, blank line = a longer pause, lines starting with # are ignored.
The whole text is spoken in one go (reading line by line makes the intonation restart on every line), several takes
are recorded, Whisper listens to each one and the take that says the script best is kept.
Writes <voice.wav>, <voice>.beats.json ([{i, text, start, end}], to cut scenes on) and, with --captions, the word timings.
--engine gemini uses a cloud voice (see gemini_voice.py; the text goes to Google, so only when the user asked for it).
--style directs the acting (English, VoxCPM2 and Gemini): who is talking to whom, mood, pace. Without it the voice copies the tone of its
reference clip word for word, which sounds read. --voice design with --style invents a voice from the description.
The result gets a light studio treatment (low cut, less boom, softer "s", even level); --raw skips it.
--voice accepts a clean 8-20 s recording of the user's own voice (or of someone who agreed). To reuse it, put it in
~/.video-studio/voices/<name>.wav. VoxCPM2 needs about 7 GB of VRAM; without it Kokoro is used."""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

try:
    import truststore  # use the Windows/macOS certificate store for the one-time model download

    truststore.inject_into_ssl()
except Exception:
    pass

from lib.speakable import load_say, speakable
from transcribe import align, heard, transcribe
from lib.vs_env import HOME, MODELS, SKILL, ffmpeg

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
MAX_CHARS = 700  # longer scripts are spoken in groups of paragraphs
PARA_PAUSE, MAX_PAUSE = 0.45, 0.9  # seconds


def read_script(path):
    """Returns (lines, para): para[i] is the paragraph number of line i."""
    lines, para, p = [], [], 0
    for raw in Path(path).read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if line.startswith("#"):
            continue
        if not line:
            p += 1
            continue
        lines.append(line)
        para.append(p)
    if not lines:
        sys.exit("empty script")
    return lines, para


def lang_key(lang):
    l = lang.lower()
    if l.startswith("pt"):
        return "pt-BR"
    return "en-GB" if l in ("en-gb", "en_gb") else "en"


def groups(lines, para, limit):
    """Joins lines into paragraphs and packs paragraphs up to `limit` characters."""
    paras = {}
    for l, p in zip(lines, para):
        paras.setdefault(p, []).append(l if re.search(r"[.!?…,;:]$", l) else l + ".")
    out = []
    for text in (" ".join(v) for v in paras.values()):
        if out and len(out[-1]) + len(text) < limit:
            out[-1] += " " + text
        else:
            out.append(text)
    return out


def find_voice(voice, lang):
    """Reference clip and its transcript: a file path, a saved voice, or one of the skill's synthetic voices."""
    cands = [Path(voice)] if Path(voice).suffix else []
    for folder, name in ((HOME / "voices", voice), (SKILL / "voices", f"{'pt-BR' if lang == 'pt-BR' else 'en'}-{voice}")):
        cands += [folder / f"{name}{ext}" for ext in (".wav", ".flac", ".mp3", ".m4a")]
    ref = next((c for c in cands if c.is_file()), None)
    if not ref:
        sys.exit(f"voice '{voice}' not found: use female, male, a recording, or a name saved in {HOME / 'voices'}")
    txt = ref.with_suffix(".txt")
    if txt.exists():
        return ref, txt.read_text(encoding="utf-8").strip()
    words, _, _ = transcribe(ref, lang)
    return ref, " ".join(w["text"] for w in words)


def voxcpm_engine(lang, voice, style=None, steps=10):
    import torch

    if not torch.cuda.is_available():
        raise RuntimeError("no CUDA GPU")
    from voxcpm import VoxCPM

    if voice == "design" and not style:
        sys.exit("--voice design needs --style with the description of the voice")
    ref, ref_text = (None, None) if voice == "design" else find_voice(voice, lang)
    model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)

    def speak(text, seed):
        torch.manual_seed(seed)
        how = {"reference_wav_path": str(ref)} if ref else {}
        if style:  # the model ignores the instruction when it also gets the transcript of the reference
            text = f"({style.strip('() ')}){text}"
        else:
            how |= {"prompt_wav_path": str(ref), "prompt_text": ref_text}
        return np.asarray(model.generate(text=text, **how, cfg_value=2.0, inference_timesteps=steps), np.float32)

    return speak, model.tts_model.sample_rate, ref.stem if ref else "design", MAX_CHARS


def kokoro_engine(lang, voice, **_):
    import torch
    from kokoro import KPipeline

    cfg = KOKORO_VOICES[lang]
    vid = cfg.get(voice, voice)
    pipe = KPipeline(lang_code=cfg["lang"], repo_id="hexgrad/Kokoro-82M", device="cuda" if torch.cuda.is_available() else "cpu")

    def speak(text, _seed):
        return np.concatenate([r.audio.detach().cpu().numpy() for r in pipe(text, voice=vid, speed=1.0, split_pattern=None) if r.audio is not None])

    return speak, 24000, vid, 350


def piper_engine(lang, _voice, **_):
    from huggingface_hub import hf_hub_download
    from piper import PiperVoice

    rel = PIPER_VOICES[lang]
    onnx = hf_hub_download("rhasspy/piper-voices", rel + ".onnx", cache_dir=str(MODELS / "piper"))
    hf_hub_download("rhasspy/piper-voices", rel + ".onnx.json", cache_dir=str(MODELS / "piper"))
    v = PiperVoice.load(onnx)

    def speak(text, _seed):
        return np.concatenate([c.audio_float_array for c in v.synthesize(text)]).astype(np.float32)

    return speak, v.config.sample_rate, Path(rel).name, 350


def gemini_engine(lang, voice, style=None, **_):
    import gemini_voice

    gemini_voice.key()  # stop here, with a clear message, when there is no key
    if voice in gemini_voice.VOICES and not lang.lower().startswith("pt"):
        raise SystemExit(f"--voice {voice} is a Brazilian voice: choose an id from  python gemini_voice.py --lang {lang}  and pass it as --voice")
    name = gemini_voice.VOICES.get(voice, voice)

    def speak(text, _seed):
        audio, sr = gemini_voice.speak(text, name, style)
        if sr != 24000:
            raise SystemExit(f"unexpected sample rate {sr}")
        return audio

    return speak, 24000, name, 3000


ENGINES = {"voxcpm": voxcpm_engine, "gemini": gemini_engine, "kokoro": kokoro_engine, "piper": piper_engine}


def quiet(a, sr, hop=0.01):
    """True for every 10 ms block that holds no speech."""
    h = int(sr * hop)
    n = len(a) // h
    level = np.abs(a[: n * h]).reshape(n, h).max(axis=1)
    return level < max(0.004, 0.025 * float(level.max())), h


def tidy(a, sr):
    """Trims the ends and shortens pauses longer than MAX_PAUSE. A click at either end does not count as speech."""
    q, h = quiet(a, sr)
    loud = np.array([i for i in np.where(~q)[0] if (~q[max(0, i - 10): i + 11]).sum() >= 8], int)
    if not len(loud):
        return a
    keep, run = np.ones(len(q), bool), 0
    for i, silent in enumerate(q):
        run = run + 1 if silent else 0
        keep[i] = run <= MAX_PAUSE * 100
    keep[: max(0, loud[0] - 3)] = False
    keep[loud[-1] + 15:] = False
    return a[: len(q) * h].reshape(-1, h)[keep].reshape(-1)


def polish(a, sr):
    """The treatment a recorded voice gets in a studio. Keeps the length, so the word timings stay valid."""
    chain = ("highpass=f=75,equalizer=f=280:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=1.5,deesser=i=0.3,"
             "acompressor=threshold=0.08:ratio=2.5:attack=8:release=140:makeup=1.6")
    fmt = ["-f", "f32le", "-ar", str(sr), "-ac", "1"]
    out = subprocess.run([ffmpeg(), "-v", "error", *fmt, "-i", "-", "-af", chain, *fmt, "-"],
                         input=(a / (np.abs(a).max() or 1) * 0.7).astype("<f4").tobytes(), capture_output=True, check=True).stdout
    out = np.frombuffer(out, "<f4")[: len(a)]
    return np.pad(out, (0, len(a) - len(out)))


def after_pause(a, sr, words):
    """Whisper often starts a word inside the pause before it: move the start to where the voice comes back."""
    q, _ = quiet(a, sr)
    for w in words:
        i = int(w["start"] * 100)
        first = next((j for j in range(i, min(i + 9, len(q))) if q[j: j + 8].all() and j + 8 <= len(q)), None)
        if first is None:
            continue
        end = first
        while end < len(q) and q[end]:
            end += 1
        if end - i <= 90 and end < len(q):
            w["start"] = round(end / 100 - 0.02, 3)
            w["end"] = max(w["end"], w["start"] + 0.1)


def widen(a, sr, times):
    """Makes sure there is a pause of PARA_PAUSE at each paragraph break. Returns the audio and [(time, seconds added)]."""
    q, h = quiet(a, sr)
    cuts = []
    for t in times:
        lo, hi = max(0, int((t - 0.4) * 100)), min(len(q), int((t + 0.4) * 100))
        best, run = (0, 0), 0
        for i in range(lo, hi):
            run = run + 1 if q[i] else 0
            best = max(best, (run, i))
        if best[0] >= 4 and best[0] / 100 < PARA_PAUSE:  # no real silence there: leave the phrase alone
            cuts.append(((best[1] - best[0] // 2) * h, PARA_PAUSE - best[0] / 100))
    out, prev = [], 0
    for pos, add in cuts:
        out += [a[prev:pos], np.zeros(int(add * sr), np.float32)]
        prev = pos
    return np.concatenate([*out, a[prev:]]), [(pos / sr, add) for pos, add in cuts]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("out")
    ap.add_argument("--lang", default="pt-BR")
    ap.add_argument("--voice", default="female")
    ap.add_argument("--captions")
    ap.add_argument("--takes", type=int, default=3)
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--engine", default="voxcpm", choices=list(ENGINES))
    ap.add_argument("--style")
    ap.add_argument("--steps", type=int, default=10)
    ap.add_argument("--raw", action="store_true")
    a = ap.parse_args()
    lines, para = read_script(a.script)
    lang = lang_key(a.lang)
    engine = a.engine
    order = [engine] + [e for e in ("kokoro", "piper") if e != engine and a.voice in ("female", "male")]
    for engine in order:
        try:
            speak, sr, vid, limit = ENGINES[engine](lang, a.voice, style=a.style, steps=a.steps)
            break
        except Exception as e:
            if engine == order[-1]:
                raise
            print(f"{engine} unavailable ({str(e)[:200]}); trying the next engine", file=sys.stderr)

    say = load_say(a.script)
    parts = [speakable(g, lang, say) for g in groups(lines, para, limit)]
    tokens = [(t, i) for i, l in enumerate(lines) for t in l.split()]
    tmp = Path(tempfile.mkdtemp()) / "take.wav"
    best = None
    for take in range(a.takes if engine in ("voxcpm", "gemini") else 1):
        audio = []
        for g in parts:
            audio += [tidy(speak(g, take), sr), np.zeros(int(0.3 * sr), np.float32)]
        audio = np.concatenate(audio[:-1])
        sf.write(tmp, audio, sr)
        words, _, _ = transcribe(tmp, lang)
        missed, extra = heard(words, " ".join(parts), lang, say)
        score = len(missed) + 0.5 * len(extra)
        print(f"take {take + 1}: {len(audio) / sr:.1f} s, missed {missed}, extra {extra}", file=sys.stderr)
        if best is None or score < best[0]:
            best = (score, audio, words, missed, extra, take + 1)
    _, audio, words, missed, extra, take = best
    tmp.unlink(missing_ok=True)

    timed = align(words, [t for t, _ in tokens])
    after_pause(audio, sr, timed)
    first = {}
    for w in timed:
        if w["k"] is not None:
            first.setdefault(tokens[w["k"]][1], w["start"])
    breaks = [first[i] for i in range(1, len(lines)) if para[i] != para[i - 1] and i in first]
    audio, added = widen(audio, sr, breaks)
    lead, k = 0.1, max(0.5, a.speed)
    when = lambda t: round((t + sum(s for at, s in added if at <= t + 0.02)) / k + lead, 3)
    for w in timed:
        w["start"], w["end"] = when(w["start"]), when(w["end"] - 0.03) + 0.03
    if abs(k - 1) > 0.005:  # tempo without changing the pitch
        import librosa

        audio = librosa.effects.time_stretch(audio, rate=k)
    audio = np.concatenate([np.zeros(int(lead * sr), np.float32), audio, np.zeros(int(0.25 * sr), np.float32)])
    if not a.raw:
        audio = polish(audio, sr)
    audio *= 0.89 / (float(np.abs(audio).max()) or 1.0)  # about -1 dBFS

    beats = []
    for i, text in enumerate(lines):
        ws = [w for w in timed if w["k"] is not None and tokens[w["k"]][1] == i]
        if ws:
            beats.append({"i": i, "text": text, "start": ws[0]["start"], "end": round(ws[-1]["end"], 3)})
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out, audio, sr, subtype="PCM_16")
    beats_path = out.with_suffix(".beats.json")
    info = {"engine": engine, "voice": vid, "take": take, "duration": round(len(audio) / sr, 3), "missed": missed, "extra": extra}
    beats_path.write_text(json.dumps({**info, "beats": beats}, ensure_ascii=False, indent=2), encoding="utf-8")
    if a.captions:
        caps = [{"text": w["text"], "start": w["start"], "end": round(w["end"], 3)} for w in timed if w["k"] is not None]
        Path(a.captions).write_text(json.dumps(caps, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"wav": str(out), "beats": str(beats_path), **info, "words_per_s": round(len(tokens) / (len(audio) / sr), 2)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
