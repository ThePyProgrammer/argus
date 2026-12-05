"""Owned classic-renderer pairs for one fixed second viewpoint and two blind controls."""

from datetime import datetime, timezone
from hashlib import sha256
from itertools import product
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
from scipy.spatial.transform import Rotation

from src.bridge.capture_session import OwnedCaptureSession
from src.slam.empirical_map_contract import assess_empirical_map_request
from src.slam.scene_rgbd_reference import CAMERAS, HEIGHT, WIDTH, SceneRGBDReference
from src.slam.stepped_empirical_policy import QUALIFICATIONS
from tests.slam.test_categorical_map_camera_replay import ARCHIVE_DIGEST
from tests.slam.test_restricted_depth_screen import B_MIN, B_MAX, CENTRE


CAMERA_NAMES = {'A': CAMERAS['A'][1], 'S': 'second_depth_diagnostic'}
REGISTRY = {**CAMERAS, 'S': ('static_diagnostic', CAMERA_NAMES['S'])}
PAIRS = (
    ('single-occluder', 'occluded-empty', 'occluded-occupied', False),
    ('double-occluder', 'occluded-empty', 'occluded-occupied', True),
    ('excluded-geometry', 'clear-baseline', 'outside-render-excluded', False),
)
PANEL_NAME = 'depth_screen_panel'
SECOND_PANEL_NAME = 'second_view_panel'
SPHERE_NAME = 'depth_screen_sphere'
BIT_MASK = np.array([1, 1, 1, 0, 0, 0], dtype=np.uint8)
PRINCIPAL = np.array([(WIDTH - 1) / 2, (HEIGHT - 1) / 2])


def authored_xml(baseline_xml, origin, rotation, double_occluder):
    position = origin + .600 * rotation[:, 0]
    target = origin - .250 * rotation[:, 2]
    forward = target - position
    forward /= np.linalg.norm(forward)
    up = rotation[:, 1]
    right = np.cross(forward, up)
    secondary = np.column_stack((right, up, -forward))
    root = ET.fromstring(baseline_xml)
    world = root.find('worldbody')
    ET.SubElement(world, 'camera', name=CAMERA_NAMES['S'], mode='fixed', fovy='70',
                  pos=' '.join(map(str, position)), xyaxes=' '.join(map(str, np.r_[right, up])))
    if double_occluder:
        panel_position = position + .200 * forward
        panel_quaternion = Rotation.from_matrix(secondary).as_quat()[[3, 0, 1, 2]]
        ET.SubElement(world, 'geom', name=SECOND_PANEL_NAME, type='box', group='2',
                      size='.030 .030 .005', pos=' '.join(map(str, panel_position)),
                      quat=' '.join(map(str, panel_quaternion)), material='depth_screen_material')
    return ET.tostring(root, encoding='unicode')


def camera_frame(model, data, name):
    camera = model.camera(name).id
    return data.cam_xpos[camera].copy(), data.cam_xmat[camera].reshape(3, 3).copy(), float(model.cam_fovy[camera])


def clip_distances(model):
    return [float(model.stat.extent * getattr(model.vis.map, name)) for name in ('znear', 'zfar')]


def project_pixels(world, origin, rotation, focal):
    camera = (world - origin) @ rotation
    axial = -camera[..., 2]
    if np.any(axial <= 0):
        raise ValueError('Projection behind camera')
    return PRINCIPAL + focal * camera[..., :2] * [1, -1] / axial[..., None], axial


def nominal_ray(model, data, origin, rotation, focal, pixel, mask):
    x, y = (pixel - PRINCIPAL) / focal
    direction = rotation @ [x, -y, -1.]
    direction /= np.linalg.norm(direction)
    identifier = np.full(1, -1, dtype=np.int32)
    travel = mujoco.mj_ray(model, data, origin, direction, mask, 1, -1, identifier)
    if travel < 0:
        return dict(geom=None, axial_m=None)
    name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, int(identifier[0]))
    return dict(geom=name, axial_m=float(-travel * (direction @ rotation[:, 2])))


def score_view(model, data, tag, depth, world_box, target_world):
    origin, rotation, fovy = camera_frame(model, data, CAMERA_NAMES[tag])
    focal = HEIGHT / (2 * math.tan(math.radians(fovy / 2)))
    box_pixels, axial = project_pixels(world_box, origin, rotation, focal)
    col0, row0 = np.ceil(box_pixels.min(axis=0) - .5).astype(int).tolist()
    col1, row1 = np.floor(box_pixels.max(axis=0) + .5).astype(int).tolist()
    assert 0 <= col0 <= col1 < WIDTH and 0 <= row0 <= row1 < HEIGHT
    cutoff = float(axial.max()) + .002
    patch = depth[row0:row1+1, col0:col1+1]
    finite = np.isfinite(patch) & (patch > 0)
    short = int(np.count_nonzero(finite & (patch.astype(np.float64) <= cutoff)))
    selected, _ = project_pixels(target_world, origin, rotation, focal)
    pixel = np.floor(selected + .5).astype(int)
    col, row = pixel.tolist()
    assert col0 <= col <= col1 and row0 <= row <= row1
    default = nominal_ray(model, data, origin, rotation, focal, pixel, BIT_MASK)
    unfiltered = nominal_ray(model, data, origin, rotation, focal, pixel, None)
    observed = float(depth[row, col]) if finite.all() else None
    residual = None if observed is None or default['axial_m'] is None else observed - default['axial_m']
    return dict(bounds=[col0, row0, col1, row1], cutoff_m=cutoff, pixels=int(patch.size),
                invalid=int(patch.size - finite.sum()), short=short,
                min_positive_m=float(patch[finite].min()) if finite.any() else None,
                long_returns=bool(finite.all() and short == 0), nominated_pixel=[col, row],
                nominated_depth_m=observed, nominal_default=default, nominal_unfiltered=unfiltered,
                nominated_residual_m=residual, footprint_sha256=sha256(patch.tobytes()).hexdigest())


