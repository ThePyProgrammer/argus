"""Stationary E36 sphere probes of a conditional Go2 sampling premise."""

from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import time
import traceback
import xml.etree.ElementTree as ET

import mujoco
import numpy as np
import pytest

from src.bridge.capture_session import OwnedCaptureSession
from src.bridge.gl_readback_audit import inspect_classic_gl
from src.slam.empirical_map_contract import assess_empirical_map_request
from src.slam.owned_slam_reference import OwnedSLAMReference
from src.slam.scene_rgbd_reference import CAMERAS, HEIGHT, WIDTH, SceneRGBDReference
from src.slam.stepped_empirical_policy import POLICY_ID, QUALIFICATIONS
from tests.slam.test_landmark_oblique_performance import cv_workers
from tests.slam.test_owned_rgb_reference_campaign import fixture
from tests.slam.test_stepped_owned_slam_campaign import CASES, nominal_biased_seed


CENTRE_Z_M = .252
B_HALF_WIDTH_M = .035
B_NEAR_M, B_FAR_M = .235, .265
RADII_M = {"subpixel_sphere": .000075, "visible_sphere": .000250}
DEPTH_TOLERANCE_M = .000010


def sphere_probe_xml(xml, centre_world, radius):
    root = ET.fromstring(xml)
    ET.SubElement(root.find("asset"), "material", name="region_probe_material", rgba="1 0 0 1",
                  emission="1", reflectance="0", specular="0", shininess="0")
    ET.SubElement(root.find("worldbody"), "geom", name="region_probe", type="sphere",
                  group="2", size=str(radius), pos=" ".join(map(str, centre_world)),
                  contype="1", conaffinity="1", material="region_probe_material")
    return ET.tostring(root, encoding="unicode")


