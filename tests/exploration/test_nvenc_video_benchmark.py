from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

import pytest

from scripts.exploration_video_encoder import encoder_command, encoder_pipe


def test_encoder_command_preserves_explicit_cpu_and_gpu_selection():
    output = Path("top-view.partial.mp4")
    cpu = encoder_command("ffmpeg", output, 1600, 900, 25, "libx264")
    gpu = encoder_command("ffmpeg", output, 1600, 900, 25, "h264_nvenc")
    assert cpu[cpu.index("-crf")+1] == "18"
    assert "h264_nvenc" not in cpu
    assert gpu[gpu.index("-cq")+1] == "18"
    assert "libx264" not in gpu
    assert cpu[-1] == gpu[-1] == str(output)
    with pytest.raises(ValueError, match="Unsupported explicit encoder"):
        encoder_command("ffmpeg", output, 1600, 900, 25, "unknown")


def test_unavailable_nvenc_keeps_logs_and_partial_without_fallback(tmp_path, monkeypatch):
    commands = []
    partial = tmp_path / "top-view.partial.mp4"
    def spawn(command, *, stdin, stderr):
        commands.append(command)
        if "h264_nvenc" in command:
            stderr.write(b"Unknown encoder h264_nvenc")
            partial.write_bytes(b"incomplete")
            return SimpleNamespace(stdin=BytesIO(), returncode=1, wait=lambda timeout: 1)
        return SimpleNamespace(stdin=BytesIO(), returncode=0, wait=lambda timeout: 0)
    monkeypatch.setattr("scripts.exploration_video_encoder.subprocess.Popen", spawn)
    gpu_log = tmp_path / "gpu.log"
    timing = {}
    with pytest.raises(RuntimeError, match="FFmpeg failed"):
        with encoder_pipe(encoder_command("ffmpeg", partial, 1600, 900, 25, "h264_nvenc"), gpu_log, timing) as pipe:
            pipe.write(b"frames")
    assert b"Unknown encoder" in gpu_log.read_bytes()
    assert partial.read_bytes() == b"incomplete"
    assert timing["encoder_exit_code"] == 1 and len(commands) == 1
    with encoder_pipe(encoder_command("ffmpeg", tmp_path / "cpu.partial.mp4", 1600, 900, 25, "libx264"), tmp_path / "cpu.log", {}) as pipe:
        pipe.write(b"frames")
    assert len(commands) == 2 and "libx264" in commands[1]


def test_broken_pipe_waits_and_preserves_log(tmp_path, monkeypatch):
    class Broken(BytesIO):
        def write(self, data):
            raise BrokenPipeError("encoder terminated")
    waited = []
    def spawn(command, *, stdin, stderr):
        stderr.write(b"device lost")
        return SimpleNamespace(stdin=Broken(), returncode=2, wait=lambda timeout: waited.append(timeout))
    monkeypatch.setattr("scripts.exploration_video_encoder.subprocess.Popen", spawn)
    log, timing = tmp_path / "failure.log", {}
    with pytest.raises(BrokenPipeError):
        with encoder_pipe(["ffmpeg"], log, timing) as pipe:
            pipe.write(b"video")
    assert waited and timing["encoder_exit_code"] == 2 and b"device lost" in log.read_bytes()


def test_ffmpeg_metadata_requires_actual_h264_rate_and_dimensions():
    pytest.importorskip("imageio_ffmpeg")
    from scripts.benchmark_nvenc_video import metadata
    stderr = "Duration: 00:00:14.04, start: 0\n  Stream #0:0(und): Video: h264 (High), yuv420p, 1600x900, 25 fps, 25 tbr"
    assert metadata(stderr) == {"duration_s": 14.04, "fps": 25.0, "resolution": [1600, 900]}
    with pytest.raises(ValueError):
        metadata(stderr.replace("h264", "mpeg4"))
