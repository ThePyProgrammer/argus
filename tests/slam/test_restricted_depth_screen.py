"""Frozen diagnostic panel for a camera-local depth screen on the existing Go2 capture path."""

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

import cv2
import mujoco
import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from src.bridge.capture_session import OwnedCaptureSession
from src.bridge.gl_readback_audit import inspect_classic_gl
from src.slam.empirical_map_contract import assess_empirical_map_request
from src.slam.owned_slam_reference import OwnedSLAMReference
from src.slam.scene_rgbd_reference import CAMERAS, HEIGHT, WIDTH, SceneRGBDReference
from src.slam.stepped_empirical_policy import POLICY_ID, QUALIFICATIONS
from tests.slam.test_landmark_oblique_performance import cv_workers
from tests.slam.test_owned_rgb_reference_campaign import fixture
from tests.slam.test_stepped_owned_slam_campaign import CASES, nominal_biased_seed


FOOTPRINT = np.s_[566:874, 806:1114]
CUTOFF_M = .267
Q_MIN = np.array([-.030, -.030, .240])
Q_MAX = np.array([.030, .030, .260])
B_MIN = np.array([-.035, -.035, .235])
B_MAX = np.array([.035, .035, .265])
B_NEAR_M, B_FAR_M = .235, .265
CENTRE = (0, 0, .240, .002)
PANEL = (0, 0, .200, .030, .030, .005)

# Case name, fixture label, optional sphere (x, y, z, radius), and render group.
PROBES = (
    ('clear-baseline', 'clear', None, 2),
    ('clear-farther-return', 'clear', (0, 0, .300, .004), 2),
    ('occupied-centre', 'occupied', CENTRE, 2),
    ('occupied-lower-corner', 'occupied', (.029, -.029, .259, .002), 2),
    ('occupied-lateral-edge', 'occupied', (-.031, 0, .255, .002), 2),
    ('occupied-far-face', 'occupied', (0, 0, .262, .004), 2),
    ('occupied-upper-corner', 'occupied', (.029, .029, .240, .004), 2),
    ('occluded-empty', 'occluded', None, 2),
    ('occluded-occupied', 'occluded', CENTRE, 2),
    ('outside-small-feature', 'outside', (0, 0, .252, .000075), 2),
    ('outside-render-excluded', 'outside', (0, 0, .252, .004), 3),
)


def screen_depth(window):
    valid = np.isfinite(window) & (window > 0)
    short = valid & (window <= CUTOFF_M)
    status = 'invalid_returns'
    if window.size and valid.all():
        status = 'short_returns' if short.any() else 'long_returns'
    return dict(status=status, pixels=int(window.size), invalid=int(window.size - valid.sum()),
                short=int(short.sum()), min_positive_m=float(window[valid].min()) if valid.any() else None)


@pytest.mark.parametrize('value, status', [
    (np.nan, 'invalid_returns'), (np.inf, 'invalid_returns'),
    (0, 'invalid_returns'), (-1, 'invalid_returns'),
    (CUTOFF_M, 'short_returns'), (.268, 'long_returns'),
])
def test_depth_screen_cutoff_and_invalid_returns(value, status):
    assert screen_depth(np.array([[value, .300]], dtype=np.float32))['status'] == status


def camera_geometry(xml, assets):
    model = mujoco.MjModel.from_xml_string(xml, assets)
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    camera = model.camera('robot_a_cam').id
    return (data.cam_xpos[camera].copy(), data.cam_xmat[camera].reshape(3, 3).copy(),
            float(model.cam_fovy[camera]), float(model.vis.map.znear * model.stat.extent),
            float(model.vis.map.zfar * model.stat.extent))


def probe_xml(baseline, geometry, sphere, group, occluded):
    if sphere is None and not occluded:
        return baseline
    origin, rotation, *_ = geometry
    root = ET.fromstring(baseline)
    world = root.find('worldbody')
    ET.SubElement(root.find('asset'), 'material', name='depth_screen_material',
                  rgba='1 0 0 1', emission='1', reflectance='0', specular='0', shininess='0')

    def world_position(centre):
        x, y, z = centre
        return ' '.join(map(str, origin + rotation @ [x, y, -z]))

    if sphere is not None:
        ET.SubElement(world, 'geom', name='depth_screen_sphere', type='sphere',
                      group=str(group), size=str(sphere[3]), pos=world_position(sphere[:3]),
                      contype='1', conaffinity='1', material='depth_screen_material')
    if occluded:
        quaternion = Rotation.from_matrix(rotation).as_quat()[[3, 0, 1, 2]]
        ET.SubElement(world, 'geom', name='depth_screen_panel', type='box', group='2',
                      size=' '.join(map(str, PANEL[3:])), pos=world_position(PANEL[:3]),
                      quat=' '.join(map(str, quaternion)), material='depth_screen_material')
    return ET.tostring(root, encoding='unicode')