def check_nominated_hits(pair, occupied, scored):
    if pair == 'excluded-geometry':
        return not occupied or all(view['nominal_default']['geom'] != SPHERE_NAME
                                   and view['nominal_unfiltered']['geom'] == SPHERE_NAME
                                   for view in scored.values())
    expected = {'A': PANEL_NAME}
    if pair == 'double-occluder':
        expected['S'] = SECOND_PANEL_NAME
    elif occupied:
        expected['S'] = SPHERE_NAME
    return all(scored[tag]['nominal_default']['geom'] == geom
               and scored[tag]['nominated_residual_m'] is not None
               and abs(scored[tag]['nominated_residual_m']) <= .002 for tag, geom in expected.items())


def check_pair(pair, clear, occupied):
    if not clear or not occupied:
        return {'complete_pair': False}
    view_a, view_s = (clear[tag] for tag in ('A', 'S'))
    other_a, other_s = (occupied[tag] for tag in ('A', 'S'))
    a_same = view_a['footprint_sha256'] == other_a['footprint_sha256']
    s_same = view_s['footprint_sha256'] == other_s['footprint_sha256']
    a_long = (view_a['long_returns'], other_a['long_returns'])
    s_long = (view_s['long_returns'], other_s['long_returns'])
    if pair == 'single-occluder':
        return {'A_ambiguous_short': a_same and a_long == (False, False),
                'S_distinguishes': not s_same and s_long == (True, False)}
    if pair == 'double-occluder':
        return {'A_ambiguous_short': a_same and a_long == (False, False),
                'S_ambiguous_short': s_same and s_long == (False, False)}
    return {'identical_whole_depth_both_views': all(
                clear[tag]['depth_digest'] == occupied[tag]['depth_digest'] for tag in ('A', 'S')),
            'both_views_long': a_long == s_long == (True, True)}


