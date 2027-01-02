"""Check the integrated opt-in selections against the frozen #23/#24 inputs."""

from __future__ import annotations

import argparse
from contextlib import nullcontext
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from scripts.benchmark_slam_gpu import compare as compare_slam, replay, revision, sha256, write_json
from scripts.benchmark_yolo_gpu import (
    ARCHIVE_SHA, WEIGHT_SHA, compare_rows, diagnostics, label_score,
)
from src.bridge.sensor_types import CameraIntrinsics, SensorFrame
from src.coordination.dashboard_acceleration import (
    configure_yolo_pool, detector_options, prepare_dashboard_device, verify_yolo_pool,
)


def run(args):
    import torch
    import src.perception.backends
    import src.perception.lifters
    from src.perception.worker_pool import DetectorWorkerPool

    args.output.mkdir(parents=True, exist_ok=False)
    if sha256(args.weights) != WEIGHT_SHA:
        raise ValueError("Frozen checkpoint changed")
    prepare_dashboard_device(args.device)
    torch.set_num_threads(4)
    if torch.get_num_interop_threads() != 1:
        torch.set_num_interop_threads(1)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    report = dict(revision=revision(), status="started", device=args.device, rows=[],
                  lookup=dict(build_ms=0., query_ms=0.))
    pool = None
    try:
        replay(args.archive, args.output, report, False, nullcontext, correspondence_device=args.device)
        if report["archive_sha256"] != ARCHIVE_SHA:
            raise ValueError("Frozen dashboard archive changed")
        pool = DetectorWorkerPool(
            ["probe"], "yolov11", detector_options(args.device, "yolov11", {"model_name": str(args.weights)}),
            "median_depth", {"probe": CameraIntrinsics.from_fov(320, 240)},
        )
        configure_yolo_pool(pool)
        frame = SensorFrame(np.zeros((240, 320, 3), np.uint8), None, np.eye(4), 0.)
        pool.warmup_all({"probe": frame})
        report["detector"] = verify_yolo_pool(pool, args.device)
        report["diagnostics"] = diagnostics(args, pool.get_worker("probe").detector)
        report["status"] = "completed"
    finally:
        if pool is not None:
            pool.shutdown()
        write_json(args.output / "report.json", report)


def compare(left, right):
    slam = compare_slam(left, right)
    boxes = compare_rows(left["diagnostics"], right["diagnostics"])
    def near(report):
        return [dict(id=row["id"], boxes=row["near_threshold"]) for row in report["diagnostics"]]
    threshold = compare_rows(near(left), near(right))
    return dict(slam=slam, boxes=boxes, near_threshold=threshold,
                labels_cpu=label_score(left["diagnostics"]), labels_cuda=label_score(right["diagnostics"]),
                passed=slam["readiness_pass"] and boxes["denominator"] > 0 and boxes["agreement"] >= .99)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--device", choices=("cpu", "cuda:0"))
    for name in ("archive", "weights", "coco", "bus", "cpu", "cuda"):
        parser.add_argument(f"--{name}", type=Path)
    args = parser.parse_args()
    if args.device is not None:
        run(args)
    else:
        left = json.loads((args.cpu / "report.json").read_text())
        right = json.loads((args.cuda / "report.json").read_text())
        result = compare(left, right)
        with args.output.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2)
        if not result["passed"]:
            raise SystemExit(1)


if __name__ == "__main__":
    main()

