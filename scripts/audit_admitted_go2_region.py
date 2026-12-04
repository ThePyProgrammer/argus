"""Compare the E36 archive with nominal CPU geometry. Offline diagnostics only."""

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import subprocess
import time
import traceback

import mujoco
import numpy as np

from src.slam.collision_volume_cover import enclosing_halfsize
from src.slam.free_space_source_audit import audit_free_space_source
from src.slam.scene_rgbd_reference import CAMERAS


E36_REPORT_SHA256 = "d24083f21e6d35f0a883c0663cab8b7429a38b5503e5e79f5e2b29ea3f7f7b3e"
RECTANGLE = [806, 566, 1113, 873]
B_FAR_M = .265
Q = np.array([[-.030, -.030, .240], [.030, .030, .260]])
B = np.array([[-.035, -.035, .235], [.035, .035, B_FAR_M]])
DIAGNOSTIC_GUARD_M = 1e-9


def read_baseline(archive):
    report_bytes = (archive / "report.json").read_bytes()
    if hashlib.sha256(report_bytes).hexdigest() != E36_REPORT_SHA256:
        raise ValueError("Expected the verified E36 archive report")
    record = json.loads(report_bytes)
    case = record["cases"]["baseline"]
    capture = case["capture"]
    if (not record["complete"] or record["rectangle_inclusive_indices"] != RECTANGLE
            or case["empirical"]["status"] != "experimental_support"
            or capture["camera_id"] != "A" or capture["simulation_time_s"] != 0
            or capture["sequence"] != 1):
        raise ValueError("Expected the admitted E36 baseline at the frozen footprint")

    manifest = record["artifact_sha256"]
    inputs = [name for name in manifest if name.startswith("assets/")]
    raw = {}
    for name in ["baseline.xml", "baseline.npz", *inputs]:
        path = (archive / name).resolve()
        if not path.is_relative_to(archive):
            raise ValueError(f"Unexpected archive path: {name}")
        raw[name] = path.read_bytes()
        if hashlib.sha256(raw[name]).hexdigest() != manifest[name]:
            raise ValueError(f"Archive digest mismatch: {name}")
    assets = {name.removeprefix("assets/"): raw[name] for name in inputs}
    # Load the verified bytes rather than reopening a mutable archive file.
    with np.load(io.BytesIO(raw["baseline.npz"]), allow_pickle=False) as pixels:
        depth = pixels["depth"]
    if depth.shape != (capture["height"], capture["width"]):
        raise ValueError("Archive depth dimensions differ from the capture")
    # E36 exported the input string through Windows text-mode write_text.
    # Verify the on-disk bytes above and the reconstructed source digest below.
    xml = raw["baseline.xml"].decode("utf-8").replace("\r\n", "\n")
    return xml, assets, capture, depth


def ray_report(model, data, origin, axes, slopes, observed, pixels, groups, clips):
    world_rays = np.column_stack((slopes, np.ones(len(slopes)))) @ axes.T
    norms = np.linalg.norm(world_rays, axis=1)
    directions = np.ascontiguousarray(world_rays / norms[:, None])
    ids = np.full(len(slopes), -1, dtype=np.int32)
    ranges = np.full(len(slopes), -1., dtype=np.float64)
    # An outer Euclidean cutoff for the axial far plane over the rectangle.
    cutoff = float(clips[1] * norms.max())
    started = time.perf_counter()
    mujoco.mj_multiRay(model, data, origin, directions.ravel(), groups, 1, -1,
                       ids, ranges, None, len(ids), cutoff)
    ray_wall_s = time.perf_counter() - started
    axial = np.where(ranges >= 0, ranges / norms, -1.)
    near, _ = clips
    valid = (ranges >= 0) & np.isfinite(observed) & (observed > 0)
    residual = np.abs(axial - observed)
    comparable = np.flatnonzero(valid)
    worst = comparable[np.argsort(residual[comparable], kind="stable")[-8:][::-1]]
    x0, y0, x1, y1 = RECTANGLE
    scalar = []
    for column, row in ((x0, y0), (x1, y0), (x0, y1), (x1, y1),
                        (959, 719), (960, 719), (959, 720), (960, 720)):
        idx = (row - y0) * (x1 - x0 + 1) + column - x0
        hit = np.full(1, -1, dtype=np.int32)
        distance = mujoco.mj_ray(model, data, origin, directions[idx], groups, 1, -1, hit)
        scalar_depth = distance / norms[idx] if distance >= 0 else -1.
        scalar.append(dict(pixel=[column, row], geom_ids_match=bool(ids[idx] == hit[0]),
                           axial_delta_m=float(abs(axial[idx] - scalar_depth))))
    checks_pass = all(row["geom_ids_match"] and row["axial_delta_m"] <= DIAGNOSTIC_GUARD_M for row in scalar)
    hist_ids, counts = np.unique(ids[ids >= 0], return_counts=True)
    summary = dict(
        ray_wall_s=ray_wall_s, no_hit=int((ranges < 0).sum()),
        before_near=int(((ranges >= 0) & (axial < near)).sum()),
        near_through_B_far=int(((axial >= near) & (axial <= B_FAR_M)).sum()),
        beyond_B_far=int((axial > B_FAR_M).sum()),
        comparable=int(valid.sum()),
        above_10_um=int((valid & (residual > 1e-5)).sum()),
        above_1_mm=int((valid & (residual > 1e-3)).sum()),
        residual_quantiles_m=dict(zip(("p50", "p95", "p99", "max"),
                                      np.quantile(residual[valid], [.5, .95, .99, 1.]).tolist()))
        if comparable.size else None,
        geom_hits={str(i): int(n) for i, n in zip(hist_ids, counts)},
        worst=[dict(pixel=pixels[i].tolist(), geom_id=int(ids[i]), nominal_first_depth_m=float(axial[i]),
                    captured_depth_m=float(observed[i]), residual_m=float(residual[i])) for i in worst],
        scalar_checks=scalar, scalar_checks_passed=checks_pass,
    )
    return ids, axial, summary


