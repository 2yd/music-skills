#!/usr/bin/env python3
"""Compare aligned local excerpts. Output scalar measurements only."""
import argparse
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def run(*cmd):
    result = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if result.returncode:
        raise ValueError((result.stderr or result.stdout or "command failed")[:320])
    return result.stdout


def measure(desk, *args):
    data = json.loads(run(desk, *args))
    if not data.get("ok"):
        raise ValueError(str(data.get("error"))[:300])
    return data["result"]


def excerpt(source, start, duration, target, ffmpeg):
    source = source.expanduser().resolve(strict=True)
    if not source.is_file():
        raise ValueError(f"Expected local audio file: {source}")
    cmd = [ffmpeg, "-nostdin", "-v", "error", "-protocol_whitelist", "file", "-i", source]
    if start > 0:
        cmd += ["-ss", str(start)]
    cmd += ["-map", "0:a:0", "-t", str(duration),
            "-ac", "2", "-ar", "48000", "-c:a", "pcm_f32le", target]
    run(*cmd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("mix", nargs="+", type=Path)
    parser.add_argument("--ref-start", type=float, default=0)
    parser.add_argument("--mix-start", type=float, default=0)
    parser.add_argument("--seconds", type=float, required=True)
    parser.add_argument("--desk", default=os.getenv("STEMDESK_BIN") or "desk")
    parser.add_argument("--ffmpeg", default=os.getenv("FFMPEG_BIN") or "ffmpeg",
                        help="FFmpeg executable (defaults to FFMPEG_BIN or PATH)")
    args = parser.parse_args()
    for name, env in (("desk", "STEMDESK_BIN"), ("ffmpeg", "FFMPEG_BIN")):
        executable = shutil.which(getattr(args, name))
        if executable is None:
            parser.error(f"{name} unavailable. Set --{name}, {env}, or PATH.")
        setattr(args, name, executable)
    if not all(math.isfinite(v) and v >= 0 for v in
               (args.seconds, args.ref_start, args.mix_start)) or args.seconds < 0.5:
        parser.error("Offsets must be nonnegative. Use >= 0.5 seconds for loudness.")
    with tempfile.TemporaryDirectory() as temp:
        ref = Path(temp)/"ref.wav"
        for i, source in enumerate([args.reference] + args.mix):
            dest = Path(temp)/"take.wav" if i else ref
            excerpt(source, args.mix_start if i else args.ref_start, args.seconds, dest, args.ffmpeg)
            stats = measure(args.desk, "analyze", dest)
            tol_frames = max(24, round(48000 * 0.002))
            if abs(stats["frames"] - round(48000 * args.seconds)) > tol_frames:
                raise ValueError(f"{source.name}: incomplete excerpt, check start and duration")
            if stats.get("lufs_i") is None:
                raise ValueError(f"{source.name}: cannot measure loudness")
            row = {"input": i, "file": source.name}
            for key in ("lufs_i", "true_peak_dbtp", "dc_offset_dbfs", "sub_mono_safe"):
                row[key] = stats.get(key)
            if i:
                diff = measure(args.desk, "ref-diff", dest, ref)
                row["matched_dB"] = {b["band"]: b["level_delta_db"] for b in diff["bands"]}
                row["crest_delta"] = diff["crest_delta"]
                row["width_delta"] = {b["band"]: b["width_delta"] for b in diff["bands"]
                                      if abs(b["width_delta"] or 0) >= 0.05}
                dest.unlink()
            print(json.dumps(row, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        raise SystemExit(str(exc))
