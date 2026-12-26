"""Quality checks for a job.
  python qa.py stills <job> [--at 1.5,4]   render one still per scene (+ extra times) and a contact sheet qa/sheet.png
  python qa.py video <file.mp4> [--every 3] frames every N s from a rendered video + sheet, duration, loudness,
                                            stretches that are black, frozen or silent, cuts.png (one row per cut), cover.png (first frame)
  python qa.py validate <job>               static checks of timeline.json (assets, timing, safe zone, text length)
                                            and signs of a template look, compared with the last jobs
"""
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from footage import find_cuts, strip
from lib.vs_env import ENGINE, ffmpeg, probe_duration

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
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return (float(i[-1]) if i else None, float(tp[-1]) if tp else None)


def dead_stretches(path):
    """Black picture, frozen picture (4 s or more) and silence (1.2 s or more) in the finished file."""
    r = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(path), "-vf", "blackdetect=d=0.3:pix_th=0.05,freezedetect=n=-60dB:d=4",
                        "-af", "silencedetect=n=-45dB:d=1.2", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    black = [f"black {a}-{b}s" for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r)]
    frozen = [f"frozen from {float(a):.1f}s" for a in re.findall(r"freeze_start: ([\d.]+)", r)]
    silent = [f"silent from {float(a):.1f}s" for a in re.findall(r"silence_start: (-?[\d.]+)", r)]
    return black + frozen + silent


def voice_over_music(job, audio, captions):
    """How many dB the narration stands above the music while it speaks. Nobody has to listen to know it is buried."""
    v, m = audio.get("voice"), audio.get("music")
    if not (v and m and (job / v["src"]).exists() and (job / m["src"]).exists()):
        return None
    lv, lm = loudness(job / v["src"])[0], loudness(job / m["src"])[0]
    words = captions.get("words") or (captions.get("src") and (job / captions["src"]).exists() and json.loads((job / captions["src"]).read_text(encoding="utf-8-sig")))
    kept = m.get("volume", 0.5) * (m.get("duck", 0.3) if words else 1)  # as in the engine: the music goes down under the caption words
    if lv is None or lm is None or lm < -60 or lv < -60 or kept <= 0 or v.get("volume", 1) <= 0:
        return None
    return lv + 20 * math.log10(v.get("volume", 1)) - lm - 20 * math.log10(kept)


def look(t):
    """The parts of a timeline that make two videos look alike."""
    th = t.get("theme") or {}
    return {
        "title font": th.get("fontDisplay", "Anton"),
        "accent": str(th.get("accent", "#FFE14D")).lower(),
        "captions": (t.get("captions") or {}).get("preset", "karaoke-pop"),
        "opening": "+".join([((t["scenes"][0].get("background") or {}).get("type", "solid")), *[l["type"] for l in t["scenes"][0].get("layers", [])]]),
    }


def template_signs(job, t):
    """Warnings for what references/human-look.md lists."""
    sc, warn = t["scenes"], []
    layers = [l for s in sc for l in s.get("layers", [])]
    trans = [s["transitionIn"] for s in sc[1:] if s.get("transitionIn", "cut") != "cut"]
    if len(trans) > 2 or len(set(trans)) > 1:
        warn.append(f"{len(trans)} transition effects of {len(set(trans))} type(s): keep at most 2, of one type, and use cut elsewhere")
    real = sum(1 for s in sc if (s.get("background") or {}).get("type") in ("image", "video") or any(l["type"] in ("image", "video", "bars", "chat", "prompt") for l in s.get("layers", [])))
    if real * 2 < len(sc):
        warn.append(f"only {real} of {len(sc)} scenes show something specific (footage, screenshot, drawing, data)")
    pops = sum(1 for l in layers if l.get("anim", "pop") in ("pop", "slam", "stamp"))
    if pops > 2:
        warn.append(f"{pops} of {len(layers)} layers pop in (pop is also the default when anim is missing): keep 1 or 2")
    if any(l["type"] == "emoji" or l.get("emoji") for l in layers):
        warn.append("emoji used as illustration")
    end = max((s.get("start", 0) + s["duration"] for s in sc), default=0) if any("start" in s for s in sc) else sum(s["duration"] for s in sc)
    n = len((t.get("audio") or {}).get("sfx") or [])
    if n > max(4, round(4 * end / 30)):
        warn.append(f"{n} sound effects in {end:.0f}s: keep about 4 per 30 s")
    mine = look(t)
    recent = [p for p in job.resolve().parent.glob("*/timeline.json") if p.parent != job.resolve()]
    for p in sorted(recent, key=lambda p: p.stat().st_mtime, reverse=True)[:5]:
        try:
            other = look(json.loads(p.read_text(encoding="utf-8-sig")))
        except Exception:
            continue
        same = [k for k in mine if mine[k] == other[k]]
        if len(same) >= 3:
            warn.append(f"looks like {p.parent.name}: same {', '.join(same)}")
    return warn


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
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(path), "-frames:v", "1", str(out / "cover.png")], check=True)
    lufs, tp = loudness(path)
    cuts = find_cuts(path)
    if cuts:  # each row: 0.2 s before, last frame, first frame, 0.2 s after
        shown = cuts[:: -(-len(cuts) // 10)]
        print("cuts sheet:", strip(path, [c + k for c in shown for k in (-0.2, -0.05, 0.02, 0.2)], out / "cuts.png", cols=4, width=200))
    print(json.dumps({"cuts": cuts, "duration_s": round(d, 2), "integrated_lufs": lufs, "true_peak_dbtp": tp, "frames": n, "dead": dead_stretches(path)}))


def validate(job):
    job = Path(job)
    t = json.loads((job / "timeline.json").read_text(encoding="utf-8-sig"))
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
            n, shown = len(txt.split()), min(l.get("dur", 99), s["duration"] - (l.get("at", 0) or 0))
            need = 0.4 if n <= 2 else 0.75 * (0.5 + 0.3 * n)
            if l.get("type") in ("title", "text", "quote") and n and shown < need:
                warn.append(f"{tag}: {n} words on screen for {shown:.1f}s; a first reading takes {need:.1f}s")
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
    over = voice_over_music(job, a, t.get("captions") or {})
    if over is not None and over < (6 if "room" in Path(a["music"]["src"]).stem else 10):
        warn.append(f"the voice is only {over:.0f} dB above the music: lower the music volume or duck (duck only works with captions), or run make_room.py")
    for x in a.get("sfx", []):
        if not (job / x["src"]).exists():
            probs.append(f"sfx missing {x['src']}")
    cap = t.get("captions") or {}
    if cap.get("src") and not (job / cap["src"]).exists():
        probs.append(f"captions file missing {cap['src']}")
    y = cap.get("y", 1180)  # engine default (types.ts Captions.y)
    if cap and not (900 <= y <= 1380):
        warn.append(f"captions y={y} outside the recommended band 1000-1300")
    if total > 90:
        warn.append(f"video is {total:.0f}s; short-form sweet spot is 15-60s")
    if job.resolve().parent.parent.name != "formats":  # the bundled examples show a structure, not a finished look
        warn += template_signs(job, t)
    print(json.dumps({"duration_s": round(total, 2), **({"voice_over_music_db": round(over, 1)} if over is not None else {}), "problems": probs, "warnings": warn}, ensure_ascii=False, indent=2))
    return not probs


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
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
