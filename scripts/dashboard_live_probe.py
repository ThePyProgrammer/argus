"""Bounded instrumentation of the real coordinator and detector workers for #37."""

from __future__ import annotations

from hashlib import sha256
from importlib.metadata import version
from time import perf_counter_ns

import numpy as np

from src.bridge.sensor_types import CameraIntrinsics, SensorFrame
from src.coordination.dashboard_acceleration import (
    configure_yolo_pool, detector_options, prepare_dashboard_device, verify_yolo_pool,
)

WEIGHTS_SHA256 = "0ebbc80d4a7680d14987a577cd21342b65ecfd94632bd9a8da63ae6417644ee1"


class HeadlessDashboard:
    """Accept the real dashboard payload without browser/WebSocket encoding."""

    def update(self, **payload):
        pass


class DashboardProbe:
    """Own a bounded timing record; preserve the production queue and tick path."""

    def __init__(self, episode, device, weights):
        self.episode = episode
        self.device = device
        self.pool = None
        self.captures = {}
        self.slam = []
        self.ticks = []
        self.report = dict(device=device, setup_start_ns=perf_counter_ns())

        import torch
        import src.perception.backends
        import src.perception.lifters
        from src.perception.registry import Detection3DRegistry
        from src.perception.worker_pool import DetectorWorkerPool

        prepare_dashboard_device(device)
        torch.set_num_threads(4)
        if torch.get_num_interop_threads() != 1:
            torch.set_num_interop_threads(1)
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
        if sha256(weights.read_bytes()).hexdigest() != WEIGHTS_SHA256:
            raise ValueError("Dashboard experiment requires the previously frozen YOLO checkpoint")
        self.report["weights_sha256"] = WEIGHTS_SHA256
        self.report["versions"] = {name: version(name) for name in
                                   ("mujoco", "open3d", "numpy", "torch", "torchvision", "ultralytics", "warp-lang")}
        self.report["torch_threads"] = dict(intraop=torch.get_num_threads(), interop=torch.get_num_interop_threads())

        coordinator = episode.coordinator
        robots = coordinator.robots
        width, height = episode.bridge._config.resolution
        intrinsics = CameraIntrinsics.from_fov(width, height)
        for robot in robots.values():
            if robot.slam._pipeline.correspondence_device != device:
                raise RuntimeError("Live ICP correspondence selection did not match requested device")
        pool = DetectorWorkerPool(
            robot_ids=list(robots), backend_name="yolov11",
            backend_params=detector_options(device, "yolov11", {"model_name": str(weights)}),
            lifter_name=Detection3DRegistry.get_default(),
            intrinsics_per_robot={rid: intrinsics for rid in robots},
        )
        self.pool = pool
        coordinator._detector_pool = pool
        for worker in pool.workers_by_robot().values():
            worker.enable_timing()
        configure_yolo_pool(pool)
        pool.warmup_all({
            rid: SensorFrame(np.zeros((height, width, 3), np.uint8),
                             np.zeros((height, width), np.float32), np.eye(4), 0.)
            for rid in robots
        })
        self.report["detectors"] = verify_yolo_pool(pool, device)
        pool.start()
        coordinator.set_viz(HeadlessDashboard())
        self._instrument()
        self.report["setup_end_ns"] = perf_counter_ns()

    def _instrument(self):
        bridge = self.episode.bridge
        coordinator = self.episode.coordinator
        original_capture = bridge._capture_frame
        original_start = bridge.start
        original_advance = coordinator.advance

        def capture(rid):
            start = perf_counter_ns()
            frame = original_capture(rid)
            self.captures[rid, frame.sim_time] = (start, perf_counter_ns())
            return frame

        def start():
            from scripts.benchmark_mujoco_warp import verify_gl

            frames = original_start()
            for rid in frames:
                verify_gl(bridge._renderers[rid], "NVIDIA", self.report)
            return frames

        def advance(*args, **kwargs):
            started = perf_counter_ns()
            result = original_advance(*args, **kwargs)
            ended = perf_counter_ns()
            self.ticks.append(dict(sim_time=result.decision_sim_time, start_ns=started, end_ns=ended,
                                   termination_reason=result.termination_reason))
            return result

        bridge._capture_frame = capture
        bridge.start = start
        coordinator.advance = advance
        for rid, robot in coordinator.robots.items():
            original_process = robot.slam.process_frame

            def process(frame, _rid=rid, _original=original_process):
                capture_start, capture_end = self.captures[_rid, frame.sim_time]
                started = perf_counter_ns()
                try:
                    result = _original(frame)
                except BaseException:
                    self.slam.append(dict(robot=_rid, sim_time=frame.sim_time, capture_start_ns=capture_start,
                                          capture_end_ns=capture_end, start_ns=started, end_ns=perf_counter_ns(),
                                          status="error"))
                    raise
                self.slam.append(dict(robot=_rid, sim_time=frame.sim_time, capture_start_ns=capture_start,
                                      capture_end_ns=capture_end, start_ns=started, end_ns=perf_counter_ns(),
                                      status="completed", tracking_status=result.tracking_status.value,
                                      accepted=result.metrics.get("accepted")))
                return result

            robot.slam.process_frame = process

    def snapshot(self):
        return dict(self.report, ticks=self.ticks, slam=self.slam,
                    workers={rid: dict(rows=worker.timing_snapshot(), inspect=worker.inspect(),
                                       inference_metrics=worker.detector.get_metrics(), thread_alive=bool(
                                           worker._thread is not None and worker._thread.is_alive()))
                             for rid, worker in self.pool.workers_by_robot().items()} if self.pool else {})