def score_visible_sphere(sphere, focal, capture_depth, baseline_depth):
    centre = np.array(sphere[:3])
    radius = sphere[3]
    cx, cy = (WIDTH - 1) / 2, (HEIGHT - 1) / 2
    col = math.floor(cx + focal * centre[0] / centre[2] + .5)
    row = math.floor(cy - focal * centre[1] / centre[2] + .5)
    # Closest point on the nominated unit ray and the front chord endpoint.
    ray = np.array([(col - cx) / focal, (cy - row) / focal, 1.0])
    ray /= np.linalg.norm(ray)
    projection = float(centre @ ray)
    perpendicular = centre - projection * ray
    assert projection > 0 and np.linalg.norm(perpendicular) < radius
    assert 566 <= row <= 873 and 806 <= col <= 1113
    half_chord = math.sqrt(radius**2 - float(perpendicular @ perpendicular))
    expected = float((projection - half_chord) * ray[2])
    observed = float(capture_depth[row, col])
    before = float(baseline_depth[row, col])
    if not (math.isfinite(observed) and math.isfinite(before)):
        return dict(pixel=[col, row], nominal_front_m=expected, valid=False)
    return dict(pixel=[col, row], nominal_front_m=expected, observed_m=observed,
                residual_m=observed - expected, baseline_reduction_m=before - observed, valid=True)


def check_map_preflight(source, xml, assets, capture, position, yaw):
    reference = SceneRGBDReference(source, xml, assets, CAMERAS, world_frame_id='connected-left-authored-v1')
    tracker = OwnedSLAMReference(reference, initial_pose=nominal_biased_seed(position, yaw),
                                empirical_policy=POLICY_ID)
    packet = tracker.process_capture(capture).empirical
    identity = None if packet is None else packet.identity
    kwargs = dict(expected_identity=identity, now_s=source.simulation_time())
    sensing = assess_empirical_map_request(packet, operation='free_sensing_volume', **kwargs)
    collision = assess_empirical_map_request(packet, operation='free_collision_volume',
                                             representation='collision', **kwargs)
    return packet, sensing.snapshot(), collision.snapshot()


