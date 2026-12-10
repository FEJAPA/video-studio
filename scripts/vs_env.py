"""Shared paths for video-studio scripts. Runtime data lives in ~/.video-studio (venv, engine, models)."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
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


def probe_duration(path):
    out = subprocess.run([ffmpeg("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout.strip()
    return float(out)
