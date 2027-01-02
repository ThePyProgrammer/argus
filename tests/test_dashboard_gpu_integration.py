"""Regression gates for the explicit dashboard acceleration path."""

import builtins
from types import SimpleNamespace
from unittest.mock import Mock
import sys

import pytest

from src.bridge.sensor_types import CameraIntrinsics
from src.coordination.dashboard_acceleration import detector_options, slam_options, verify_yolo_pool
from src.slam.backends.icp_backend import ICPBackend


def test_cpu_default_does_not_load_optional_warp(monkeypatch):
    original_import = builtins.__import__

    def no_warp(name, *args, **kwargs):
        if name.startswith("warp") or name == "src.slam.warp_correspondence":
            raise AssertionError("CPU path imported experimental Warp")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", no_warp)
    backend = ICPBackend(CameraIntrinsics.from_fov(320, 240))
    assert backend._pipeline.correspondence_device == "cpu"
    assert backend._pipeline._correspondence_factory is None
    backend.reset()
    assert backend._pipeline.correspondence_device == "cpu"
    with pytest.raises(ValueError, match="correspondence_device"):
        ICPBackend(CameraIntrinsics.from_fov(320, 240), correspondence_device="invalid")


def test_explicit_cuda_factory_persists_through_reset_and_refuses_unavailable(monkeypatch):
    factory = Mock()
    probe = Mock(return_value=factory)
    module = SimpleNamespace(cuda_correspondence_factory=probe)
    monkeypatch.setitem(sys.modules, "src.slam.warp_correspondence", module)
    backend = ICPBackend(CameraIntrinsics.from_fov(320, 240), correspondence_device="cuda:0")
    assert backend._pipeline._correspondence_factory is factory
    backend.reset()
    assert backend._pipeline.correspondence_device == "cuda:0"
    assert backend._pipeline._correspondence_factory is factory
    probe.side_effect = RuntimeError("CUDA unavailable")
    with pytest.raises(RuntimeError, match="CUDA unavailable"):
        ICPBackend(CameraIntrinsics.from_fov(320, 240), correspondence_device="cuda:0")


def test_dashboard_options_preserve_other_backend_choices(monkeypatch):
    from src.main import parse_args

    monkeypatch.setattr(sys, "argv", ["argus", "--dashboard-gpu"])
    assert parse_args().dashboard_gpu
    assert slam_options("cpu") == {}
    assert slam_options("cuda:0") == {"correspondence_device": "cuda:0"}
    assert slam_options("cuda:0", "orbslam3") == {}
    params = {"confidence": .4}
    assert detector_options("cuda:0", "yolov11", params) == {"confidence": .4, "device": "cuda:0"}
    assert detector_options("cuda:0", "boxer", params) == params
    assert params == {"confidence": .4}


def test_device_verification_rejects_silent_cpu_fallback():
    parameter = SimpleNamespace(device="cpu", dtype="torch.float32")
    model = SimpleNamespace(parameters=lambda: iter([parameter]))
    predictor = SimpleNamespace(device="cpu", model=SimpleNamespace(model=model, fp16=False),
                                args=SimpleNamespace(imgsz=640, conf=.25, iou=.7, rect=True,
                                                     half=False, max_det=300))
    worker = SimpleNamespace(detector=SimpleNamespace(_yolo=SimpleNamespace(predictor=predictor), _confidence=.25))
    pool = SimpleNamespace(workers_by_robot=lambda: {"r": worker})
    assert verify_yolo_pool(pool, "cpu")["r"]["device"] == "cpu"
    with pytest.raises(RuntimeError, match="device/settings mismatch"):
        verify_yolo_pool(pool, "cuda:0")


def test_live_comparison_is_inconclusive_at_initial_stop(monkeypatch, tmp_path):
    from scripts import compare_dashboard_gpu_live as comparison

    def load(path):
        return dict(name=path.name, diagnosis={"episode": {"result": {"valid": True, "elapsed_s": 0.0}}})

    def summarize(attempt, common):
        assert common == 0.0
        return dict(name=attempt["name"], valid=True, ready=False, elapsed_s=0.0, coverage=.019,
                    termination="navigation_failed", falls=0, robot_obstacle_contacts=0,
                    robot_robot_contacts=0, failures=0, minimum_free_mib=2000)

    monkeypatch.setattr(comparison, "load", load)
    monkeypatch.setattr(comparison, "summarize", summarize)
    result = comparison.analyze(tmp_path)
    assert result["common_s"] == 0
    assert result["memory_pass"]
    assert not result["minimum_counts"]
    assert not result["eligible"]
    assert not result["recommended"]
    assert all(pair["outcome_pass"] for pair in result["pairs"])