@pytest.mark.timeout(120)
def test_frozen_go2_region_sampling_premises():
    artifact_path = os.environ.get("ARGUS_FREE_REGION_ARTIFACTS")
    if not artifact_path:
        pytest.skip("Set ARGUS_FREE_REGION_ARTIFACTS to a fresh directory for this actual-camera diagnostic")
    folder = Path(artifact_path).resolve()
    folder.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    report = {
        "revision": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "physics_steps": 0, "live_exploration_attempts": 0,
        "positive_free_evidence": False, "complete": False, "cases": {},
    }

    def save_report():
        (folder / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n",
                                            encoding="utf-8")

    save_report()
    _, _, position, yaw = CASES[0]
    baseline_xml, assets, _ = fixture(position, yaw)
    asset_root = (folder / "assets").resolve()
    for name, raw in assets.items():
        target = (asset_root / name).resolve()
        assert target.is_relative_to(asset_root)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)

    # This separate model is only for probe placement. It supplies no pose to the tracker.
    model = mujoco.MjModel.from_xml_string(baseline_xml, assets)
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    camera = model.camera("robot_a_cam").id
    centre_world = data.cam_xpos[camera] - CENTRE_Z_M * data.cam_xmat[camera].reshape(3, 3)[:, 2]
    focal = HEIGHT / (2 * math.tan(math.radians(35)))
    pixel_x, pixel_y = (WIDTH - 1) / 2, (HEIGHT - 1) / 2
    projected_half_width = focal * B_HALF_WIDTH_M / B_NEAR_M
    col0 = math.ceil(pixel_x - projected_half_width - .5)
    col1 = math.floor(pixel_x + projected_half_width + .5)
    row0 = math.ceil(pixel_y - projected_half_width - .5)
    row1 = math.floor(pixel_y + projected_half_width + .5)
    middle = np.s_[HEIGHT // 2 - 1:HEIGHT // 2 + 1, WIDTH // 2 - 1:WIDTH // 2 + 1]
    ray_lateral_slope = math.sqrt(2) / (2 * focal)
    near_clip_m = model.vis.map.znear * model.stat.extent
    far_clip_m = model.vis.map.zfar * model.stat.extent
    report.update(
        nominal_focal_px=focal, rectangle_inclusive_indices=[col0, row0, col1, row1],
        near_clip_m=near_clip_m, far_clip_m=far_clip_m,
        nominal_coverage_radius_m=B_FAR_M * ray_lateral_slope,
        nearest_ray_distance_at_sphere_plane_m=CENTRE_Z_M * ray_lateral_slope,
        sphere_centre_world_m=centre_world.tolist(),
    )

    baseline = None
    with cv_workers(16):
        for case in ("baseline", *RADII_M):
            case_started = time.perf_counter()
            radius = RADII_M.get(case)
            row = {"sphere_radius_m": radius, "checks": {}}
            checks = row["checks"]
            report["cases"][case] = row
            try:
                xml = baseline_xml if radius is None else sphere_probe_xml(baseline_xml, centre_world, radius)
                (folder / f"{case}.xml").write_text(xml, encoding="utf-8")
                with OwnedCaptureSession(xml, CAMERAS, assets=assets, width=WIDTH, height=HEIGHT) as source:
                    capture = source.capture("A")
                    np.savez_compressed(folder / f"{case}.npz", rgb=capture.rgb, depth=capture.depth)
                    row["capture"] = capture.snapshot()
                    row["renderer"] = inspect_classic_gl(source._renderers["A"]).snapshot()
                    reference = SceneRGBDReference(source, xml, assets, CAMERAS,
                                                  world_frame_id="connected-left-authored-v1")
                    tracker = OwnedSLAMReference(reference, initial_pose=nominal_biased_seed(position, yaw),
                                                 empirical_policy=POLICY_ID)
                    packet = tracker.process_capture(capture).empirical
                    row["empirical"] = None if packet is None else packet.snapshot()
                    identity = None if packet is None else packet.identity
                    free = assess_empirical_map_request(packet, expected_identity=identity,
                                                        now_s=source.simulation_time(),
                                                        operation="free_sensing_volume")
                    collision = assess_empirical_map_request(packet, expected_identity=identity,
                                                             now_s=source.simulation_time(),
                                                             operation="free_collision_volume",
                                                             representation="collision")
                    row.update(free=free.snapshot(), collision=collision.snapshot())
                    checks["free_and_collision_refused"] = free.status == collision.status == "refused"
                    checks["at_initial_time"] = source.simulation_time() == 0
                    checks["depth_dims"] = capture.depth.shape == (HEIGHT, WIDTH)
                    if radius is None:
                        baseline = capture
                        checks["baseline_identity"] = source.configuration_sha256 in dict(QUALIFICATIONS)
                        checks["rectangle_in_view"] = 0 <= col0 <= col1 < WIDTH and 0 <= row0 <= row1 < HEIGHT
                        checks["B_inside_nominal_clips"] = 0 < near_clip_m < B_NEAR_M < B_FAR_M < far_clip_m
                        window = capture.depth[row0:row1 + 1, col0:col1 + 1]
                        valid = np.isfinite(window) & (window > 0)
                        long_returns = np.isfinite(window) & (window > B_FAR_M)
                        row.update(rectangle_pixels=int(window.size), beyond_B_far=int(long_returns.sum()),
                                   min_positive_depth_m=float(window[valid].min()) if valid.any() else None,
                                   nominal_depth_screen_met=bool(window.size and long_returns.all()))
                    else:
                        checks["unqualified_configuration"] = source.configuration_sha256 not in dict(QUALIFICATIONS)
                        checks["no_empirical_support"] = (
                            packet is not None and packet.status != "experimental_support"
                            and not packet._points_bytes
                            and packet.translation_allowance_m is None and packet.attitude_allowance_rad is None
                            and packet.surface_support_allowance_m is None
                        )
                        assert baseline is not None, "Baseline capture is required for pixel comparison"
                        changed = capture.depth != baseline.depth
                        row.update(depth_changed_pixels=int(changed.sum()),
                                   rgb_changed_pixels=int(np.any(capture.rgb != baseline.rgb, axis=2).sum()),
                                   central_four_depth_m=capture.depth[middle].tolist())
                        # Intersect p(z) = z * (±.5/f, ±.5/f, 1) with the authored sphere.
                        squared_slope = ray_lateral_slope**2
                        discriminant = radius**2 - squared_slope * (CENTRE_Z_M**2 - radius**2)
                        row["ideal_discriminant_m2"] = discriminant
                        if case == "subpixel_sphere":
                            checks["ideal_miss"] = discriminant < 0
                            checks["depth_bytes_equal"] = capture.depth.tobytes() == baseline.depth.tobytes()
                        else:
                            checks["ideal_hit"] = discriminant > 0
                            expected = (CENTRE_Z_M - math.sqrt(discriminant)) / (1 + squared_slope)
                            row["ideal_front_depth_m"] = expected
                            checks["exactly_four_expected_pixels"] = int(changed.sum()) == 4 and bool(changed[middle].all())
                            checks["depth_within_10_um"] = bool(
                                np.all(np.abs(capture.depth[middle].astype(float) - expected) <= DEPTH_TOLERANCE_M)
                            )
            except Exception:
                row["error"] = traceback.format_exc()
            row["wall_s"] = time.perf_counter() - case_started
            save_report()

    identities = {row.get("capture", {}).get("configuration_sha256") for row in report["cases"].values()}
    report["distinct_capture_configurations"] = len(identities) == 3 and None not in identities
    report["complete"] = report["distinct_capture_configurations"] and all(
        row["checks"] and all(row["checks"].values()) and "error" not in row
        for row in report["cases"].values()
    )
    report["elapsed_wall_s"] = time.perf_counter() - started
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    report["artifact_sha256"] = {
        item.relative_to(folder).as_posix(): hashlib.sha256(item.read_bytes()).hexdigest()
        for item in sorted(folder.rglob("*")) if item.is_file() and item.name != "report.json"
    }
    save_report()
    assert report["complete"], f"Preserve the frozen diagnostic outcome in {folder}"