@pytest.mark.timeout(180)
def test_second_depth_view_on_fixed_go2_pairs():
    archive_path = os.environ.get('ARGUS_SECOND_DEPTH_ARCHIVE')
    output_path = os.environ.get('ARGUS_SECOND_DEPTH_ARTIFACTS')
    if not archive_path or not output_path:
        pytest.skip('Set ARGUS_SECOND_DEPTH_ARCHIVE and a fresh ARGUS_SECOND_DEPTH_ARTIFACTS path')
    archive, output = Path(archive_path).resolve(), Path(output_path).resolve()
    output.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    report = dict(revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                  mujoco=mujoco.__version__, numpy=np.__version__, cases={}, pairs={},
                  physics_steps=0, live_exploration_attempts=0, complete=False)

    def save():
        (output / 'report.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')

    save()
    source_report = (archive / 'report.json').read_bytes()
    assert sha256(source_report).hexdigest() == ARCHIVE_DIGEST
    original = json.loads(source_report)
    hashes = original['artifact_sha256']
    assert original['complete'] and len(hashes) == 42
    for name, digest in hashes.items():
        assert sha256((archive / name).read_bytes()).hexdigest() == digest, name
    report.update(source_report_sha256=ARCHIVE_DIGEST, source_artifacts_verified=len(hashes))
    assets = {name.removeprefix('assets/'): (archive / name).read_bytes()
              for name in hashes if name.startswith('assets/')}
    baseline_xml = (archive / 'clear-baseline.xml').read_text(encoding='utf-8')
    baseline = mujoco.MjModel.from_xml_string(baseline_xml, assets)
    baseline_data = mujoco.MjData(baseline)
    mujoco.mj_forward(baseline, baseline_data)
    origin, rotation, _ = camera_frame(baseline, baseline_data, CAMERA_NAMES['A'])
    report['clip_distances_m'] = clip_distances(baseline)
    corners = np.array(list(product(*zip(B_MIN, B_MAX)))) * [1, 1, -1]
    world_box = origin + corners @ rotation.T

    for pair, empty_name, occupied_name, double in PAIRS:
        for occupied, source_name in ((False, empty_name), (True, occupied_name)):
            started_case = time.perf_counter()
            case = f'{pair}-{"occupied" if occupied else "empty"}'
            row = dict(source_archive_case=source_name, checks={}, views={})
            checks = row['checks']
            report['cases'][case] = row
            save()
            try:
                xml = authored_xml((archive / f'{source_name}.xml').read_text(encoding='utf-8'),
                                   origin, rotation, double)
                (output / f'{case}.xml').write_bytes(xml.encode('utf-8'))
                model = mujoco.MjModel.from_xml_string(xml, assets)
                data = mujoco.MjData(model)
                mujoco.mj_forward(model, data)
                a_position, a_rotation, fovy = camera_frame(model, data, CAMERA_NAMES['A'])
                s_position, _, s_fovy = camera_frame(model, data, CAMERA_NAMES['S'])
                checks['camera_geometry'] = (np.array_equal(a_position, origin) and np.array_equal(a_rotation, rotation)
                                              and fovy == s_fovy == 70
                                              and clip_distances(model) == report['clip_distances_m']
                                              and abs(float(np.linalg.norm(s_position - origin)) - .600) < 1e-12)
                if double:
                    panel = model.geom(SECOND_PANEL_NAME).id
                    panel_rotation = data.geom_xmat[panel].reshape(3, 3)
                    extent_x = np.abs(rotation[:, 0] @ panel_rotation) @ model.geom_size[panel, :3]
                    local_x = (data.geom_xpos[panel] - origin) @ rotation[:, 0]
                    checks['second_box_disjoint_from_Q'] = bool(local_x - extent_x > .030)
                target_depth = .252 if pair == 'excluded-geometry' else CENTRE[2]
                target = origin - target_depth * rotation[:, 2]
                with OwnedCaptureSession(xml, REGISTRY, assets=assets, width=WIDTH, height=HEIGHT) as source:
                    for sequence, tag in enumerate(('A', 'S'), start=1):
                        capture = source.capture(tag)
                        np.savez_compressed(output / f'{case}-{tag}.npz', rgb=capture.rgb, depth=capture.depth)
                        entry = capture.snapshot()
                        entry.update(score_view(model, data, tag, capture.depth, world_box, target))
                        row['views'][tag] = entry
                        checks[f'{tag}_binding'] = (capture.sequence == sequence and capture.epoch == 0
                                                      and capture.simulation_time_s == 0)
                        checks[f'{tag}_valid_samples'] = entry['invalid'] == 0
                        if tag == 'A' and not double:
                            old = original['cases'][source_name]['capture']
                            checks['A_matches_archived_depth'] = capture.depth_digest == old['depth_digest']
                            row['A_matches_archived_rgb'] = capture.rgb_digest == old['rgb_digest']
                        save()
                    checks['configuration_unqualified'] = source.configuration_sha256 not in dict(QUALIFICATIONS)
                    bound_a, bound_s = (row['views'][tag] for tag in ('A', 'S'))
                    checks['same_source_session'] = all(
                        bound_a[field] == bound_s[field]
                        for field in ('source_id', 'lifecycle_id', 'clock_id', 'configuration_sha256')
                    ) and bound_a['capture_id'] != bound_s['capture_id']
                    try:
                        SceneRGBDReference(source, xml, assets, REGISTRY, world_frame_id='connected-left-authored-v1')
                    except ValueError as error:
                        row['registry_refusal'] = str(error)
                    checks['registry_refused'] = (
                        row.get('registry_refusal') == 'Explicit scene bytes, registry and world identity required'
                    )
                    for operation, representation in (('free_sensing_volume', 'sensing'),
                                                      ('free_collision_volume', 'collision')):
                        preflight = assess_empirical_map_request(
                            None, operation=operation, representation=representation,
                            expected_identity=None, now_s=source.simulation_time(),
                        )
                        row[operation] = preflight.snapshot()
                        checks[operation] = preflight.status == 'refused'
                checks['nominated_nominal_hits'] = check_nominated_hits(pair, occupied, row['views'])
            except Exception:
                row['error'] = traceback.format_exc()
            row['wall_s'] = time.perf_counter() - started_case
            save()
        clear = report['cases'][f'{pair}-empty']['views']
        blocked = report['cases'][f'{pair}-occupied']['views']
        report['pairs'][pair] = check_pair(pair, clear if len(clear) == 2 else None,
                                          blocked if len(blocked) == 2 else None)
        save()

    ids = {entry['configuration_sha256']
           for row in report['cases'].values() for entry in row['views'].values()}
    report['distinct_configurations'] = len(ids) == 6
    report['complete'] = (report['distinct_configurations']
                          and all('error' not in row and all(row['checks'].values())
                                  for row in report['cases'].values())
                          and all(all(pair.values()) for pair in report['pairs'].values()))
    report['elapsed_wall_s'] = time.perf_counter() - started
    report['finished_utc'] = datetime.now(timezone.utc).isoformat()
    report['artifact_sha256'] = {item.name: sha256(item.read_bytes()).hexdigest()
                                 for item in sorted(output.iterdir()) if item.name != 'report.json'}
    save()
    assert report['complete'], f'Preserve remaining failed checks in {output}'
