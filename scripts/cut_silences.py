"""Jump-cut a talking clip: removes pauses, takes one stretch of a long recording and reframes to 1080x1920.
  python cut_silences.py <in.mp4> <out.mp4> [--db -32] [--min 0.35] [--pre 0.08] [--post 0.12] [--vertical]
                         [--frame 0.5 | blur | stack:0.25,0.75] [--from 61.2 --to 98.4] [--words captions.json]
  python cut_silences.py --lines captions.json      the transcript by sentence with its times, to choose stretches of a long video
--frame (implies --vertical) says what a wide picture becomes: the centre of the crop as a share of the width (0 left, 1 right),
`blur` keeps the whole picture over a blurred copy, `stack:a,b` puts two people one above the other. Look at a frame first.
--words is the transcript of the INPUT: a word said so quietly that it sounds like a pause is kept, and --from/--to move to the nearest sentence.
Writes <out>.map.json with the kept segments [{src_start, src_end, out_start}]. Transcribe the OUTPUT afterwards."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from lib.vs_env import ffmpeg, has_audio, probe_duration

FADE = 0.012  # a join in the middle of a sound wave clicks


def silences(path, db, min_len):
    r = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(path), "-af", f"silencedetect=noise={db}dB:d={min_len}", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", r.stderr)]
    return list(zip(starts, ends + [None] * (len(starts) - len(ends))))


def sentences(words):
    out = [[]]
    for i, w in enumerate(words):
        out[-1].append(w)
        gap = words[i + 1]["start"] - w["end"] if i + 1 < len(words) else 0
        if re.search(r"[.!?…]$", w["text"]) or gap > 1.2:
            out.append([])
    return [s for s in out if s]


def lines(path):
    for i, s in enumerate(sentences(json.loads(Path(path).read_text(encoding="utf-8-sig"))), 1):
        print(f'{i:>3}  {s[0]["start"]:7.2f}-{s[-1]["end"]:<7.2f} {" ".join(w["text"] for w in s)}')


def to_gap(t, words, edge):
    """The start (or end) of the nearest sentence, or of the nearest word when no sentence is within a second."""
    near = min((s[0 if edge == "start" else -1][edge] for s in sentences(words)), key=lambda x: abs(x - t), default=t)
    return near if abs(near - t) <= 1 else min((w[edge] for w in words), key=lambda x: abs(x - t))


def pieces(quiet, a, b, pre, post, words=()):
    """Stretches of [a, b] to keep: all but the pauses, minus the air left around each one."""
    keep, cur = [], a
    for s, e in quiet:
        lo = s + post if s > a else s  # nothing to breathe out before the first word or in after the last
        hi = b if e is None or e >= b else e - pre
        for w in words:  # a word said very quietly is still a word: it moves the start of the cut, or splits the pause in two
            if max(lo, a) < w["end"] <= (b if e is None else min(e, b)):  # one that ends after the pause only has an early start in the transcript
                if w["start"] > lo:
                    if lo - cur > 0.05:
                        keep.append((cur, lo))
                    cur = max(cur, w["start"])
                lo = w["end"]
        if hi <= max(lo, a) or lo >= b:
            continue
        if lo - cur > 0.05:
            keep.append((cur, lo))
        cur = max(cur, hi)
    if b - cur > 0.05:
        keep.append((cur, b))
    return keep or [(a, b)]


def framing(mode):
    fill = "scale=1080:{h}:force_original_aspect_ratio=increase:force_divisible_by=2,crop=1080:{h}:'clip(iw*{x}-540,0,iw-1080)':(ih-{h})/2"
    if mode == "blur":
        return (f"split[p][q];[p]{fill.format(h=1920, x=0.5)},boxblur=40:2,eq=brightness=-0.12[bg];"
                "[q]scale=1080:1920:force_original_aspect_ratio=decrease:force_divisible_by=2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1")
    if mode.startswith("stack:"):
        x1, x2 = (share(v) for v in mode[6:].split(","))
        return f"split[p][q];[p]{fill.format(h=960, x=x1)}[top];[q]{fill.format(h=960, x=x2)}[low];[top][low]vstack,setsar=1"
    return fill.format(h=1920, x=share(mode)) + ",setsar=1"


def share(v):
    x = float(v)
    if not 0 <= x <= 1:
        raise ValueError
    return x


def main():
    if sys.argv[1:2] == ["--lines"] and len(sys.argv) == 3:
        return lines(sys.argv[2])
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--db", type=float, default=-32)
    ap.add_argument("--min", type=float, default=0.35)
    ap.add_argument("--pre", type=float, default=0.08)
    ap.add_argument("--post", type=float, default=0.12)
    ap.add_argument("--vertical", action="store_true", help="fill 1080x1920 from the centre")
    ap.add_argument("--frame", help="0 to 1, blur, or stack:a,b")
    ap.add_argument("--from", dest="a", type=float, default=0)
    ap.add_argument("--to", dest="b", type=float)
    ap.add_argument("--words")
    a = ap.parse_args()
    try:
        vf = framing(a.frame or "0.5") if a.vertical or a.frame else "null"
    except ValueError:
        ap.error("--frame takes a number from 0 to 1, blur, or stack:0.25,0.75")
    if not has_audio(a.src):
        ap.exit(1, "no sound in this file: there are no pauses to find. Use it as a background video in timeline.json.\n")
    dur = probe_duration(a.src)
    words = json.loads(Path(a.words).read_text(encoding="utf-8-sig")) if a.words else []
    first, last = max(0, a.a), min(dur, a.b or dur)
    if words and a.a:
        first = max(0, to_gap(first, words, "start") - a.pre)
    if words and a.b:
        last = min(dur, to_gap(last, words, "end") + a.post)
    if last - first < 0.2:
        ap.error(f"nothing between {first:.2f}s and {last:.2f}s (the file has {dur:.2f}s)")
    keep = pieces(silences(a.src, a.db, a.min), first, last, a.pre, a.post, words)
    parts, labels = [], []
    for i, (s, e) in enumerate(keep):
        s, e = s - first, e - first
        parts.append(f"[0:v]trim={s:.3f}:{e:.3f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS,"
                     f"afade=t=in:d={FADE},afade=t=out:st={e - s - FADE:.3f}:d={FADE}[a{i}]")
        labels.append(f"[v{i}][a{i}]")
    graph = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(keep)}:v=1:a=1[vc][ac];[vc]{vf},fps=30[vo]"
    script = Path(a.out).with_suffix(".filter.txt")
    script.write_text(graph, encoding="utf-8")
    try:
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-ss", f"{first:.3f}", "-t", f"{last - first:.3f}", "-i", a.src, "-/filter_complex", str(script), "-map", "[vo]", "-map", "[ac]",
                        "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out], check=True)
    finally:
        script.unlink(missing_ok=True)
    out_map, t = [], 0.0
    for s, e in keep:
        out_map.append({"src_start": round(s, 3), "src_end": round(e, 3), "out_start": round(t, 3)})
        t += e - s
    Path(a.out).with_suffix(".map.json").write_text(json.dumps(out_map, indent=1), encoding="utf-8")
    print(json.dumps({"out": a.out, "src_s": round(dur, 2), "out_s": round(t, 2), "removed_s": round(last - first - t, 2), "cuts": len(keep) - 1}, ensure_ascii=False))


if __name__ == "__main__":
    main()
