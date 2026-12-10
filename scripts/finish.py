"""Final pass: two-pass loudness normalization (default -14 LUFS, true peak about -1.5 dBTP after AAC) without re-encoding the video.
  python finish.py <in.mp4> <out.mp4> [--lufs -14] [--tp -1.5]"""
import argparse
import json
import re
import subprocess

from vs_env import ffmpeg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--lufs", type=float, default=-14)
    ap.add_argument("--tp", type=float, default=-2.5)  # AAC adds ~1 dB of true-peak overshoot; lands near -1.5
    a = ap.parse_args()
    target = f"I={a.lufs}:TP={a.tp}:LRA=11"
    r = subprocess.run([ffmpeg(), "-hide_banner", "-i", a.src, "-af", f"loudnorm={target}:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = json.loads(re.findall(r"\{[^{}]+\}", r.stderr)[-1])
    af = (f"loudnorm={target}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", a.src, "-af", af, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", a.out], check=True)
    print(json.dumps({"out": a.out, "input_lufs": float(m["input_i"]), "target_lufs": a.lufs}))


if __name__ == "__main__":
    main()