def geometry_separation(model, data, geom, origin, axes, box):
    index, kind = geom["id"], geom["type"]
    rotation = axes.T @ data.geom_xmat[index].reshape(3, 3)
    centre = axes.T @ (data.geom_xpos[index] - origin)
    if kind == mujoco.mjtGeom.mjGEOM_PLANE:
        normal = rotation[:, 2]
        return float((box.mean(axis=0) - centre) @ normal - np.abs(normal) @ ((box[1] - box[0]) / 2))
    if kind == mujoco.mjtGeom.mjGEOM_MESH:
        mesh = int(model.geom_dataid[index])
        first, count = int(model.mesh_vertadr[mesh]), int(model.mesh_vertnum[mesh])
        vertices = model.mesh_vert[first:first + count] @ rotation.T + centre
        lower, upper = vertices.min(axis=0), vertices.max(axis=0)
    else:
        try:
            half = np.asarray(enclosing_halfsize(kind, model.geom_size[index]), dtype=float)
        except ValueError:
            return None
        radius = np.abs(rotation) @ half
        lower, upper = centre - radius, centre + radius
    return float(np.maximum(box[0] - upper, lower - box[1]).max())


def audit_region(archive, output):
    started = time.perf_counter()
    xml, assets, capture, depth = read_baseline(archive)
    width, height = capture["width"], capture["height"]
    source = audit_free_space_source(xml, assets, CAMERAS, width=width, height=height,
                                     expected_configuration_sha256=capture["configuration_sha256"]).snapshot()
    model = mujoco.MjModel.from_xml_string(xml, assets)
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    camera = model.camera(capture["camera_name"]).id
    origin = data.cam_xpos[camera]
    axes = data.cam_xmat[camera].reshape(3, 3) * [1, 1, -1]
    focal = height / (2 * np.tan(np.deg2rad(model.cam_fovy[camera] / 2)))
    col0, row0, col1, row1 = RECTANGLE
    x, y = np.meshgrid(np.arange(col0, col1 + 1), np.arange(row0, row1 + 1))
    pixels = np.column_stack((x.ravel(), y.ravel()))
    slopes = (pixels - [(width - 1) / 2, (height - 1) / 2]) * [1 / focal, -1 / focal]
    observed = depth[y, x].ravel()
    clips = source["near_clip_m"], source["far_clip_m"]
    groups = np.asarray(source["default_render_geom_groups"], dtype=np.uint8)
    default_ids, default_depth, default = ray_report(model, data, origin, axes, slopes, observed, pixels, groups, clips)
    all_ids, all_depth, all_groups = ray_report(model, data, origin, axes, slopes, observed, pixels, None, clips)

    extent = np.abs(slopes).max(axis=0) * B_FAR_M
    prefix = np.array([[-extent[0], -extent[1], clips[0]], [extent[0], extent[1], B_FAR_M]])
    regions = {}
    for label, box in (("Q", Q), ("B", B), ("near_to_B_ray_rectangle_outer_box", prefix)):
        rows = []
        for geom in source["geoms"]:
            separation = geometry_separation(model, data, geom, origin, axes, box)
            status = "unsupported" if separation is None else (
                "disjoint_nominal" if separation > DIAGNOSTIC_GUARD_M else "outer_cover_overlap"
            )
            rows.append(dict(id=geom["id"], name=geom["name"], group=geom["group"],
                             render_group_enabled=geom["render_group_enabled"],
                             contact_candidate=geom["collision_candidate"],
                             separation_screen_m=separation, status=status))
        regions[label] = dict(box_m=box.tolist(), geoms=rows)
    np.savez_compressed(output / "diagnostic-ray-grid.npz", pixels=pixels, captured_depth_m=observed,
                        default_ids=default_ids, default_axial_m=default_depth,
                        unfiltered_group_ids=all_ids, unfiltered_group_axial_m=all_depth)
    return dict(
        complete=default["scalar_checks_passed"] and all_groups["scalar_checks_passed"],
        scope="archived_capture_and_nominal_simulator_truth_offline_only",
        positive_free_evidence=False, new_captures=0, physics_steps=0, live_exploration_attempts=0,
        archive_report_sha256=E36_REPORT_SHA256, revision=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True).strip(), mujoco_version=mujoco.__version__,
        configuration_sha256=capture["configuration_sha256"], footprint_pixels=len(observed),
        actual_depth_beyond_B_far=int((np.isfinite(observed) & (observed > B_FAR_M)).sum()),
        clipping_m=list(clips), regions=regions, default_group_rays=default,
        unfiltered_group_rays=all_groups, differing_geom_ids=int((default_ids != all_ids).sum()),
        ray_grid_sha256=hashlib.sha256((output / "diagnostic-ray-grid.npz").read_bytes()).hexdigest(),
        wall_s=time.perf_counter() - started, finished_utc=datetime.now(timezone.utc).isoformat(),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    error = None
    try:
        report = audit_region(args.archive.resolve(), args.output)
    except Exception as exc:
        report = dict(complete=False, positive_free_evidence=False, error=traceback.format_exc())
        error = exc
    (args.output / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(args.output / "report.json", flush=True)
    if error is not None:
        raise error
    return 0 if report["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
