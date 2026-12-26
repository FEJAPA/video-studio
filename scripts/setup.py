"""Prepares ~/.video-studio: syncs the Remotion engine, installs npm packages when package.json changed,
and checks the Python venv. Safe to run every time (fast when nothing changed).
Usage: python setup.py [--check]"""
import filecmp
import shutil
import subprocess
import sys

from lib.vs_env import ENGINE, HOME, SKILL, VENV_PY

SRC = SKILL / "engine"
FILES = ["package.json", "tsconfig.json", "remotion.config.ts", "render.mjs"]


def sync():
    ENGINE.mkdir(parents=True, exist_ok=True)
    pkg_changed = not (ENGINE / "package.json").exists() or not filecmp.cmp(SRC / "package.json", ENGINE / "package.json", shallow=False)
    for f in FILES:
        shutil.copy2(SRC / f, ENGINE / f)
    if (ENGINE / "src").exists():
        shutil.rmtree(ENGINE / "src")
    shutil.copytree(SRC / "src", ENGINE / "src")
    if pkg_changed or not (ENGINE / "node_modules").exists():
        print("npm install (first run takes 1-3 min)...")
        subprocess.run("npm install --no-audit --no-fund", cwd=ENGINE, shell=True, check=True)
    print(f"engine ready: {ENGINE}")


def check_venv():
    if not VENV_PY.exists():
        print(f"MISSING venv: {VENV_PY}. See references/setup.md to create it (Python 3.12 + torch cu128, faster-whisper, voxcpm, kokoro, piper-tts, num2words, librosa).")
        return False
    code = "import torch,faster_whisper,voxcpm,kokoro,num2words,librosa,soundfile;print('cuda',torch.cuda.is_available())"
    r = subprocess.run([str(VENV_PY), "-c", code], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("venv:", r.stdout.strip() or r.stderr.strip()[-300:])
    return r.returncode == 0


if __name__ == "__main__":
    HOME.mkdir(parents=True, exist_ok=True)
    if "--check" not in sys.argv:
        sync()
    ok = check_venv()
    sys.exit(0 if ok else 1)
