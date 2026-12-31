#!/usr/bin/env python3
"""Detect likely shot boundaries and extract verifiable source frames per shot.

Usage:
  python3 extract_video_shots.py <video> <output-dir> [--threshold 0.28]

Requires ffmpeg and ffprobe. It never modifies the source video. A JSON manifest
contains the candidate boundaries, frame evidence IDs and extracted screenshots for review.
Use --edge-proofs on complex transitions to save entry and exit evidence as well.
"""

from __future__ import annotations

import argparse
from bisect import bisect_left
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


def executable(env_name: str, fallback_name: str) -> str:
    value = os.environ.get(env_name) or shutil.which(fallback_name)
    if not value:
        raise RuntimeError(f"未找到 {fallback_name}。请设置 {env_name} 或在环境中提供 {fallback_name}。")
    return value


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, check=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", errors="replace")


def video_timeline(ffprobe: str, video: Path) -> tuple[list[float], float]:
    """Use decoded presentation times, including variable-rate and one-frame shots."""
    result = run([
        ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries",
        "frame=best_effort_timestamp_time,duration_time,pkt_duration_time:stream=duration",
        "-of", "json", str(video),
    ])
    data = json.loads(result.stdout)
    frames = data.get("frames", [])
    if not frames or any("best_effort_timestamp_time" not in frame for frame in frames):
        raise RuntimeError("无法读取视频帧时间戳，请检查原片。")
    raw = sorted(set(float(frame["best_effort_timestamp_time"]) for frame in frames))
    times = [round(t - raw[0], 6) for t in raw]
    last = frames[-1]
    step = last.get("duration_time") or last.get("pkt_duration_time")
    duration = float(data["streams"][0].get("duration", 0))
    if step and float(step) > 0:
        duration = times[-1] + float(step)
    elif duration <= times[-1] and len(times) >= 2:
        duration = times[-1] + times[-1] - times[-2]
    if duration <= times[-1]:
        raise RuntimeError("无法确定视频末帧时长，请检查原片。")
    return times, round(duration, 6)


def proof_times(times: list[float]) -> tuple[float, float, float]:
    # Keep the ordinary 120 ms inset. Very short shots use their available frames.
    mid = len(times) // 2
    inset = min(0.12, (times[-1] - times[0]) / 4)
    first = min(mid, bisect_left(times, times[0] + inset))
    last = max(mid, bisect_left(times, times[-1] - inset))
    if len(times) <= 4:
        first, last = 0, len(times) - 1
    return times[first], times[mid], times[last]


def scene_candidates(ffmpeg: str, video: Path, threshold: float) -> list[float]:
    command = [
        ffmpeg, "-hide_banner", "-i", str(video), "-filter:v", f"select='gt(scene,{threshold})',showinfo",
        "-an", "-f", "null", "-",
    ]
    result = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-1200:])
    points = []
    for raw in re.findall(r"pts_time:([0-9.]+)", result.stderr):
        value = float(raw)
        if not points or value > points[-1]:
            points.append(value)
    return points


def timestamp(seconds: float) -> str:
    minutes, remainder = divmod(max(seconds, 0), 60)
    return f"{int(minutes):02d}:{remainder:05.2f}"


def extract_frame(ffmpeg: str, source: Path, moment: float, target: Path) -> None:
    run([
        ffmpeg, "-hide_banner", "-ss", f"{max(0.0, moment - 0.000001):.6f}", "-i", str(source),
        "-map", "0:v:0", "-frames:v", "1", "-q:v", "2", "-n", str(target),
    ])
    with target.open("rb") as image:
        if image.read(2) != b"\xff\xd8" or image.seek(-2, 2) < 2 or image.read(2) != b"\xff\xd9":
            raise OSError(f"截图不完整：{target.name}")


def main() -> int:
    parser = argparse.ArgumentParser(description="初筛视频镜头并提取逐镜截图")
    parser.add_argument("video", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--threshold", type=float, default=0.28, help="场景切换阈值；越低越敏感")
    parser.add_argument(
        "--edge-proofs", action="store_true",
        help="为每镜额外提取入点和出点截图；适用于叠化、遮挡、快速摇移等复杂位置",
    )
    args = parser.parse_args()
    source = args.video.expanduser().resolve()
    if not source.is_file():
        parser.error(f"找不到视频：{source}")
    if not 0 < args.threshold < 1:
        parser.error("--threshold 必须在 0 和 1 之间")

    try:
        ffmpeg = executable("FFMPEG_BIN", "ffmpeg")
        ffprobe = executable("FFPROBE_BIN", "ffprobe")
        times, duration = video_timeline(ffprobe, source)
        cuts = scene_candidates(ffmpeg, source, args.threshold)
    except (RuntimeError, OSError, ValueError, subprocess.CalledProcessError) as error:
        print(str(error), file=sys.stderr)
        return 2

    boundaries = {0, len(times)}
    for cut in cuts:
        pos = bisect_left(times, cut)
        near = min(range(max(0, pos - 1), min(len(times), pos + 1)), key=lambda i: abs(times[i] - cut))
        boundaries.add(near)
    boundaries = sorted(boundaries)
    output = args.output_dir.expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    manifest = []
    for index, (lo, hi) in enumerate(zip(boundaries, boundaries[1:]), start=1):
        start = times[lo]
        end = times[hi] if hi < len(times) else duration
        entry, frame_time, exit_time = proof_times(times[lo:hi])
        target = output / f"shot_{index:03d}_{timestamp(start).replace(':', '-')}.jpg"
        frame_id = f"S{index:03d}@{timestamp(frame_time)}"
        try:
            extract_frame(ffmpeg, source, frame_time, target)
        except (subprocess.CalledProcessError, OSError) as error:
            print((getattr(error, "stderr", None) or str(error))[-1200:], file=sys.stderr)
            return 3
        edge_proofs = []
        if args.edge_proofs:
            for label, proof_time in [("in", entry), ("out", exit_time)]:
                proof_target = output / f"shot_{index:03d}_{label}_{timestamp(proof_time).replace(':', '-')}.jpg"
                try:
                    extract_frame(ffmpeg, source, proof_time, proof_target)
                except (subprocess.CalledProcessError, OSError) as error:
                    print((getattr(error, "stderr", None) or str(error))[-1200:], file=sys.stderr)
                    return 3
                edge_proofs.append({
                    "position": label,
                    "frame_time_seconds": proof_time,
                    "frame_timecode": timestamp(proof_time),
                    "screenshot": proof_target.name,
                })
        manifest.append({
            "shot": index,
            "frame_id": frame_id,
            "start_seconds": start,
            "end_seconds": end,
            "duration_seconds": round(end - start, 6),
            "start_timecode": timestamp(start),
            "end_timecode": timestamp(end),
            "frame_time_seconds": frame_time,
            "frame_timecode": timestamp(frame_time),
            "screenshot": target.name,
            "edge_proofs": edge_proofs,
            "review_status": "pending_manual_review",
        })
    (output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
