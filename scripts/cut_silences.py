"""Jump-cut a talking clip: removes pauses and (optionally) reframes to 1080x1920.
  python cut_silences.py <in.mp4> <out.mp4> [--db -32] [--min 0.35] [--pre 0.08] [--post 0.12] [--vertical]
Writes <out>.map.json with the kept segments [{src_start, src_end, out_start}]. Transcribe the OUTPUT afterwards."""
import argparse
import json
import re
import subprocess
from pathlib import Path

from vs_env import ffmpeg, probe_duration


def silences(path, db, min_len):
    r = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(path), "-af", f"silencedetect=noise={db}dB:d={min_len}", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", r.stderr)]
    return list(zip(starts, ends + [None] * (len(starts) - len(ends))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--db", type=float, default=-32)
    ap.add_argument("--min", type=float, default=0.35)
    ap.add_argument("--pre", type=float, default=0.08)
    ap.add_argument("--post", type=float, default=0.12)
    ap.add_argument("--vertical", action="store_true", help="center-crop/scale to 1080x1920")
    a = ap.parse_args()
    dur = probe_duration(a.src)
    keep, cur = [], 0.0
    for s, e in silences(a.src, a.db, a.min):
        e = dur if e is None else e
        seg_end = min(dur, s + a.post)
        if seg_end - cur > 0.05:
            keep.append((max(0.0, cur), seg_end))
        cur = max(cur, e - a.pre)
    if dur - cur > 0.05:
        keep.append((cur, dur))
    if not keep:
        keep = [(0.0, dur)]
    vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1" if a.vertical else "null"
    parts, labels = [], []
    for i, (s, e) in enumerate(keep):
        parts.append(f"[0:v]trim={s:.3f}:{e:.3f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS[a{i}]")
        labels.append(f"[v{i}][a{i}]")
    graph = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(keep)}:v=1:a=1[vc][ac];[vc]{vf},fps=30[vo]"
    script = Path(a.out).with_suffix(".filter.txt")
    script.write_text(graph, encoding="utf-8")
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", a.src, "-/filter_complex", str(script), "-map", "[vo]", "-map", "[ac]",
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", a.out], check=True)
    script.unlink(missing_ok=True)
    out_map, t = [], 0.0
    for s, e in keep:
        out_map.append({"src_start": round(s, 3), "src_end": round(e, 3), "out_start": round(t, 3)})
        t += e - s
    Path(a.out).with_suffix(".map.json").write_text(json.dumps(out_map, indent=1), encoding="utf-8")
    print(json.dumps({"out": a.out, "src_s": round(dur, 2), "out_s": round(t, 2), "removed_s": round(dur - t, 2), "cuts": len(keep) - 1}))


if __name__ == "__main__":
    main()
