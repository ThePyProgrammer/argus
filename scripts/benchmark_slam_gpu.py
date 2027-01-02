"""Offline frozen classic RGB-D capture and consumer benchmark for issue #23."""

from __future__ import annotations

import argparse
from functools import partial
from contextlib import contextmanager, nullcontext
import cProfile
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import pstats
import subprocess
import sys
from time import perf_counter
import traceback
from unittest.mock import patch

PROCESS_START = perf_counter()
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mujoco
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

from scripts.benchmark_mujoco_warp import ClassicCamera, STATE, record_vram, verify_frame
from src.bridge.depth import clean_metric_depth
from src.bridge.sensor_types import CameraIntrinsics, SensorFrame, fixed_camera_mount

CLIPS = {"dashboard": (320, 240, (0, 1)), "dense": (640, 480, (0,))}
WARMUP = 20
COUNT = 120
VOXEL_M = .03
CORRESPONDENCE_M = VOXEL_M * 3
POSE_M = .01
POSE_DEG = .5


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def sha256(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def revision():
    return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()


def capture(replay, output, clip, expected_gl, result):
    if mujoco.__version__ != "3.6.0":
        raise RuntimeError("The frozen RGB-D replay requires MuJoCo 3.6.0")
    width, height, cameras = CLIPS[clip]
    manifest = dict(line.strip().split("  ", 1)[::-1]
                    for line in (replay / "input-sha256.txt").read_text().splitlines() if line.strip())
    inputs = ("scene.mjb", "replay.npz", "input.json")
    hashes = {name: sha256(replay / name) for name in inputs}
    if any(manifest[name] != hashes[name] for name in inputs):
        raise ValueError("The saved dashboard fixture differs from its #22 manifest")
    result["source_sha256"] = hashes
    meta = json.loads((replay / "input.json").read_text())
    model = mujoco.MjModel.from_binary_path(str(replay / "scene.mjb"))
    data = mujoco.MjData(model)
    with np.load(replay / "replay.npz") as saved:
        states = saved["states"]
    if len(states) != COUNT + 1:
        raise ValueError("Expected the original 120 post-settle dashboard states")

    rgb = np.empty((COUNT, len(cameras), height, width, 3), dtype=np.uint8)
    depth = np.empty(rgb.shape[:-1], dtype=np.float32)
    references = np.repeat(np.eye(4)[None, None, ...], COUNT, axis=0)
    references = np.repeat(references, len(cameras), axis=1)
    mounts = [fixed_camera_mount(model, camera, int(model.cam_bodyid[camera])) for camera in cameras]
    times, capture_ms = np.zeros(COUNT), np.zeros(COUNT)
    class_camera = ClassicCamera(model, list(cameras), width, height, expected_gl, result)
    result["camera"] = class_camera.settings
    far = class_camera.settings["far_m"]
    try:
        for index, state in enumerate(states[1:]):
            mujoco.mj_setState(model, data, state, STATE)
            mujoco.mj_forward(model, data)
            before = perf_counter()
            frames, _ = class_camera.capture(data, 1)
            for slot, (color, raw_depth) in enumerate(frames[0]):
                rgb[index, slot] = color
                depth[index, slot] = clean_metric_depth(raw_depth, far)
            capture_ms[index] = (perf_counter() - before) * 1e3
            expected = meta["boot_elapsed_s"] + (index + 1) * meta["frame_dt_s"]
            for slot, camera in enumerate(cameras):
                verify_frame(rgb[index, slot], depth[index, slot], width, height, float(data.time), expected)
                references[index, slot, :3, :3] = data.cam_xmat[camera].reshape(3, 3)
                references[index, slot, :3, 3] = data.cam_xpos[camera]
            times[index] = data.time
    finally:
        class_camera.close()
    references = np.linalg.inv(references[0])[None, ...] @ references
    archive = output / "rgbd.npz"
    np.savez_compressed(archive, rgb=rgb, depth=depth, reference=references, mounts=mounts,
        time_s=times, capture_ms=capture_ms, fovy=model.cam_fovy[list(cameras)])
    result["archive_sha256"] = sha256(archive)
    result["frames"] = COUNT


def read_replay(source, result):
    manifest = json.loads((source / "report.json").read_text())
    archive = source / "rgbd.npz"
    digest = sha256(archive)
    if manifest["status"] != "completed" or digest != manifest["archive_sha256"]:
        raise ValueError("Replay failed input digest verification")
    with np.load(archive) as saved:
        frames = {name: saved[name] for name in saved.files}
    height, width = frames["depth"].shape[-2:]
    if (frames["rgb"].shape != (*frames["depth"].shape, 3)
            or frames["rgb"].dtype != np.uint8 or frames["depth"].dtype != np.float32
            or len(frames["depth"]) != COUNT or not np.all(np.diff(frames["time_s"]) > 0)
            or not np.isfinite(frames["time_s"]).all()
            or not np.isfinite(frames["depth"]).all() or (frames["depth"] < 0).any()):
        raise ValueError("Replay has invalid frames, depth, or simulation timestamp order")
    result.update(archive_sha256=digest, camera=manifest["camera"])
    return frames, width, height


def pipeline(width, height, fovy, correspondence_device="cpu"):
    from src.slam.slam_pipeline import SLAMPipeline
    from src.slam.uncertainty import AUTHORED_SEED

    return SLAMPipeline(CameraIntrinsics.from_fov(width, height, fovy),
        voxel_size=VOXEL_M, cloud_config_key="1", initial_pose=np.eye(4), initial_pose_provenance=AUTHORED_SEED,
        correspondence_device=correspondence_device)


def registration_row(consumer):
    metrics = consumer.registration_metrics
    fields = ("accepted", "rejection_reason", "fitness", "inlier_rmse",
              "observable_rank", "correspondences", "source_points", "target_points")
    return dict({key: metrics[key] for key in fields}, support_state=consumer.pose_support.state)


def rejection_cases(correspondence_device="cpu"):
    width, height = 320, 240
    shape = (height, width)
    baseline = np.full(shape, 1., dtype=np.float32)
    cases = {
        'missing-depth': None,
        'cleaned-invalid': clean_metric_depth(np.full(shape, np.nan, dtype=np.float32), 20.),
        'low-overlap': np.full(shape, 2., dtype=np.float32),
        'sparse': np.pad(np.ones((1, 1), dtype=np.float32), ((0, height - 1), (0, width - 1))),
    }
    rejected = {}
    for name, depth in cases.items():
        consumer = pipeline(width, height, 70., correspondence_device)
        rgb = np.zeros((*shape, 3), dtype=np.uint8)
        consumer.process_frame(SensorFrame(rgb=rgb, depth=baseline, ground_truth_pose=None, sim_time=0.))
        held = consumer.process_frame(SensorFrame(rgb=rgb, depth=depth, ground_truth_pose=None, sim_time=0.01))
        row = registration_row(consumer)
        rejected[name] = dict(row, held_pose=held.tolist())

    # Supply a prepared line to exercise precisely the observable-rank guard
    # after correspondence counting. The other cases use ordinary preparation.
    import open3d as o3d
    import src.slam.slam_pipeline as slam_module

    line = o3d.geometry.PointCloud()
    x = np.linspace(-1., 1., 120)
    line.points = o3d.utility.Vector3dVector(np.column_stack((x, np.zeros((120, 2)))))
    line.normals = o3d.utility.Vector3dVector(np.tile([1., 0., 0.], (120, 1)))
    consumer = pipeline(width, height, 70., correspondence_device)
    with patch.object(slam_module, "registration_cloud", return_value=(line, VOXEL_M)):
        rgb = np.zeros((*shape, 3), dtype=np.uint8)
        consumer.process_frame(SensorFrame(rgb=rgb, depth=baseline, ground_truth_pose=None, sim_time=0.))
        held = consumer.process_frame(SensorFrame(rgb=rgb, depth=baseline, ground_truth_pose=None, sim_time=0.01))
    rejected["rank-one-prepared-line"] = dict(registration_row(consumer), held_pose=held.tolist())
    if rejected["rank-one-prepared-line"]["rejection_reason"] != "insufficient_rank":
        raise ValueError("Prepared rank-one case did not exercise the expected guard")
    return rejected


def replay(source, output, result, profile, candidate, correspondence_device="cpu"):
    frames, width, height = read_replay(source, result)
    consumers = [pipeline(width, height, float(fovy), correspondence_device) for fovy in frames["fovy"]]
    profiling = cProfile.Profile() if profile else nullcontext()
    with candidate(), profiling:
        for index in range(COUNT):
            now = float(frames["time_s"][index])
            inputs = [SensorFrame(rgb=frames["rgb"][index, slot], depth=frames["depth"][index, slot],
                ground_truth_pose=None, sim_time=now, body_from_camera=frames["mounts"][slot])
                for slot in range(len(consumers))]
            lookup = result["lookup"]
            build_before, query_before = lookup["build_ms"], lookup["query_ms"]
            before = perf_counter()
            poses = [consumer.process_frame(frame) for consumer, frame in zip(consumers, inputs)]
            execute_ms = (perf_counter() - before) * 1e3
            if index == 0:
                result["startup_to_first_pose_ms"] = (perf_counter() - PROCESS_START) * 1e3
            result["rows"].append(dict(index=index, sim_time_s=now, warmup=index < WARMUP,
                slam_ms=execute_ms, capture_ms=float(frames["capture_ms"][index]),
                index_build_ms=lookup["build_ms"] - build_before, lookup_ms=lookup["query_ms"] - query_before,
                capture_to_pose_ms=execute_ms + float(frames["capture_ms"][index]),
                pose=np.asarray(poses).tolist(), reference=frames["reference"][index].tolist(),
                decisions=[registration_row(consumer) for consumer in consumers]))
    if profile:
        profiling.dump_stats(output / "cpu.prof")
        with (output / "profile.txt").open("w", encoding="utf-8") as log:
            pstats.Stats(profiling, stream=log).sort_stats("cumulative").print_stats(60)
    with candidate():
        result["rejections"] = rejection_cases(correspondence_device)
    if any(row["accepted"] for row in result["rejections"].values()):
        raise ValueError("A deliberately unsupported frame was accepted")
    result["stages"] = {}
    for key in ("slam_ms", "capture_ms", "capture_to_pose_ms", "index_build_ms", "lookup_ms"):
        values = [r[key] for r in result["rows"] if not r["warmup"]]
        result["stages"][key] = dict(median=float(np.median(values)), p95=float(np.percentile(values, 95)))


@contextmanager
def correspondences(mode, report):
    import src.slam.surface_odometry as odometry

    counters = report.setdefault("lookup", dict(build_ms=0., query_ms=0., queries=0,
        cpu_ambiguous_queries=0, queried_points=0))
    upper = CORRESPONDENCE_M if mode == "bounded-cpu" else np.inf
    if mode == "cuda":
        import warp as wp
        from scripts.slam_warp_correspondence import WarpCorrespondence

        if wp.__version__ != "1.12.0":
            raise RuntimeError("The experiment requires Warp 1.12.0")
        device = wp.get_device("cuda:0")
        report["cuda"] = dict(device=str(device), name=device.name, warp=wp.__version__)

    class TimedCorrespondence:
        def __init__(self, points):
            start = perf_counter()
            self.index = (WarpCorrespondence(points, CORRESPONDENCE_M, device, counters)
                          if mode == "cuda" else cKDTree(points))
            counters["build_ms"] += (perf_counter() - start) * 1e3

        def query(self, points):
            start = perf_counter()
            value = (self.index.query(points) if mode == "cuda"
                     else self.index.query(points, distance_upper_bound=upper))
            counters["query_ms"] += (perf_counter() - start) * 1e3
            counters["queries"] += 1
            return value

    with patch.object(odometry, "cKDTree", TimedCorrespondence):
        yield


def pose_errors(a, b):
    translation = np.linalg.norm(a[..., :3, 3] - b[..., :3, 3], axis=-1)
    delta = a[..., :3, :3] @ np.swapaxes(b[..., :3, :3], -2, -1)
    angle = Rotation.from_matrix(delta.reshape((-1, 3, 3))).magnitude()
    return translation, np.rad2deg(angle)


def compare(cpu, candidate):
    if cpu["status"] != "completed" or candidate["status"] != "completed":
        raise ValueError("Both reports must record a complete run")
    if cpu["archive_sha256"] != candidate["archive_sha256"] or len(cpu["rows"]) != COUNT or len(candidate["rows"]) != COUNT:
        raise ValueError("The compared reports must use the same frozen archive and frame count")
    contract = ("accepted", "rejection_reason", "observable_rank", "support_state")
    numeric = ("correspondences", "source_points", "target_points", "fitness", "inlier_rmse")
    max_m, max_deg = 0., 0.
    differences = []
    numeric_deltas = dict.fromkeys(numeric, 0.)
    reference_errors = {"cpu": [], "candidate": []}
    for left, right in zip(cpu["rows"], candidate["rows"]):
        if (left["index"], left["sim_time_s"], left["warmup"]) != (right["index"], right["sim_time_s"], right["warmup"]):
            raise ValueError("The archived frame identity or timing window differs")
        lc, rc = left["decisions"], right["decisions"]
        if len(lc) != len(rc):
            raise ValueError("Mismatched camera count")
        poses_a, poses_b = np.array(left["pose"]), np.array(right["pose"])
        metres, degrees = pose_errors(poses_a, poses_b)
        for i, (one, other) in enumerate(zip(lc, rc)):
            if any(one[field] != other[field] for field in contract):
                differences.append(dict(frame=left["index"], camera=i, cpu=one, candidate=other))
            if one["accepted"] and other["accepted"]:
                max_m = max(max_m, float(metres[i]))
                max_deg = max(max_deg, float(degrees[i]))
            for name in numeric:
                if one[name] is not None and other[name] is not None:
                    numeric_deltas[name] = max(numeric_deltas[name], abs(one[name] - other[name]))
        for name, row in (("cpu", left), ("candidate", right)):
            trans, rot = pose_errors(np.array(row["pose"]), np.array(row["reference"]))
            reference_errors[name].extend(zip(trans.tolist(), rot.tolist()))
    refusals = all(
        not cpu["rejections"][name]["accepted"] and not candidate["rejections"][name]["accepted"]
        and all(cpu["rejections"][name][f] == candidate["rejections"][name][f] for f in contract)
        and cpu["rejections"][name]["held_pose"] == candidate["rejections"][name]["held_pose"]
        for name in cpu["rejections"]
    )
    delta_pct = {name: 100 * (candidate["stages"][name]["p95"] / cpu["stages"][name]["p95"] - 1)
                 for name in ("slam_ms", "capture_to_pose_ms")}
    return dict(readiness_pass=refusals and not differences and max_m <= POSE_M and max_deg <= POSE_DEG,
        refusal_equivalence=refusals, decision_differences=differences, numeric_max_delta=numeric_deltas,
        pose_max_m=max_m, pose_max_deg=max_deg, relative_reference_errors={
            backend: dict(median_m=float(np.median(np.asarray(values)[:, 0])),
                          p95_m=float(np.percentile(np.asarray(values)[:, 0], 95)),
                          p95_deg=float(np.percentile(np.asarray(values)[:, 1], 95)))
            for backend, values in reference_errors.items()},
        cpu_p95_ms={k: v["p95"] for k, v in cpu["stages"].items()},
        candidate_p95_ms={k: v["p95"] for k, v in candidate["stages"].items()},
        change_p95_pct=delta_pct, latency_gate=delta_pct["capture_to_pose_ms"] <= -10.)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("capture", "cpu", "bounded-cpu", "cuda", "compare"))
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--clip", choices=tuple(CLIPS), default="dashboard")
    parser.add_argument("--expect-gl", default="")
    parser.add_argument("--profile", action="store_true")
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    if args.case == "compare":
        if args.reference is None:
            parser.error("compare requires --reference pointing to the CPU run")
        cpu = json.loads((args.reference / "report.json").read_text())
        candidate = json.loads((args.inputs / "report.json").read_text())
        write_json(args.output, compare(cpu, candidate))
        return 0
    args.output.mkdir(parents=True, exist_ok=False)
    report = dict(case=args.case, rows=[], revision=revision(), start_utc=timestamp(), python=sys.version,
        packages={p: version(p) for p in ("mujoco", "open3d", "numpy", "scipy")},
        threads={k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS")})
    with record_vram(args.output, report):
        try:
            if args.case == "capture":
                capture(args.inputs, args.output, args.clip, args.expect_gl, report)
            else:
                replay(args.inputs, args.output, report, args.profile, partial(correspondences, args.case, report))
            report["status"] = "completed"
        except Exception:
            report.update(status="failed", traceback=traceback.format_exc())
            print(report["traceback"], file=sys.stderr)
    report.update(end_utc=timestamp(), elapsed_s=perf_counter() - PROCESS_START)
    write_json(args.output / "report.json", report)
    return int(report["status"] != "completed")


if __name__ == "__main__":
    sys.exit(main())
