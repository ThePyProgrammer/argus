"""Explicit H.264 encoder commands and a timed, failure-preserving pipe."""
from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
import subprocess
from time import perf_counter


ENCODER_OPTIONS = {
    "libx264": ("-crf", "18"),
    "h264_nvenc": ("-preset", "p4", "-tune", "hq", "-rc", "vbr", "-cq", "18", "-b:v", "0"),
}


def encoder_command(ffmpeg, output: Path, width, height, fps, encoder):
    if encoder not in ENCODER_OPTIONS:
        raise ValueError(f"Unsupported explicit encoder: {encoder}")
    return [str(ffmpeg), "-hide_banner", "-loglevel", "info", "-nostats", "-n",
            "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "bgr24",
            "-s", f"{width}x{height}", "-r", str(fps), "-i", "pipe:0", "-an",
            "-vcodec", encoder, *ENCODER_OPTIONS[encoder], "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", str(output)]


@contextmanager
def encoder_pipe(command, log: Path, timing: dict):
    """Never silently change encoders; preserve stderr and any partial MP4."""
    with log.open("xb") as stderr:
        before = perf_counter()
        try:
            process = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=stderr)
        except OSError as error:
            stderr.write(str(error).encode("utf-8", errors="replace"))
            raise
        timing["encoder_spawn_ms"] = (perf_counter() - before) * 1000
        try:
            yield process.stdin
        finally:
            before = perf_counter()
            try:
                process.stdin.close()
            finally:
                timing["encoder_input_close_ms"] = (perf_counter() - before) * 1000
                before = perf_counter()
                try:
                    process.wait(timeout=180)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                    raise
                finally:
                    timing["encoder_wait_ms"] = (perf_counter() - before) * 1000
                    timing["encoder_exit_code"] = process.returncode
        if process.returncode:
            raise RuntimeError(f"FFmpeg failed (exit {process.returncode}); see {log}")
