"""Word-level transcription for captions. Run with the video-studio venv python.
  python transcribe.py <audio_or_video> <captions.json> [--lang pt|en] [--script script.txt] [--model large-v3-turbo]
Writes a JSON array [{text, start, end}] (seconds). With --script, the words are re-spelled from the known
script (keeps whisper timings, fixes spelling/punctuation), which is what you want for TTS voiceovers."""
import argparse
import difflib
import json
import os
import re
import sys
from pathlib import Path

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
    from vs_env import ffmpeg

    raw = subprocess.run([ffmpeg(), "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def norm(w):
    return re.sub(r"[^\w%$]", "", w.lower())


def respell(words, script):
    tokens = [t for t in re.split(r"\s+", " ".join(l for l in script.splitlines() if not l.strip().startswith("#"))) if t]
    a = [norm(w["text"]) for w in words]
    b = [norm(t) for t in tokens]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    out = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                out.append({**words[i1 + k], "text": tokens[j1 + k]})
        elif op == "replace" and (i2 - i1) > 0:
            # spread the script tokens over the whisper span
            st, en = words[i1]["start"], words[i2 - 1]["end"]
            n = j2 - j1
            for k in range(n):
                out.append({"text": tokens[j1 + k], "start": round(st + (en - st) * k / n, 3), "end": round(st + (en - st) * (k + 1) / n, 3)})
        elif op == "delete":
            out.extend(words[i1:i2])
        # insert (script words whisper missed) are dropped: no timing for them
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("media")
    ap.add_argument("out")
    ap.add_argument("--lang", default=None, help="pt or en (auto if omitted)")
    ap.add_argument("--script")
    ap.add_argument("--model", default="large-v3-turbo")
    a = ap.parse_args()
    gpu = cuda_dlls()
    from faster_whisper import WhisperModel

    lang = None if not a.lang else ("pt" if a.lang.lower().startswith("pt") else a.lang.lower()[:2])
    audio = load_audio(a.media)
    model = None
    if gpu:
        try:
            model = WhisperModel(a.model, device="cuda", compute_type="float16")
            segs, info = model.transcribe(audio, language=lang, word_timestamps=True, vad_filter=True)
            segs = list(segs)
        except Exception as e:
            print(f"GPU transcription failed ({str(e)[:160]}); using CPU", file=sys.stderr)
            model = None
    if model is None:
        model = WhisperModel(a.model, device="cpu", compute_type="int8")
        segs, info = model.transcribe(audio, language=lang, word_timestamps=True, vad_filter=True)
        segs = list(segs)
    words = []
    for s in segs:
        for w in s.words or []:
            t = w.word.strip()
            if t:
                words.append({"text": t, "start": round(w.start, 3), "end": round(w.end, 3)})
    if a.script:
        words = respell(words, Path(a.script).read_text(encoding="utf-8"))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
    text = " ".join(w["text"] for w in words)
    print(json.dumps({"out": a.out, "language": info.language, "words": len(words), "device": "cuda" if gpu and model.model.device == "cuda" else "cpu", "text": text[:300]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
