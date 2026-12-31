"""Paired offline Warp RGB-D readback experiment for issue #25."""
from __future__ import annotations

import argparse
from hashlib import sha256 as hash_bytes
from io import BytesIO
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter
import traceback

START = perf_counter()
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mujoco
import numpy as np
import warp as wp

from scripts.benchmark_mujoco_warp import WarpCamera, STATE, camera_settings, record_vram, unpack_rgb
from scripts.benchmark_slam_gpu import revision, sha256, timestamp, write_json
from src.bridge.depth import clean_metric_depth
from src.slam.empirical_map_contract import assess_empirical_map_request

HEADROOM_MIB = 1024
E33_NAMES = ("baseline", "near-clip", "small-feature", "excluded-geometry", "visible-control")


@wp.kernel
def prepare_pixels(
    packed: wp.array2d(dtype=wp.uint32), raw: wp.array2d(dtype=wp.float32),
    rgb_offsets: wp.array(dtype=wp.int32), depth_offsets: wp.array(dtype=wp.int32),
    image_width: int, crop_x: int, crop_y: int, crop_width: int, crop_height: int,
    cameras: int, far_threshold: float, max_depth: float,
    rgb: wp.array(dtype=wp.uint8), depth: wp.array(dtype=wp.float32),
):
    index = wp.tid()
    pixels = crop_width * crop_height
    world = index // (cameras * pixels)
    camera = (index // pixels) % cameras
    pixel = index % pixels
    source = (crop_y + pixel // crop_width) * image_width + crop_x + pixel % crop_width
    value = packed[world, rgb_offsets[camera] + source]
    rgb[3 * index] = wp.uint8((value >> wp.uint32(16)) & wp.uint32(255))
    rgb[3 * index + 1] = wp.uint8((value >> wp.uint32(8)) & wp.uint32(255))
    rgb[3 * index + 2] = wp.uint8(value & wp.uint32(255))
    distance = raw[world, depth_offsets[camera] + source]
    depth[index] = 0.0
    if wp.isfinite(distance) and distance > 0.0 and distance < far_threshold and distance <= max_depth:
        depth[index] = distance


def check_layout(worlds, width, height, offsets, packed, raw):
    expected = (worlds, len(offsets) * width * height)
    if tuple(packed.shape) != expected or tuple(raw.shape) != expected:
        raise ValueError("Warp RGB-D buffer dimensions differ from the frozen equal-resolution layout")
    for channel_offsets in zip(*offsets):
        if sorted(channel_offsets) != list(range(0, expected[1], width * height)):
            raise ValueError("Camera intervals do not exactly cover the packed buffer")


def check_crop(width, height, crop):
    x, y, w, h = crop
    if min(x, y) < 0 or min(w, h) < 1 or x + w > width or y + h > height:
        raise ValueError("Crop is outside the source image")


def host_prepare(packed, raw, offsets, width, height, crop, far, max_depth=20.0):
    """Reference full host readback, with crop selection before CPU unpack/clean."""
    worlds = packed.shape[0]
    check_layout(worlds, width, height, offsets, packed, raw)
    check_crop(width, height, crop)
    x, y, w, h = crop
    size = width * height
    full_ordered = crop == (0, 0, width, height) and [a for a, _ in offsets] == list(range(0, packed.shape[1], size))
    shape = worlds, len(offsets), h, w
    if full_ordered:
        rgb = unpack_rgb(packed).reshape(*shape, 3)
    else:
        rgb = np.empty((*shape, 3), np.uint8)
    depth = np.empty(shape, np.float32)
    for slot, (a, b) in enumerate(offsets):
        if not full_ordered:
            colors = packed[:, a:a+size].reshape(worlds, height, width)[:, y:y+h, x:x+w]
            rgb[:, slot] = unpack_rgb(colors)
        distances = raw[:, b:b+size].reshape(worlds, height, width)[:, y:y+h, x:x+w]
        for world in range(worlds):
            depth[world, slot] = clean_metric_depth(distances[world], far, max_depth)
    return rgb, depth


class DevicePrepare:
    def __init__(self, packed, raw, offsets, worlds, width, height, crop, far, device, max_depth=20.0):
        check_layout(worlds, width, height, offsets, packed, raw)
        check_crop(width, height, crop)
        if not np.isfinite([far, max_depth]).all() or min(far, max_depth) <= 0:
            raise ValueError("Metric cutoffs must be finite and positive")
        self.packed, self.raw = packed, raw
        self.device = device
        self.width, self.crop, self.cameras = width, crop, len(offsets)
        self.worlds = worlds
        rgb_offsets, depth_offsets = zip(*offsets)
        self.rgb_offsets = wp.array(np.array(rgb_offsets, np.int32), dtype=wp.int32, device=device)
        self.depth_offsets = wp.array(np.array(depth_offsets, np.int32), dtype=wp.int32, device=device)
        self.far = float(np.float32(far * .99))
        self.max_depth = float(np.float32(max_depth))
        self.count = worlds * self.cameras * crop[2] * crop[3]
        self.rgb = wp.empty(self.count * 3, dtype=wp.uint8, device=device)
        self.depth = wp.empty(self.count, dtype=wp.float32, device=device)

    def run(self):
        x, y, w, h = self.crop
        wp.launch(prepare_pixels, dim=self.count, inputs=[self.packed, self.raw, self.rgb_offsets,
                  self.depth_offsets, self.width, x, y, w, h, self.cameras, self.far, self.max_depth],
                  outputs=[self.rgb, self.depth], device=self.device)
        wp.synchronize_device(self.device)

    def read(self):
        _, _, w, h = self.crop
        shape = self.worlds, self.cameras, h, w
        rgb = self.rgb.numpy().reshape(*shape, 3)
        depth = self.depth.numpy().reshape(shape)
        wp.synchronize_device(self.device)
        return rgb, depth


def verify_arrays(a, b):
    if any(x.shape != y.shape or x.dtype != y.dtype or not np.array_equal(x, y) for x, y in zip(a, b)):
        raise ValueError("Packed color or cleaned depth differs from the host reference")
    if not np.array_equal(a[1] > 0, b[1] > 0):
        raise ValueError("Cleaned validity mask differs from the host reference")


def encode(arrays, crop, camera_ids, now):
    rgb, depth = arrays
    buffer = BytesIO()
    np.savez(buffer, rgb=rgb, depth=depth, sim_time_s=np.float64(now),
             world_ids=np.arange(rgb.shape[0], dtype=np.int32), camera_ids=np.asarray(camera_ids, np.int32),
             crop_xywh=np.asarray(crop, np.int32))
    return buffer.getvalue()


def free_mib():
    value = subprocess.check_output(["nvidia-smi", "--id=0", "--query-gpu=memory.free",
                                     "--format=csv,noheader,nounits"], text=True).strip()
    return int(value)


def confirm_input(path, selected=None):
    manifest = dict(line.split("  ", 1)[::-1] for line in (path / "input-sha256.txt").read_text().splitlines())
    names = selected if selected is not None else tuple(manifest)
    for name in names:
        if sha256(path / name) != manifest[name]:
            raise ValueError(f"Frozen input hash mismatch: {name}")
    return {name: manifest[name] for name in names}


def scene(args, case, report):
    if case == "dashboard":
        path = args.dashboard
        report["input_hashes"] = confirm_input(path)
        model = mujoco.MjModel.from_binary_path(str(path / "scene.mjb"))
        with np.load(path / "replay.npz") as archive:
            states = archive["states"]
        meta = json.loads((path / "input.json").read_text())
        data = mujoco.MjData(model)
        ids = list(meta["camera_ids"].values())
        width, height = meta["config"]["resolution"]

        def advance(index):
            mujoco.mj_setState(model, data, states[index+1], STATE)
            mujoco.mj_forward(model, data)
            expected = meta["boot_elapsed_s"] + (index+1) * meta["frame_dt_s"]
            if abs(float(data.time)-expected) > 1e-10:
                raise ValueError("Frozen dashboard timestamp mismatch")
            return expected
    else:
        path = args.e33
        report["input_hashes"] = confirm_input(path)
        assets = {file.relative_to(path / "assets").as_posix(): file.read_bytes()
                  for file in (path / "assets").rglob("*") if file.is_file()}
        model = mujoco.MjModel.from_xml_string((path / f"{case}.xml").read_text(), assets)
        data = mujoco.MjData(model)
        ids = [model.cam("robot_a_cam").id]
        width, height = 1920, 1440

        def advance(index):
            mujoco.mj_forward(model, data)
            if data.time != 0.0:
                raise ValueError("Stationary E33 timestamp changed")
            return 0.0
    advance(0)
    return model, data, ids, width, height, advance


def collect_host(camera, crop, far, camera_ids, now):
    before = perf_counter()
    packed, raw = camera.rc.rgb_data.numpy(), camera.rc.depth_data.numpy()
    wp.synchronize_device(camera.device)
    read = perf_counter()
    arrays = host_prepare(packed, raw, camera.offsets, camera.width, camera.height, crop, far)
    processed = perf_counter()
    artifact = encode(arrays, crop, camera_ids, now)
    end = perf_counter()
    return arrays, artifact, dict(readback_ms=(read-before)*1000, host_processing_ms=(processed-read)*1000,
                                  device_processing_ms=0.0, artifact_ms=(end-processed)*1000,
                                  transferred_bytes=packed.nbytes+raw.nbytes, downstream_ms=(end-before)*1000)


def collect_device(preparer, crop, camera_ids, now):
    before = perf_counter()
    preparer.run()
    processed = perf_counter()
    arrays = preparer.read()
    read = perf_counter()
    artifact = encode(arrays, crop, camera_ids, now)
    end = perf_counter()
    return arrays, artifact, dict(readback_ms=(read-processed)*1000, host_processing_ms=0.0,
                                  device_processing_ms=(processed-before)*1000, artifact_ms=(end-read)*1000,
                                  transferred_bytes=sum(a.nbytes for a in arrays), downstream_ms=(end-before)*1000)


def compare_case(args, case, output, report):
    report["headroom_before_mib"] = free_mib()
    if report["headroom_before_mib"] < HEADROOM_MIB:
        raise RuntimeError("Insufficient free GPU memory before context creation")
    model, data, ids, width, height, advance = scene(args, case, report)
    settings = camera_settings(model, ids, width, height)
    report["camera"] = settings
    far = settings["far_m"]
    crops = {"full": (0, 0, width, height), "tile": (width//2-16, height//2-16, 32, 32)}
    report["crops"] = crops
    camera = WarpCamera(model, data, ids, width, height, args.worlds, report)
    try:
        preps = {name: DevicePrepare(camera.rc.rgb_data, camera.rc.depth_data, camera.offsets, args.worlds,
                                     width, height, crop, far, camera.device) for name, crop in crops.items()}
        report["headroom_after_allocation_mib"] = free_mib()
        if report["headroom_after_allocation_mib"] < HEADROOM_MIB:
            raise RuntimeError("Insufficient headroom after context and candidate allocation")
        report["rows"] = []
        for index in range(args.warmup + args.iterations):
            now = advance(index)
            render = camera.render_only(data, args.worlds)
            row = dict(index=index, warmup=index < args.warmup, sim_time_s=now, **render, outputs={})
            render_ms = sum(render.values())
            names = list(crops) if index % 2 == 0 else list(reversed(crops))
            for name in names:
                crop = crops[name]
                results = {}
                host_first = (index + args.pair) % 2 == 0
                order = ("host", "device") if host_first else ("device", "host")
                for side in order:
                    if side == "host":
                        results[side] = collect_host(camera, crop, far, ids, now)
                    else:
                        results[side] = collect_device(preps[name], crop, ids, now)
                a, blob_a, host_stages = results["host"]
                b, blob_b, gpu_stages = results["device"]
                verify_arrays(a, b)
                if blob_a != blob_b:
                    raise ValueError("Serialized RGB-D records differ")
                for stages in (host_stages, gpu_stages):
                    stages["finished_artifact_ms"] = render_ms + stages["downstream_ms"]
                row["outputs"][name] = dict(host=host_stages, device=gpu_stages,
                                            valid_pixels=int(np.count_nonzero(a[1])),
                                            artifact_bytes=len(blob_a), sha256=hash_bytes(blob_a).hexdigest(), exact=True)
                if index == 0:
                    (output / f"{name}-host.npz").write_bytes(blob_a)
                    (output / f"{name}-device.npz").write_bytes(blob_b)
                    if name == "full":
                        depth = a[1][0,0]
                        refusal = assess_empirical_map_request(depth, expected_identity=None,
                                                               now_s=now, operation="free_sensing_volume")
                        if refusal.status != "refused":
                            raise RuntimeError("Unqualified Warp data accepted for free-space evidence")
                        report["free_space_refusal"] = refusal.snapshot()
                        report["center_depth_m"] = float(depth[height//2, width//2])
                del results, a, b, blob_a, blob_b
            report["rows"].append(row)
            if index == 0:
                report["startup_through_first_pair_ms"] = (perf_counter()-START)*1000
            if index % 20 == 19:
                write_json(output / "partial.json", report)
        timed = [row for row in report["rows"] if not row["warmup"]]
        report["summary"] = {}
        for name in crops:
            report["summary"][name] = {}
            for side in ("host", "device"):
                stages = {key: [r["outputs"][name][side][key] for r in timed]
                          for key in timed[0]["outputs"][name][side]}
                summary = {key: dict(median=float(np.median(v)), p95=float(np.percentile(v, 95))) for key, v in stages.items()}
                summary["camera_frames_per_s"] = args.worlds * len(ids) * len(timed) * 1000 / sum(stages["finished_artifact_ms"])
                report["summary"][name][side] = summary
    finally:
        camera.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dashboard", type=Path, required=True)
    parser.add_argument("--e33", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--case", choices=("dashboard", *E33_NAMES), required=True)
    parser.add_argument("--worlds", type=int, choices=(1, 8, 32, 64), required=True)
    parser.add_argument("--warmup", type=int, default=20)
    parser.add_argument("--iterations", type=int, default=100)
    parser.add_argument("--pair", type=int, default=1)
    args = parser.parse_args()
    if args.warmup < 0 or args.iterations < 1 or args.warmup+args.iterations > 120:
        parser.error("Use 1–120 frozen iterations including nonnegative warmup")
    args.output.mkdir(parents=True, exist_ok=False)
    report = dict(status="started", started_at=timestamp(), revision=revision(), worlds=args.worlds, case=args.case,
                  pair=args.pair, warmup=args.warmup, iterations=args.iterations,
                  versions=dict(mujoco=mujoco.__version__, mujoco_warp=version("mujoco-warp"),
                                warp=wp.__version__, numpy=np.__version__))
    try:
        if tuple(report["versions"].values()) != ("3.6.0", "3.6.0", "1.12.0", "2.4.3"):
            raise RuntimeError("Pinned MuJoCo, MuJoCo Warp, Warp and NumPy versions are required")
        with record_vram(args.output, report), wp.ScopedDevice("cuda:0"):
            compare_case(args, args.case, args.output, report)
        samples = report["vram"].get("devices", {})
        if not samples or min(row["min_free_mib"] for row in samples.values()) < HEADROOM_MIB:
            raise RuntimeError("Required sampled memory headroom was not established")
        report["status"] = "completed"
    except BaseException:
        report["status"] = "failed"
        report["error"] = traceback.format_exc()
        raise
    finally:
        report["ended_at"] = timestamp()
        write_json(args.output / "report.json", report)


if __name__ == "__main__":
    main()
