"""Reads and corrects footage.
  python footage.py read <video>  [--sheet out.png]     cuts, shot lengths, light, colours, movement, loudness: use it on the user's
                                                        clip before editing, or on a reference video to learn its rhythm
  python footage.py grade <in.mp4> <out.mp4> [--strength 1] [--neutral] [--warm 0.1] [--saturation 1] [--lut file.cube]
                                                        lifts dark or flat footage; writes <out>.compare.png (before | after)
Take from a reference its rhythm and structure, never its pictures, words, music or voice."""
import argparse
import json
import re
import subprocess
from pathlib import Path

import numpy as np

from lib.vs_env import ffmpeg


def probe(path):
    out = subprocess.run([ffmpeg("ffprobe"), "-v", "error", "-show_entries",
                          "stream=codec_type,width,height,avg_frame_rate,color_transfer:format=duration", "-of", "json", str(path)],
                         capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stdout
    d = json.loads(out)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    n, m = map(int, v["avg_frame_rate"].split("/"))
    return {"w": v["width"], "h": v["height"], "fps": n / max(1, m), "s": float(d["format"]["duration"]),
            "audio": any(s["codec_type"] == "audio" for s in d["streams"]),
            "hdr": v.get("color_transfer") in ("smpte2084", "arib-std-b67")}


def small(path, fps, w=48, h=80):
    """The video as tiny RGB frames, enough to judge cuts, light and colour."""
    raw = subprocess.run([ffmpeg(), "-v", "error", "-i", str(path), "-vf", f"fps={fps},scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(np.int16)


def find_cuts(path, fps=None):
    """Seconds where the picture changes at once. A cut stands out from the movement around it."""
    fps = fps or min(30, probe(path)["fps"])
    f = small(path, fps)
    if len(f) < 3:
        return []
    d = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2, 3))
    cuts = []
    for i, x in enumerate(d):
        near = np.concatenate([d[max(0, i - 6):i], d[i + 1:i + 7]])
        if x > 9 and x > 3.5 * (np.median(near) + 0.8) and x >= near.max() and (not cuts or (i + 1) / fps - cuts[-1] > 0.2):
            cuts.append(round((i + 1) / fps, 2))
    return cuts


def light(frames):
    y = (frames @ np.array([0.2126, 0.7152, 0.0722])).ravel()
    return [round(float(v)) for v in np.percentile(y, [2, 50, 98])]


def colours(frames, n=5):
    q = (frames.reshape(-1, 3) // 32).astype(int)
    keys, counts = np.unique(q @ np.array([64, 8, 1]), return_counts=True)
    top = keys[np.argsort(-counts)[:n]]
    return ["#%02x%02x%02x" % tuple(int(v) * 32 + 16 for v in (k // 64, k // 8 % 8, k % 8)) for k in top]


def strip(path, times, out, cols=6, width=240):
    """Contact sheet of exact moments."""
    parts = []
    for t in times:
        raw = subprocess.run([ffmpeg(), "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", str(path), "-frames:v", "1", "-vf", f"scale={width}:-2", "-f", "image2pipe", "-c:v", "png", "-"],
                             capture_output=True).stdout
        if raw:
            parts.append(raw)
    if not parts:
        return None
    rows = (len(parts) + cols - 1) // cols
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-f", "image2pipe", "-c:v", "png", "-i", "-", "-vf", f"tile={cols}x{rows}:padding=6:color=0x222222", "-frames:v", "1", str(out)],
                   input=b"".join(parts), check=True)
    return str(out)


def read(path, sheet):
    p = probe(path)
    fps = min(30, p["fps"])
    f = small(path, fps)
    cuts = find_cuts(path, fps)
    edges = [0, *cuts, p["s"]]
    lengths = np.diff(edges)
    move = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2, 3))
    out = {"seconds": round(p["s"], 1), "size": f"{p['w']}x{p['h']}", "fps": round(p["fps"], 2), "hdr": p["hdr"],
           "shots": len(lengths), "shot_s": {"shortest": round(float(lengths.min()), 1), "median": round(float(np.median(lengths)), 1), "longest": round(float(lengths.max()), 1)},
           "cuts": cuts[:40], "cuts_by_third": [sum(p["s"] * k / 3 <= c < p["s"] * (k + 1) / 3 for c in cuts) for k in range(3)],
           "still_share": round(float((move < 0.4).mean()), 2), "light_p2_p50_p98": light(f[:: max(1, len(f) // 40)]), "colours": colours(f[:: max(1, len(f) // 40)])}
    if p["audio"]:
        r = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(path), "-vn", "-af", "silencedetect=n=-35dB:d=0.35,ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
        i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
        out["lufs"] = float(i[-1]) if i else None
        out["pause_share"] = round(sum(map(float, re.findall(r"silence_duration: ([\d.]+)", r))) / p["s"], 2)
    mids = [(a + b) / 2 for a, b in zip(edges, edges[1:])]
    out["sheet"] = strip(path, mids[:: max(1, -(-len(mids) // 24))], sheet or Path(path).with_suffix(".shots.png"))
    print(json.dumps(out))


def grade(src, dst, a):
    p = probe(src)
    if p["hdr"]:
        raise SystemExit("HDR footage: export it as SDR (Rec.709) first; grading it here would wash the colours out")
    f = small(src, max(0.2, min(2, 24 / p["s"])))
    lo, mid, hi = light(f)
    k = a.strength
    # Stretch towards full range and lift the middle, with limits so night stays night.
    black = min(lo, 60) * 0.8 * k / 255
    white = 1 - min(255 - hi, 90) * 0.8 * k / 255
    m = np.clip((mid / 255 - black) / (white - black), 0.02, 0.98)
    goal = np.clip(m, 0.36, 0.6)
    gamma = float(np.clip(1 + (np.log(m) / np.log(goal) - 1) * k, 0.75, 1.7))
    # Light is changed on the luma alone, so colours keep their hue; a stretched picture gets part of its colour back.
    sat = a.saturation * min(1.25, 1 + (1 / (white - black) - 1) * 0.6)
    vf = [f"lutyuv=y='16+219*pow(clip(((val-16)/219-{black:.4f})/{white - black:.4f},0,1),{1 / gamma:.4f})':u='clip(128+(val-128)*{sat:.3f},16,240)':v='clip(128+(val-128)*{sat:.3f},16,240)'"]
    y = f @ np.array([0.2126, 0.7152, 0.0722])
    grey = f[(y > 60) & (y < 220) & (f.max(axis=3) - f.min(axis=3) < 60)]  # near-neutral pixels tell the colour cast
    cast = (grey.mean(axis=0) / grey.mean() - 1) if len(grey) > 200 else np.zeros(3)
    if a.neutral:
        r, g, b = 1 / (1 + cast * 0.8)
        vf.append(f"colorchannelmixer=rr={r:.3f}:gg={g:.3f}:bb={b:.3f}")
    if a.warm:
        vf.append(f"colorbalance=rm={a.warm:.3f}:bm={-a.warm:.3f}")
    cwd = None
    if a.lut:
        lut = Path(a.lut).resolve()
        cwd = lut.parent  # a drive letter in the path would break the filter syntax
        vf.append(f"lut3d='{lut.name}'")
    src, dst = Path(src).resolve(), Path(dst).resolve()
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(src), "-vf", "format=yuv420p," + ",".join(vf) + ",format=yuv420p", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-g", "30", "-c:a", "copy", str(dst)], check=True, cwd=cwd)
    side = dst.with_name(dst.stem + ".compare.png")
    expr = "+".join(f"eq(n,{int(p['s'] * p['fps'] * q)})" for q in (0.15, 0.5, 0.85))
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(src), "-i", str(dst), "-filter_complex",
                    f"[0:v]select='{expr}',scale=300:-2[a];[1:v]select='{expr}',scale=300:-2[b];[a][b]hstack,tile=3x1:padding=10", "-frames:v", "1", "-fps_mode", "passthrough", str(side)], check=True)
    print(json.dumps({"out": str(dst), "light_before": [lo, mid, hi], "light_after": light(small(dst, max(0.2, min(2, 24 / p["s"])))), "gamma": round(gamma, 2),
                      "colour_cast_rgb": [round(float(c), 3) for c in cast], "compare": str(side)}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("read")
    r.add_argument("src")
    r.add_argument("--sheet")
    g = sub.add_parser("grade")
    g.add_argument("src")
    g.add_argument("out")
    g.add_argument("--strength", type=float, default=1)
    g.add_argument("--neutral", action="store_true", help="also remove the colour cast (not when the place itself is coloured, like a cream wall or a sunset)")
    g.add_argument("--warm", type=float, default=0)
    g.add_argument("--saturation", type=float, default=1)
    g.add_argument("--lut")
    a = ap.parse_args()
    read(a.src, a.sheet) if a.cmd == "read" else grade(a.src, a.out, a)
