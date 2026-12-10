# Runtime setup

Everything runs locally. Nothing here needs an account or API key. Total disk: about 6-7 GB.

| Piece | Where | Size |
|---|---|---|
| Python 3.12 venv (torch CUDA, faster-whisper, kokoro, piper-tts, librosa) | `~/.video-studio/venv` | ~5 GB |
| Remotion engine (copied from `SKILL/engine` by `setup.py`) | `~/.video-studio/engine` | ~300 MB + Chrome Headless Shell (~130 MB, first render) |
| Whisper large-v3-turbo, Kokoro-82M | `~/.cache/huggingface` | ~1.9 GB |
| Piper voices (fallback) | `~/.video-studio/models/piper` | ~60-120 MB each |

Requirements: Node 18+, FFmpeg 6+ on PATH (Windows: `winget install Gyan.FFmpeg`), an NVIDIA GPU is optional
(CPU works, transcription and Kokoro are slower).

Download sources (all free, no account): PyTorch wheels from download.pytorch.org; Python packages from PyPI;
Kokoro-82M from Hugging Face `hexgrad/Kokoro-82M`; Whisper `large-v3-turbo` (CTranslate2 build pulled by
faster-whisper from Hugging Face); Piper voices from Hugging Face `rhasspy/piper-voices`; Remotion and its
Chrome Headless Shell from npm/Google; fonts from Google Fonts at first render.

## Install (ask the user before running)

Windows (PowerShell). On macOS/Linux use `venv/bin/python` and the CPU or default torch wheel.

```powershell
$R = "$env:USERPROFILE\.video-studio"
python -m pip install uv
$env:UV_PYTHON_INSTALL_DIR = "$R\python"     # keep uv's Python out of AppData (sandboxed apps redirect it)
$env:UV_CACHE_DIR = "$R\uv-cache"
$env:UV_SYSTEM_CERTS = "1"                   # use the OS certificate store (antivirus/proxy TLS inspection)
python -m uv python install 3.12
python -m uv venv "$R\venv" --python 3.12
python -m uv pip install --python "$R\venv\Scripts\python.exe" torch torchaudio --index-url https://download.pytorch.org/whl/cu128
python -m uv pip install --python "$R\venv\Scripts\python.exe" faster-whisper kokoro "misaki[en]" piper-tts librosa soundfile numpy truststore
python "<SKILL>\scripts\setup.py"
```

Use `cu128` wheels for RTX 50xx (Blackwell); older NVIDIA GPUs also work with them. Without an NVIDIA GPU use
the default PyPI `torch`.

## Known issues (all handled in the scripts)

- `faster-whisper` + new PyAV: `open() got an unexpected keyword argument 'metadata_errors'`. `transcribe.py`
  decodes audio with FFmpeg instead.
- ctranslate2 on Windows needs cuBLAS/cuDNN DLLs: `transcribe.py` adds `torch/lib` to the DLL path.
- FFmpeg 7+ removed `-filter_complex_script`; `cut_silences.py` uses `-/filter_complex <file>`.
- Hugging Face downloads behind TLS inspection: the scripts call `truststore.inject_into_ssl()`.
- First render downloads Chrome Headless Shell and Google Fonts (needs internet once).