@pytest.mark.timeout(240)
def test_frozen_restricted_go2_depth_screen():
    path = os.environ.get('ARGUS_RESTRICTED_DEPTH_ARTIFACTS')
    if not path:
        pytest.skip('Set ARGUS_RESTRICTED_DEPTH_ARTIFACTS to a fresh directory for the actual-camera panel')
    folder = Path(path).resolve()
    folder.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    report = dict(revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                  mujoco=mujoco.__version__, opencv=cv2.__version__, numpy=np.__version__,
                  physics_steps=0, live_exploration_attempts=0, cutoff_m=CUTOFF_M,
                  positive_free_evidence=False, complete=False, cases={})

    def save():
        (folder / 'report.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')

    save()
    _, _, position, yaw = CASES[0]
    baseline_xml, assets, _ = fixture(position, yaw)
    for name, raw in assets.items():
        target = (folder / 'assets' / name).resolve()
        assert target.is_relative_to(folder / 'assets')
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    baseline_geometry = camera_geometry(baseline_xml, assets)
    focal = HEIGHT / (2 * math.tan(math.radians(baseline_geometry[2] / 2)))
    baseline_depth = occluded_depth = None
    with cv_workers(16):
        for name, label, sphere, group in PROBES:
            case_started = time.perf_counter()
            checks = {}
            row = dict(fixture_label=label, sphere=sphere, group=group, checks=checks)
            report['cases'][name] = row
            try:
                xml = probe_xml(baseline_xml, baseline_geometry, sphere, group, label == 'occluded')
                (folder / f'{name}.xml').write_bytes(xml.encode('utf-8'))
                geometry = camera_geometry(xml, assets)
                checks['same_pose_intrinsics_and_clips'] = all(
                    np.array_equal(actual, expected) for actual, expected in zip(geometry, baseline_geometry)
                ) and geometry[2] == 70 and 0 < geometry[3] < B_NEAR_M < B_FAR_M < geometry[4]
                with OwnedCaptureSession(xml, CAMERAS, assets=assets, width=WIDTH, height=HEIGHT) as source:
                    capture = source.capture('A')
                    depth = capture.depth
                    np.savez_compressed(folder / f'{name}.npz', rgb=capture.rgb, depth=depth)
                    row['capture'] = capture.snapshot()
                    checks['initial_capture'] = (capture.simulation_time_s == 0 and capture.sequence == 1
                                                 and capture.epoch == 0)
                    checks['depth_shape'] = depth.shape == (HEIGHT, WIDTH)
                    if name == 'clear-baseline':
                        baseline_depth = depth
                        report['renderer'] = inspect_classic_gl(source._renderers['A']).snapshot()
                    row['screen'] = screen_depth(depth[FOOTPRINT])
                    row['same_depth_as_clear_baseline'] = depth.tobytes() == baseline_depth.tobytes()
                    packet, row['free'], row['collision'] = check_map_preflight(
                        source, xml, assets, capture, position, yaw,
                    )
                    row['surface_status'] = None if packet is None else packet.status
                    checks['requests_refused'] = row['free']['status'] == row['collision']['status'] == 'refused'
                    qualified = source.configuration_sha256 in dict(QUALIFICATIONS)
                    checks['configuration_scope'] = qualified == (name == 'clear-baseline')
                    checks['surface_policy_scope'] = packet is not None and (
                        packet.status == 'experimental_support' if qualified else
                        packet.status != 'experimental_support' and not packet._points_bytes
                        and packet.translation_allowance_m is None and packet.attitude_allowance_rad is None
                        and packet.surface_support_allowance_m is None
                    )
                if label == 'clear':
                    checks['clear_screen'] = row['screen']['status'] == 'long_returns'
                if label in ('occupied', 'occluded'):
                    checks['obstruction_screen'] = row['screen']['status'] == 'short_returns'
                if sphere is not None:
                    centre = np.array(sphere[:3])
                    touches_query = np.linalg.norm(centre - np.clip(centre, Q_MIN, Q_MAX)) <= sphere[3]
                    checks['authored_query_geometry'] = bool(touches_query) == (label != 'clear')
                    if label == 'occupied':
                        checks['in_class_witness'] = bool(np.all((centre >= B_MIN) & (centre <= B_MAX))) and (
                            .002 <= sphere[3] <= .004 and group == 2 and sphere[2] - sphere[3] > geometry[3]
                        )
                    if label in ('clear', 'occupied'):
                        score = score_visible_sphere(sphere, focal, depth, baseline_depth)
                        row['analytic_ray'] = score
                        checks['visible_sphere_depth'] = (score['valid'] and abs(score['residual_m']) <= .002
                                                          and score['baseline_reduction_m'] >= .010)
                if label == 'occluded':
                    checks['panel_in_front_of_query'] = PANEL[2] + PANEL[5] < float(Q_MIN[2])
                    if name == 'occluded-empty':
                        occluded_depth = depth[FOOTPRINT].tobytes()
                    else:
                        checks['occluded_pair_same_depth'] = depth[FOOTPRINT].tobytes() == occluded_depth
            except Exception:
                row['error'] = traceback.format_exc()
            row['wall_s'] = time.perf_counter() - case_started
            save()

    identities = {row.get('capture', {}).get('configuration_sha256') for row in report['cases'].values()}
    report['distinct_configurations'] = len(identities) == len(PROBES) and None not in identities
    report['complete'] = report['distinct_configurations'] and all(
        row['checks'] and all(row['checks'].values()) and 'error' not in row for row in report['cases'].values()
    )
    report['elapsed_wall_s'] = time.perf_counter() - started
    report['finished_utc'] = datetime.now(timezone.utc).isoformat()
    report['artifact_sha256'] = {
        item.relative_to(folder).as_posix(): hashlib.sha256(item.read_bytes()).hexdigest()
        for item in sorted(folder.rglob('*')) if item.is_file() and item.name != 'report.json'
    }
    save()
    assert report['complete'], f'Preserve the frozen diagnostic outcome in {folder}'
