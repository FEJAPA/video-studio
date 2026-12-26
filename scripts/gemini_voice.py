"""Cloud voices of the Gemini API, used by tts.py --engine gemini. The script text is sent to Google.
  python gemini_voice.py [--lang pt-BR] [--gender female|male] [--search podcast]   lists the voices of that language
The key comes from the GEMINI_API_KEY environment variable (create it at https://aistudio.google.com/apikey). Never put it in a file of
the job or of the skill, and never print it. On the free tier Google may use the text to improve its products."""
import argparse
import base64
import io
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

import lib.vs_env  # noqa: F401  accents in the console, short errors

BASE = "https://generativelanguage.googleapis.com/v1beta/"
MODEL = "gemini-3.8-flash-tts"
VOICES = {"female": "pt-br-commercial-7", "male": "pt-br-commercial-4"}  # chosen by ear for pt-BR; other languages: list them


def key():
    k = os.environ.get("GEMINI_API_KEY")
    if not k and os.name == "nt":  # set after this program was opened
        import winreg

        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                k = winreg.QueryValueEx(h, "GEMINI_API_KEY")[0]
        except OSError:
            pass
    if not k:
        raise SystemExit("GEMINI_API_KEY is not set: the user creates the key at https://aistudio.google.com/apikey and stores it in that variable")
    return k.strip()


def call(path, body=None):
    req = urllib.request.Request(BASE + path, json.dumps(body).encode() if body else None,
                                 {"x-goog-api-key": key(), "Content-Type": "application/json"})
    for wait in (22, 45, None):  # the free tier allows 3 requests a minute
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:400]
            if e.code not in (429, 500, 502, 503) or wait is None:
                raise SystemExit(f"Gemini answered {e.code}: {msg}") from None
            time.sleep(wait)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if wait is None:
                raise SystemExit(f"no answer from Gemini ({getattr(e, 'reason', e)}): check the connection, or use --engine voxcpm") from None
            time.sleep(3)


def speak(text, voice, style=None, model=MODEL):
    """Returns (float32 samples, sample rate)."""
    import soundfile as sf

    part = {"type": "text", "text": text}
    if style:
        part["annotations"] = [{"type": "speech_metadata", "style": style}]
    r = call("interactions", {"model": model, "input": [{"type": "user_input", "content": [part]}], "response_format": {"type": "audio"},
                              "generation_config": {"speech_config": [{"voice": VOICES.get(voice, voice)}]}})
    audio = [c["data"] for s in r.get("steps", []) if s.get("type") == "model_output" for c in s.get("content", []) if c.get("type") == "audio"]
    if not audio:
        raise SystemExit(f"Gemini returned no audio: {json.dumps(r)[:300]}")
    return sf.read(io.BytesIO(base64.b64decode(audio[-1])), dtype="float32")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", default="pt-BR")
    ap.add_argument("--gender")
    ap.add_argument("--search")
    a = ap.parse_args()
    q = {"language_code": a.lang, "page_size": 200, **({"gender": a.gender} if a.gender else {}), **({"search": a.search} if a.search else {})}
    for v in call("voices?" + urllib.parse.urlencode(q)).get("voices", []):
        print(" | ".join(str(v.get(f, "")) for f in ("id", "gender", "pitch", "persona", "description")))


if __name__ == "__main__":
    main()
