"""Frozen standalone and contended YOLO11 CPU/CUDA experiment for issue #24."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256 as array_sha256
from importlib.metadata import version
import json
from pathlib import Path
import sys
from time import perf_counter
import traceback

START = perf_counter()
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import cv2
import mujoco
import numpy as np
import torch

from scripts.benchmark_mujoco_warp import ClassicCamera, STATE, record_vram
from scripts.benchmark_slam_gpu import pipeline, read_replay, revision, sha256, timestamp, write_json
from src.bridge.depth import clean_metric_depth
from src.bridge.sensor_types import SensorFrame
from src.perception.backends.yolov11_backend import INDOOR_CLASSES, YOLOv11Backend

WEIGHT_SHA = "0ebbc80d4a7680d14987a577cd21342b65ecfd94632bd9a8da63ae6417644ee1"
ARCHIVE_SHA = "ca832b12a35acee70d1760e976c570aeca5a14d172040baa560bb6a54bd31dcf"
COCO_SHA = "54c67fe9ef88313e021ec0e92b73c200167bb0a86633e8df8658d832cca828c9"
BUS_SHA = "c02019c4979c191eb739ddd944445ef408dad5679acab6fd520ef9d434bfbc63"


def iou(a, b):
    x1, y1, x2, y2 = a
    u1, v1, u2, v2 = b
    intersection = max(0, min(x2, u2) - max(x1, u1)) * max(0, min(y2, v2) - max(y1, v1))
    union = (x2-x1)*(y2-y1) + (u2-u1)*(v2-v1) - intersection
    return intersection / union if union else 0.0


def match(left, right, cutoff):
    """Deterministic maximum-cardinality matching with no double-counted boxes."""
    adjacency = [[j for j, b in enumerate(right)
                  if a["class_id"] == b["class_id"] and iou(a["box"], b["box"]) >= cutoff]
                 for a in left]
    owners = {}

    def augment(i, seen):
        for j in adjacency[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in owners or augment(owners[j], seen):
                owners[j] = i
                return True
        return False

    for i in range(len(left)):
        augment(i, set())
    pairs = sorted((i, j) for j, i in owners.items())
    matched_left = {i for i, _ in pairs}
    return pairs, [i for i in range(len(left)) if i not in matched_left], [j for j in range(len(right)) if j not in owners]


def detect(backend, frame, ready, device, identity):
    begin = perf_counter()
    result = backend.process_frame(frame)
    if device == "cuda:0":
        torch.cuda.synchronize()
    end = perf_counter()
    return dict(id=identity, queue_ms=(begin-ready)*1000, inference_ms=(end-begin)*1000,
                frame_to_detection_ms=(end-ready)*1000,
                boxes=[dict(class_id=item.class_id, box=list(item.bbox_xyxy), score=item.score)
                       for item in result.items])


def verify_backend(backend, device):
    predictor = backend._yolo.predictor
    actual = str(predictor.device)
    dtype = str(next(predictor.model.model.parameters()).dtype)
    expected = dict(imgsz=640, conf=0.25, iou=0.7, rect=True, half=False, max_det=300)
    observed = {k: getattr(predictor.args, k) for k in expected}
    if actual != device or dtype != "torch.float32" or observed != expected or predictor.model.fp16:
        raise RuntimeError(f"Unexpected predictor settings: {actual}, {dtype}, {observed}")
    return dict(device=actual, dtype=dtype, args=observed, tensor_image_size=list(predictor.imgsz))


def diagnostic_images(args):
    if sha256(args.coco / "coco8.zip") != COCO_SHA or sha256(args.bus) != BUS_SHA:
        raise ValueError("Diagnostic archive or bus digest failure")
    dataset = args.coco / "coco8"
    yield "empty", np.zeros((240, 320, 3), np.uint8), None
    paths = [args.bus, *sorted((dataset / "images").rglob("*.jpg"))]
    if len(paths) != 9:
        raise ValueError("Expected one bus and eight COCO8 photographs")
    for path in paths:
        img = cv2.resize(cv2.imread(str(path)), (320, 240), interpolation=cv2.INTER_AREA)
        labels = None
        if path != args.bus:
            labels = []
            label_file = dataset / "labels" / path.parent.name / (path.stem + ".txt")
            for line in label_file.read_text().splitlines():
                cls, cx, cy, width, height = map(float, line.split())
                width, height = width*320, height*240
                if int(cls) not in INDOOR_CLASSES or min(width, height) < 20:
                    continue
                cx, cy = cx*320, cy*240
                labels.append(dict(class_id=int(cls), box=[cx-width/2, cy-height/2, cx+width/2, cy+height/2]))
        yield path.stem, img, labels
        for factor in (0.25, 0.5, 0.75):
            changed = np.clip(128+(img.astype(np.float32)-128)*factor, 0, 255).astype(np.uint8)
            yield f"{path.stem}:{factor}", changed, None


def diagnostics(args, backend):
    rows = []
    for identity, image, labels in diagnostic_images(args):
        frame = SensorFrame(image, None, None, 0.0)
        row = detect(backend, frame, perf_counter(), args.device, identity)
        row["labels"] = labels
        backend.apply_params({"confidence": 0.20})
        try:
            row["near_threshold"] = [box for box in detect(backend, frame, perf_counter(), args.device, identity)["boxes"]
                                     if 0.20 <= box["score"] <= 0.30]
        finally:
            backend.apply_params({"confidence": 0.25})
        rows.append(row)
    return rows


def render_one(camera, data, slot):
    renderer = camera.renderer
    renderer.update_scene(data, camera=slot)
    rgb = renderer.render()
    renderer.enable_depth_rendering()
    try:
        depth = clean_metric_depth(renderer.render(), camera.settings["far_m"])
    finally:
        renderer.disable_depth_rendering()
    return rgb, depth


def timing(args, report, output):
    frames, width, height = read_replay(args.archive, report)
    if report["archive_sha256"] != ARCHIVE_SHA or sha256(args.weights) != WEIGHT_SHA:
        raise ValueError("Frozen archive or weights changed")
    report["weight_sha256"] = WEIGHT_SHA
    if args.device == "cuda:0" and not torch.cuda.is_available():
        raise RuntimeError("Explicit CUDA device unavailable")
    torch.set_num_threads(4)
    # The Argus registry may already have configured interop at import time.
    if torch.get_num_interop_threads() != 1:
        torch.set_num_interop_threads(1)
    report["torch_threads"] = dict(intraop=torch.get_num_threads(), interop=torch.get_num_interop_threads())
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    before = perf_counter()
    backend = YOLOv11Backend(str(args.weights), device=args.device)
    backend._yolo.overrides.update(imgsz=640, iou=0.7, rect=True, half=False, max_det=300)
    if args.device == "cuda:0":
        torch.cuda.synchronize()
    report["model_init_ms"] = (perf_counter()-before)*1000
    report["parameter_device"] = str(next(backend.model.parameters()).device)
    if report["parameter_device"] != args.device:
        raise RuntimeError("Model parameter is on the wrong device")
    camera = None
    if args.mode == "concurrent":
        manifest = dict(line.split("  ", 1)[::-1] for line in (args.replay / "input-sha256.txt").read_text().splitlines())
        for name in ("scene.mjb", "replay.npz", "input.json"):
            if sha256(args.replay / name) != manifest[name]:
                raise ValueError(f"Frozen file changed: {name}")
        model = mujoco.MjModel.from_binary_path(str(args.replay / "scene.mjb"))
        data = mujoco.MjData(model)
        with np.load(args.replay / "replay.npz") as saved:
            states = saved["states"]
        camera = ClassicCamera(model, [0, 1], width, height, args.expected_gl, report)
        consumers = [pipeline(width, height, float(fovy)) for fovy in frames["fovy"]]
    report["rows"] = []
    mixed_images = list(diagnostic_images(args)) if args.mixed else []
    if mixed_images:
        report["mixed_input_manifest"] = [dict(id=identity, sha256=array_sha256(image.tobytes()).hexdigest())
                                          for identity, image, _ in mixed_images]
    try:
        with ThreadPoolExecutor(max_workers=1) as executor:
            for index in range(120):
                now = float(frames["time_s"][index])
                inputs = [SensorFrame(frames["rgb"][index, slot], frames["depth"][index, slot], None, now,
                                      body_from_camera=frames["mounts"][slot]) for slot in range(2)]
                detector_inputs = list(inputs)
                substitution = None
                if mixed_images:
                    sample_index = index % len(mixed_images)
                    _, image, _ = mixed_images[sample_index]
                    detector_inputs[1] = SensorFrame(image, None, None, now)
                    substitution = report["mixed_input_manifest"][sample_index]
                if camera:
                    mujoco.mj_setState(model, data, states[index+1], STATE)
                    mujoco.mj_forward(model, data)
                start = perf_counter()
                jobs, rows, rendered = [], [], []
                for slot, frame in enumerate(detector_inputs):
                    if camera:
                        rendered.append(render_one(camera, data, slot))
                    ready = perf_counter()
                    identity = f"{index}:{slot}"
                    if camera:
                        jobs.append(executor.submit(detect, backend, frame, ready, args.device, identity))
                    else:
                        rows.append(detect(backend, frame, ready, args.device, identity))
                capture_end = perf_counter()
                if camera:
                    for consumer, frame in zip(consumers, inputs):
                        consumer.process_frame(frame)
                    slam_end = perf_counter()
                    rows = [job.result() for job in jobs]
                else:
                    slam_end = capture_end
                end = perf_counter()
                item = dict(index=index, sim_time_s=now, warmup=index < 20, detections=rows,
                            step_ms=(end-start)*1000, camera_1_detector_substitution=substitution)
                if camera:
                    item.update(capture_ms=(capture_end-start)*1000, capture_to_slam_ms=(slam_end-start)*1000,
                                rgb_exact=[bool(np.array_equal(color, frame.rgb)) for (color, _), frame in zip(rendered, inputs)],
                                depth_exact=[bool(np.array_equal(depth, frame.depth)) for (_, depth), frame in zip(rendered, inputs)])
                report["rows"].append(item)
                if index == 0:
                    report["predictor"] = verify_backend(backend, args.device)
                    report["startup_to_first_pair_ms"] = (end-START)*1000
                if index % 20 == 19:
                    write_json(output / "partial.json", report)
    finally:
        if camera:
            camera.close()
    report["missing_or_duplicate"] = 240 - len({row["id"] for pair in report["rows"] for row in pair["detections"]})
    report["pending_at_next_step"] = 0
    report["diagnostics"] = diagnostics(args, backend)
    timed = [row for row in report["rows"] if not row["warmup"]]
    report["stages"] = {}
    for key in ("queue_ms", "inference_ms", "frame_to_detection_ms", "step_ms", "capture_ms", "capture_to_slam_ms"):
        values = [pair[key] for pair in timed if key in pair] or [row[key] for pair in timed for row in pair["detections"] if key in row]
        if values:
            report["stages"][key] = dict(median=float(np.median(values)), p95=float(np.percentile(values, 95)))
    if args.device == "cuda:0":
        report["allocator"] = dict(peak_allocated_bytes=torch.cuda.max_memory_allocated(), peak_reserved_bytes=torch.cuda.max_memory_reserved())


def compare_rows(left, right, cutoff=0.95):
    lookup = {row["id"]: row for row in right}
    if len(lookup) != len(right) or {row["id"] for row in left} != set(lookup) or len(left) != len(right):
        raise ValueError("Paired frame identities differ")
    result = dict(matches=0, unmatched_cpu=0, unmatched_cuda=0, empty_both=0, unmatched=[], confidence_delta=[])
    for row in left:
        a, b = row["boxes"], lookup[row["id"]]["boxes"]
        pairs, missing_a, missing_b = match(a, b, cutoff)
        result["matches"] += len(pairs)
        result["unmatched_cpu"] += len(missing_a)
        result["unmatched_cuda"] += len(missing_b)
        result["empty_both"] += int(not a and not b)
        result["confidence_delta"].extend(abs(a[i]["score"]-b[j]["score"]) for i, j in pairs)
        if missing_a or missing_b:
            result["unmatched"].append(dict(id=row["id"], cpu=[a[i] for i in missing_a], cuda=[b[j] for j in missing_b]))
    denominator = result["matches"] + result["unmatched_cpu"] + result["unmatched_cuda"]
    result["denominator"] = denominator
    result["agreement"] = result["matches"]/denominator if denominator else None
    result["max_confidence_delta"] = max(result.pop("confidence_delta"), default=None)
    return result


def label_score(rows):
    tp = fp = fn = 0
    for row in rows:
        if row["labels"] is None:
            continue
        pairs, extra, missing = match(row["boxes"], row["labels"], 0.50)
        tp += len(pairs)
        fp += len(extra)
        fn += len(missing)
    return dict(tp=tp, fp=fp, fn=fn, precision=tp/(tp+fp) if tp+fp else None, recall=tp/(tp+fn) if tp+fn else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "replay", "weights", "coco", "bus", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--mode", choices=("standalone", "concurrent"), required=True)
    parser.add_argument("--device", choices=("cpu", "cuda:0"), required=True)
    parser.add_argument("--expected-gl", default="NVIDIA")
    parser.add_argument("--mixed", action="store_true", help="Use the frozen positive-content detector replay")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    report = dict(status="started", started_at=timestamp(), revision=revision(), mode=args.mode, device=args.device, mixed=args.mixed,
                  versions={name: version(name) for name in ("ultralytics", "torch", "torchvision", "mujoco", "numpy", "scipy", "opencv-python", "open3d")})
    try:
        with record_vram(args.output, report):
            timing(args, report, args.output)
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
