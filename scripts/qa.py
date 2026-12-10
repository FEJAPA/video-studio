"""Quality checks for a job.
  python qa.py stills <job> [--at 1.5,4]   render one still per scene (+ extra times) and a contact sheet qa/sheet.png
  python qa.py video <file.mp4> [--every 3] frames every N s from a rendered video + sheet, duration, loudness
  python qa.py validate <job>               static checks of timeline.json (assets, timing, safe zone, text length)
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from vs_env import ENGINE, ffmpeg, probe_duration

SAFE = {"x0": 80, "x1": 940, "y0": 250, "y1": 1440}  # universal safe box (references/platforms.md)


def sheet(pngs, out, cols=4):
    if not pngs:
        return
    tmp = Path(tempfile.mkdtemp())
    for i, p in enumerate(pngs):
        shutil.copy(p, tmp / f"s{i:03d}.png")
    rows = (len(pngs) + cols - 1) // cols
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(tmp / "s%03d.png"), "-vf",
                    f"scale=360:-1,tile={cols}x{rows}:padding=8:color=0x222222", "-frames:v", "1", str(out)], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"sheet: {out}")


def stills(job, at):
    job = Path(job).resolve()
    cmd = ["node", str(ENGINE / "render.mjs"), str(job), "--stills"]
    if at:
        cmd += ["--at", at]
    subprocess.run(cmd, cwd=ENGINE, check=True, shell=False)
    qa = Path(job) / "qa"
    sheet(sorted(qa.glob("still-*.png")), qa / "sheet.png")


def loudness(path):
    r = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return (float(i[-1]) if i else None, float(tp[-1]) if tp else None)


def video(path, every):
    path = Path(path)
    d = probe_duration(path)
    out = path.parent / "qa-frames"
    out.mkdir(exist_ok=True)
    for f in out.glob("*.png"):
        f.unlink()
    t, n = 0.5, 0
    while t < d:
        n += 1
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(path), "-frames:v", "1", "-vf", "scale=540:-1",
                        str(out / f"f{n:03d}-{t:05.1f}s.png")], check=True)
        t += every
    sheet(sorted(out.glob("f*.png")), out / "sheet.png")
    lufs, tp = loudness(path)
    print(json.dumps({"duration_s": round(d, 2), "integrated_lufs": lufs, "true_peak_dbtp": tp, "frames": n}))


def validate(job):
    job = Path(job)
    t = json.loads((job / "timeline.json").read_text(encoding="utf-8"))
    probs, warn = [], []
    cursor = 0.0
    for i, s in enumerate(t.get("scenes", [])):
        st = s.get("start", cursor)
        if abs(st - cursor) > 0.05 and "start" in s:
            warn.append(f"scene {i+1}: starts at {st}s, previous ended at {cursor:.2f}s (gap/overlap)")
        cursor = st + s["duration"]
        bg = s.get("background") or {}
        if bg.get("src") and not (job / bg["src"]).exists():
            probs.append(f"scene {i+1}: missing background file {bg['src']}")
        for j, l in enumerate(s.get("layers", [])):
            tag = f"scene {i+1} layer {j+1} ({l.get('type')})"
            if l.get("src") and not (job / l["src"]).exists():
                probs.append(f"{tag}: missing file {l['src']}")
            x, y = l.get("x", 540), l.get("y", 860)
            if not (SAFE["x0"] <= x <= SAFE["x1"] + 60 and SAFE["y0"] <= y <= SAFE["y1"]):
                warn.append(f"{tag}: center ({x},{y}) outside the universal safe box")
            txt = l.get("text") or ""
            if l.get("type") == "title" and len(txt.split()) > 9:
                warn.append(f"{tag}: title has {len(txt.split())} words (max ~8 for a hook)")
            if (l.get("at", 0) or 0) >= s["duration"]:
                probs.append(f"{tag}: at={l.get('at')} is after the scene ends ({s['duration']}s)")
    total = cursor
    a = t.get("audio", {})
    for k in ("voice", "music"):
        if a.get(k):
            p = job / a[k]["src"]
            if not p.exists():
                probs.append(f"audio.{k}: missing {a[k]['src']}")
            elif k == "voice":
                vd = probe_duration(p) + a[k].get("start", 0)
                if vd > total + 0.05:
                    probs.append(f"voice ends at {vd:.2f}s but the video ends at {total:.2f}s: lengthen scenes")
                elif total - vd > 1.5:
                    warn.append(f"{total - vd:.1f}s of video after the voice ends (fine for an end card, otherwise trim)")
    for x in a.get("sfx", []):
        if not (job / x["src"]).exists():
            probs.append(f"sfx missing {x['src']}")
    cap = t.get("captions") or {}
    if cap.get("src") and not (job / cap["src"]).exists():
        probs.append(f"captions file missing {cap['src']}")
    y = cap.get("y", 1240)  # engine default (types.ts Captions.y)
    if cap and not (900 <= y <= 1380):
        warn.append(f"captions y={y} outside the recommended band 1000-1300")
    if total > 90:
        warn.append(f"video is {total:.0f}s; short-form sweet spot is 15-60s")
    print(json.dumps({"duration_s": round(total, 2), "problems": probs, "warnings": warn}, ensure_ascii=False, indent=2))
    return not probs


if __name__ == "__main__":
    cmd, target = sys.argv[1], sys.argv[2]
    opts = sys.argv[3:]
    get = lambda k, d=None: opts[opts.index(k) + 1] if k in opts else d
    if cmd == "stills":
        stills(target, get("--at"))
    elif cmd == "video":
        video(target, float(get("--every", 3)))
    elif cmd == "validate":
        sys.exit(0 if validate(target) else 1)
    else:
        sys.exit(__doc__)
