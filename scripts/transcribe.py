"""Word-level transcription for captions. Run with the video-studio venv python.
  python transcribe.py <audio_or_video> <captions.json> [--lang pt|en] [--script script.txt] [--model large-v3-turbo]
Writes a JSON array [{text, start, end}] (seconds). With --script, the words are re-spelled from the known
script (keeps whisper timings, fixes spelling/punctuation), which is what you want for TTS voiceovers.
  python transcribe.py <final.mp4> --check script.txt [--lang pt|en]   lists script words that cannot be heard in the final mix"""
import argparse
import difflib
import json
import os
import re
import sys
from pathlib import Path

from lib.speakable import load_say, speakable

try:
    import truststore

    truststore.inject_into_ssl()
except Exception:
    pass


def cuda_dlls():
    # ctranslate2 on Windows needs cuBLAS/cuDNN; torch cu12x ships them in torch/lib
    try:
        import torch

        lib = Path(torch.__file__).parent / "lib"
        if lib.exists():
            os.add_dll_directory(str(lib))
            os.environ["PATH"] = str(lib) + os.pathsep + os.environ.get("PATH", "")
        return torch.cuda.is_available()
    except Exception:
        return False


def load_audio(path):
    # decode with ffmpeg (avoids PyAV version issues): 16 kHz mono float32
    import subprocess

    import numpy as np
    from lib.vs_env import ffmpeg

    raw = subprocess.run([ffmpeg(), "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def norm(w):
    return re.sub(r"[^\w%$]", "", w.lower())


def align(words, tokens):
    """Gives every script token the time of the spoken word it matches. Returns [{text, start, end, k}], k = token index.
    Tokens whisper missed share the time of the word before them; extra spoken words keep k = None."""
    sm = difflib.SequenceMatcher(a=[norm(w["text"]) for w in words], b=[norm(t) for t in tokens], autojunk=False)
    out = []

    def spread(st, en, ks):
        n = len(ks)
        for q, k in enumerate(ks):
            out.append({"text": tokens[k], "start": round(st + (en - st) * q / n, 3), "end": round(st + (en - st) * (q + 1) / n, 3), "k": k})

    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for q in range(i2 - i1):
                out.append({**words[i1 + q], "text": tokens[j1 + q], "k": j1 + q})
        elif op == "replace":
            spread(words[i1]["start"], words[i2 - 1]["end"], list(range(j1, j2)))
        elif op == "delete":
            out.extend({**w, "k": None} for w in words[i1:i2])
        elif op == "insert" and out and out[-1]["k"] is not None:
            last = out.pop()
            spread(last["start"], last["end"], [last["k"], *range(j1, j2)])
        elif op == "insert" and words:
            spread(max(0.0, words[0]["start"] - 0.2), words[0]["start"], list(range(j1, j2)))
    return out


def script_tokens(script):
    return [t for t in re.split(r"\s+", " ".join(l for l in script.splitlines() if not l.strip().startswith("#"))) if t]


def respell(words, script):
    return [{k: w[k] for k in ("text", "start", "end")} for w in align(words, script_tokens(script))]


_MODELS = {}


def transcribe(media, lang=None, name="large-v3-turbo"):
    """Returns (words, language, device). The model stays loaded, so several takes cost one load."""
    from faster_whisper import WhisperModel

    lang = None if not lang else ("pt" if lang.lower().startswith("pt") else lang.lower()[:2])
    audio = load_audio(media)
    for device, kind in ([("cuda", "float16")] if cuda_dlls() else []) + [("cpu", "int8")]:
        try:
            model = _MODELS.get((name, device)) or WhisperModel(name, device=device, compute_type=kind)
            segs, info = model.transcribe(audio, language=lang, word_timestamps=True, vad_filter=True)
            words = [{"text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)}
                     for s in segs for w in s.words or [] if re.search(r"[^\W_]|[%$&+]", w.word)]  # drops ♪ and stray punctuation
            _MODELS[(name, device)] = model
            return words, info.language, device
        except Exception as e:
            if device == "cpu":
                raise
            print(f"GPU transcription failed ({str(e)[:160]}); using CPU", file=sys.stderr)


def heard(words, spoken, lang, say=None):
    """Script words the take did not say, and words it said that are not in the script."""
    toks = lambda t: [x for x in (norm(w) for w in re.split(r"[\s-]+", speakable(t, lang, say))) if x]
    said = " ".join(w["text"] for w in words)
    said = re.sub(r"\bR \$", "R$", said)  # whisper splits "R$90,00" into "R", "$90", ",00"
    said = re.sub(r"(?<=\d) (?=[.,:]\d|%|h\b)", "", said)
    said = re.sub(r"(\$ ?\d[\d.]*),00\b", r"\1", said)
    a, b = toks(said), toks(spoken)
    missed, extra = [], []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if op != "equal":
            extra += a[i1:i2]
            missed += b[j1:j2]
    return missed, extra


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("media")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--lang", default=None, help="pt or en (auto if omitted)")
    ap.add_argument("--script")
    ap.add_argument("--check")
    ap.add_argument("--model", default="large-v3-turbo")
    a = ap.parse_args()
    words, language, device = transcribe(a.media, a.lang, a.model)
    if a.check:
        say = load_say(a.check)
        spoken = speakable(" ".join(script_tokens(Path(a.check).read_text(encoding="utf-8-sig"))), language, say)
        missed, extra = heard(words, spoken, language, say)
        print(json.dumps({"ok": not missed, "missed": missed, "extra": extra}, ensure_ascii=False))
        return
    if not a.out:
        ap.error("give the captions file to write, or --check script.txt")
    if a.script:
        words = respell(words, Path(a.script).read_text(encoding="utf-8-sig"))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
    text = " ".join(w["text"] for w in words)
    print(json.dumps({"out": a.out, "language": language, "words": len(words), "device": device, "text": text[:300]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
