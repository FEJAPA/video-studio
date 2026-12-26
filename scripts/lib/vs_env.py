"""Shared paths for video-studio scripts. Runtime data lives in ~/.video-studio (venv, engine, models)."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):  # a Windows console in another code page must not break or garble accents
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

SKILL = Path(__file__).resolve().parents[2]
HOME = Path(os.environ.get("VIDEO_STUDIO_HOME", Path.home() / ".video-studio"))
VENV_PY = HOME / "venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
ENGINE = HOME / "engine"
MODELS = HOME / "models"


def ffmpeg(name="ffmpeg"):
    found = shutil.which(name)
    if found:
        return found
    # Windows winget install location
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    for p in base.glob(f"Gyan.FFmpeg*/**/bin/{name}.exe"):
        return str(p)
    # ffmpeg shipped with Remotion
    for p in (ENGINE / "node_modules" / "@remotion").glob(f"compositor-*/{name}*"):
        return str(p)
    sys.exit(f"{name} not found: install it (winget install Gyan.FFmpeg / brew install ffmpeg)")


def run(cmd, **kw):
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def _short_error(kind, e, tb):
    """One readable line for the mistakes that are not bugs (missing file, broken JSON, a file FFmpeg cannot read)."""
    if isinstance(e, FileNotFoundError):
        print(f"not found: {e.filename}", file=sys.stderr)
    elif isinstance(e, json.JSONDecodeError):
        print(f"invalid JSON at line {e.lineno}, column {e.colno}: {e.msg}", file=sys.stderr)
    elif isinstance(e, subprocess.CalledProcessError):
        said = (e.stderr.decode("utf-8", "replace") if isinstance(e.stderr, bytes) else e.stderr or "").strip().splitlines()
        print(f"{Path(str(e.cmd[0])).stem} failed" + (f": {said[-1]}" if said else " (its message is above)"), file=sys.stderr)
    else:
        sys.__excepthook__(kind, e, tb)


sys.excepthook = _short_error


def has_audio(path):
    if not Path(path).exists():
        raise FileNotFoundError(2, "not found", str(path))
    return bool(subprocess.run([ffmpeg("ffprobe"), "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(path)],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stdout.strip())


def probe_duration(path):
    if not Path(path).exists():
        raise FileNotFoundError(2, "not found", str(path))
    out = subprocess.run([ffmpeg("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stdout.strip()
    return float(out)
