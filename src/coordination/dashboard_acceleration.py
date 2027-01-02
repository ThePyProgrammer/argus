"""Opt-in dashboard accelerator selection and explicit YOLO device contract."""

from __future__ import annotations


def prepare_dashboard_device(device: str) -> None:
    if device not in ("cpu", "cuda:0"):
        raise ValueError("Dashboard device must be cpu or cuda:0")
    if device == "cpu":
        return
    import torch
    from src.slam.warp_correspondence import cuda_correspondence_factory

    cuda_correspondence_factory()
    if not torch.cuda.is_available():
        raise RuntimeError("Explicit CUDA YOLO requested but CUDA Torch is unavailable")
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False


def slam_options(device: str, backend_name: str | None = None) -> dict:
    if device == "cuda:0" and backend_name in (None, "icp"):
        return {"correspondence_device": device}
    return {}


def detector_options(device: str, backend_name: str, params: dict | None = None) -> dict:
    options = dict(params or {})
    if device == "cuda:0" and backend_name == "yolov11":
        options["device"] = device
    return options


def configure_yolo_pool(pool) -> None:
    """Freeze the prior benchmark's FP32 settings on actual dashboard workers."""
    for worker in pool.workers_by_robot().values():
        worker.detector._yolo.overrides.update(imgsz=640, iou=.7, rect=True, half=False, max_det=300)


def verify_yolo_pool(pool, device: str) -> dict:
    """Warm inference must run on the requested device at float32."""
    devices = {}
    for rid, worker in pool.workers_by_robot().items():
        detector = worker.detector
        predictor = detector._yolo.predictor
        parameter = next(predictor.model.model.parameters())
        actual = str(predictor.device)
        dtype = str(parameter.dtype)
        expected = dict(imgsz=640, conf=detector._confidence, iou=.7, rect=True, half=False, max_det=300)
        observed = {name: getattr(predictor.args, name) for name in expected}
        if (actual != device or str(parameter.device) != device or dtype != "torch.float32"
                or predictor.model.fp16 or observed != expected):
            raise RuntimeError(f"Dashboard YOLO device/settings mismatch for {rid}: {actual}, {dtype}, {observed}")
        devices[rid] = dict(device=actual, dtype=dtype, args=observed)
    return devices

