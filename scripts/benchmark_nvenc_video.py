"""Archived Argus video exporter CPU/NVENC comparison and decoded verifier."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import cv2
import imageio_ffmpeg
import numpy as np

from scripts.exploration_video_encoder import encoder_command, encoder_pipe
from scripts.render_exploration_video import WIDTH, HEIGHT, _render

FPS, SPEED = 25, .5
FRAME_BYTES = WIDTH * HEIGHT * 3
FFMPEG_SHA = "2ce797a0f88d7f067180338fb227f7b1928ea727bd9a4d7a1d022f7c52af71a3"
TRACES = {
    "completed": dict(sha256="f3f29cdcba9b2c6130a504efd91ec9008bb779f2c24c6628a22615915a1685ea",
                      revision="b000f20d1a0100e35da1131c8755fb2da52c14d0", video_frames=351,
                      simulated_duration_s=5.0, verified_body_samples=501,
                      final_coverage=.47908496732026146, termination_reason="horizon"),
    "early-failure": dict(sha256="047ecee61de071f8103798773d26ca8001b30bff85068c99bbc7a88030377f48",
                          revision="68605d3eca896383a6df3dfb87a36da67d8e55b6", video_frames=101,
                          simulated_duration_s=0.0, verified_body_samples=1,
                          final_coverage=.1465686274509804, termination_reason="navigation_failed"),
}


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path, report):
    path.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def check_replay(report, name):
    expected = TRACES[name]
    for key in ("video_frames", "simulated_duration_s", "verified_body_samples", "final_coverage", "termination_reason"):
        if report[key] != expected[key]:
            raise ValueError(f"Recorded {key} differs from the original validation")
    if report["input_sha256"] != expected["sha256"] or report["max_body_position_error_m"] > report["position_tolerance_m"]:
        raise ValueError("Input identity or replay verification differs")
    if report["fps"] != FPS or report["playback_speed"] != SPEED or report["hold_start_s"] != 1 or report["hold_end_s"] != 3:
        raise ValueError("Playback cadence or holds differ")


def read_archive(directory, name):
    manifest = json.loads((directory / "archive-manifest.json").read_text(encoding="utf-8"))
    source = directory / "frames.bgr"
    if (manifest["trace"] != name or manifest["frames"] != TRACES[name]["video_frames"]
            or source.stat().st_size != manifest["frames"] * FRAME_BYTES
            or sha256(source) != manifest["sha256"]):
        raise ValueError("Composed frame archive identity failed")
    return source, manifest


def encode_only(ffmpeg, source, output, encoder, frames):
    partial = output / "top-view.partial.mp4"
    log = output / "top-view.ffmpeg.log"
    final = output / "top-view.mp4"
    timing = dict(source_read_ms=0., pipe_write_ms=0.)
    command = encoder_command(ffmpeg, partial, WIDTH, HEIGHT, FPS, encoder)
    report = dict(status="started", encoder=encoder, encoder_command=command,
                  timing=timing, video_frames=0)
    started = perf_counter()
    try:
        with source.open("rb") as stream, encoder_pipe(command, log, timing) as pipe:
            for index in range(frames):
                before = perf_counter()
                data = stream.read(FRAME_BYTES)
                timing["source_read_ms"] += (perf_counter() - before) * 1000
                if len(data) != FRAME_BYTES:
                    raise ValueError("Truncated raw frame archive")
                if index == 0:
                    timing["first_frame_ready_ms"] = (perf_counter() - started) * 1000
                before = perf_counter()
                pipe.write(data)
                timing["pipe_write_ms"] += (perf_counter() - before) * 1000
                report["video_frames"] += 1
            if stream.read(1):
                raise ValueError("Unexpected extra raw frames")
        partial.replace(final)
        report.update(status="completed", output_size_bytes=final.stat().st_size,
                      fps=FPS, video_duration_s=frames/FPS)
    except BaseException as error:
        report.update(status="failed", error=f"{type(error).__name__}: {error}",
                      partial_video=str(partial) if partial.exists() else None)
        raise
    finally:
        timing["wall_ms"] = (perf_counter() - started) * 1000
        write_json(output / "top-view.json", report)
    return report


def psnr_luma(reference, actual):
    expected = cv2.cvtColor(reference, cv2.COLOR_BGR2GRAY).astype(np.float32)
    observed = cv2.cvtColor(actual, cv2.COLOR_BGR2GRAY).astype(np.float32)
    mse = float(np.mean(np.square(expected-observed)))
    return 100.0 if mse == 0 else 10*math.log10(255**2/mse)


def metadata(stderr):
    duration = re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", stderr)
    video = next((line for line in stderr.splitlines() if "Stream #0:" in line and "Video: h264" in line), "")
    fps = re.search(r"(\d+(?:\.\d+)?) fps\b", video)
    resolution = re.search(r"\b(\d{2,5})x(\d{2,5})\b", video)
    if not (duration and fps and resolution):
        raise ValueError("Decoder did not report H.264 duration, rate and resolution")
    return dict(duration_s=float(duration[1])*3600+float(duration[2])*60+float(duration[3]),
                fps=float(fps[1]), resolution=[int(resolution[1]), int(resolution[2])])


def verify_video(ffmpeg, source, video, output, expected_frames):
    """Decode every frame, score actual hold and representative overlay pixels."""
    output.mkdir(parents=True, exist_ok=False)
    log = output / "decode.log"
    expected_mid = expected_frames//2
    selected = {0: "begin", expected_mid: "middle", expected_frames-1: "final"}
    holds = set(range(FPS+1)) | set(range(expected_frames-3*FPS-1, expected_frames))
    checked = holds | set(selected)
    command = [str(ffmpeg), "-hide_banner", "-nostats", "-i", str(video), "-map", "0:v:0",
               "-an", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"]
    report = dict(status="started", video=str(video), expected_frames=expected_frames, decoded_frames=0,
                  quality=[], selected_frames=selected, command=command)
    try:
        with source.open("rb") as raw, log.open("xb") as stderr, subprocess.Popen(
                command, stdout=subprocess.PIPE, stderr=stderr) as process:
            first = last = None
            for index in range(expected_frames):
                expected = raw.read(FRAME_BYTES)
                actual = process.stdout.read(FRAME_BYTES)
                if len(expected) != FRAME_BYTES or len(actual) != FRAME_BYTES:
                    raise ValueError(f"Missing or partial decoded frame {index}")
                report["decoded_frames"] += 1
                if index == 0:
                    first = expected
                if index == expected_frames-3*FPS-1:
                    last = expected
                if (index < FPS+1 and expected != first) or (index >= expected_frames-3*FPS-1 and expected != last):
                    raise ValueError("Archived start or end hold changed")
                if index in checked:
                    ref = np.frombuffer(expected, np.uint8).reshape(HEIGHT, WIDTH, 3)
                    obs = np.frombuffer(actual, np.uint8).reshape(HEIGHT, WIDTH, 3)
                    row = dict(index=index, full_luma_psnr=psnr_luma(ref, obs),
                               overlay_luma_psnr=psnr_luma(ref[108:875,1120:], obs[108:875,1120:]),
                               coverage_luma_psnr=psnr_luma(ref[120:310,1130:1560], obs[120:310,1130:1560]))
                    report["quality"].append(row)
                    if index in selected:
                        if not cv2.imwrite(str(output / f"{selected[index]}.png"), obs):
                            raise RuntimeError("Could not save decoded inspection image")
            if raw.read(1) or process.stdout.read(1):
                raise ValueError("Unexpected extra source or decoded video frame")
            if process.wait(timeout=120):
                raise RuntimeError("FFmpeg decoding failed")
        report.update(metadata(log.read_text(encoding="utf-8", errors="replace")))
        if (report["resolution"] != [WIDTH, HEIGHT] or abs(report["fps"]-FPS)>1e-6
                or abs(report["duration_s"]-expected_frames/FPS)>1/FPS):
            raise ValueError("Decoded video resolution, rate or duration failed")
        if any(row["full_luma_psnr"]<28 or row["overlay_luma_psnr"]<30 or row["coverage_luma_psnr"]<30
               for row in report["quality"]):
            raise ValueError("Decoded luma quality missed a frozen inspection threshold")
        report["status"] = "completed"
    except BaseException as error:
        report.update(status="failed", error=f"{type(error).__name__}: {error}")
        raise
    finally:
        write_json(output / "verification.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("archive", "end-to-end", "encoder-only", "verify"), required=True)
    parser.add_argument("--trace", choices=tuple(TRACES), required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--encoder", choices=("libx264", "h264_nvenc"), default="libx264")
    args = parser.parse_args()
    ffmpeg = Path(imageio_ffmpeg.get_ffmpeg_exe())
    expected = TRACES[args.trace]
    if sha256(ffmpeg) != FFMPEG_SHA or sha256(args.input) != expected["sha256"]:
        raise ValueError("Frozen FFmpeg build or diagnosis digest mismatch")
    if args.mode == "verify":
        source, manifest = read_archive(args.archive, args.trace)
        verify_video(ffmpeg, source, args.video, args.output, manifest["frames"])
        return
    args.output.mkdir(parents=True, exist_ok=False)
    started = timestamp()
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    summary = dict(status="started", started_at=started, trace=args.trace, mode=args.mode,
                   encoder=args.encoder, revision=revision, ffmpeg_sha256=FFMPEG_SHA)
    try:
        if args.mode == "encoder-only":
            source, manifest = read_archive(args.archive, args.trace)
            result = encode_only(ffmpeg, source, args.output, args.encoder, manifest["frames"])
            summary["frame_archive_sha256"] = manifest["sha256"]
        else:
            archive = args.output / "frames.bgr" if args.mode == "archive" else None
            result = _render(args.input, args.output / "top-view.mp4", fps=FPS, speed=SPEED,
                             encoder=args.encoder, ffmpeg=ffmpeg, frame_archive=archive, record_frame_digests=True)
            check_replay(result, args.trace)
            if archive is not None:
                write_json(args.output / "archive-manifest.json", dict(trace=args.trace, frames=result["video_frames"],
                           sha256=sha256(archive), frame_bytes=FRAME_BYTES, frame_digests=result["frame_digests"]))
            else:
                summary["archive_frame_digests_equal"] = (result["frame_digests"] == json.loads(
                    (args.archive / "archive-manifest.json").read_text(encoding="utf-8"))["frame_digests"])
        summary.update(status="completed", timing=result["timing"], video_frames=result["video_frames"],
                       output_size_bytes=result["output_size_bytes"])
    except BaseException as error:
        summary.update(status="failed", error=f"{type(error).__name__}: {error}")
        raise
    finally:
        summary["ended_at"] = timestamp()
        write_json(args.output / "benchmark.json", summary)


if __name__ == "__main__":
    main()
