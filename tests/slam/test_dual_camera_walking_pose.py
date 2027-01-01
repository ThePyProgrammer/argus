"""Fixed-actuator two-Go2 RGB pose and RGB-D landmark consistency campaign.

No exploration loop, truth-derived control, or operational navigation permit.
Diagnostic world poses are read only in a separate replay after camera results.
"""

import copy
from datetime import datetime, timezone
import hashlib
from itertools import combinations
import json
import math
import os
from pathlib import Path
import subprocess
import time
import xml.etree.ElementTree as ET

import cv2
import mujoco
import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from src.bridge.capture_session import CaptureBindingError, OwnedCaptureSession
from src.bridge.platforms.go2 import Go2Platform
from src.bridge.scene_builder import build_multi_robot_scene
from src.bridge.sensor_types import STANDING_QPOS
from src.exploration.evaluation.scenarios import load_scenario
from src.locomotion.gait_controller import TrotGaitController
from src.slam.owned_rgb_reference import OwnedRGBReference
from src.slam.owned_slam_reference import nominal_camera_mount
from tests.bridge.test_capture_writer_trace import append, root_digest
from tests.slam.test_landmark_oblique_performance import cv_workers
from tests.slam.test_owned_rgb_reference_campaign import CAMERAS, CENTRES, K


CRITERIA_REVISIONS = {(None, 120): 'dedcf5f38091eaf7db34a5d733fb8cc1240b06ea',
                      ('standing', 120): '55c9277507aa35a762ef4e5d663b66602fa3e21b',
                      ('standing', 160): 'ee63a15c4c0dfa202f06039ae4f08872afae2bc0'}
CONTROL_SHA256 = '04235427d25cf512a7e90ddd747264e2fd171f392a945f72f985eb2dfd960b6d'
REDUNDANT_CRITERIA_REVISION = 'c2f5babe4e6a6f417dc6d97bf24f0c8ec8b8c16e'
STANDING_STEPS = 250
VELOCITIES = {'A': (.45, 0., 0.), 'B': (.35, 0., .12)}
LIMITS = dict(camera_m=.002, attitude_rad=.0005, body_m=.00225,
              separation_m=.0045, depth_m=.010, motion_m=.15)


def fixture(*, missing_markers=(), initial_keyframe='standing', redundant=False):
    scene = load_scenario('cluttered_room')
    starts = scene.sample(108).spawn_poses
    positions = {value.robot_id: (value.x, value.y, value.z) for value in starts}
    xml, assets = build_multi_robot_scene(Go2Platform(), positions)
    root, environment = ET.fromstring(xml), ET.fromstring(scene.mjcf_xml)
    world = root.find('worldbody')
    for child in list(world):
        if child.tag != 'body':
            world.remove(child)
    defaults = environment.find('default/geom').attrib
    for child in environment.find('worldbody'):
        item = copy.deepcopy(child)
        if item.tag == 'geom':
            item.attrib = {**defaults, **item.attrib}
        world.append(item)
    for tag in ('option', 'statistic', 'visual'):
        previous = root.find(tag)
        if previous is not None:
            root.remove(previous)
        root.append(copy.deepcopy(environment.find(tag)))
    visual = root.find('visual')
    ET.SubElement(visual, 'global', offwidth='1920', offheight='1440')
    ET.SubElement(visual, 'quality', numslices='112', numstacks='64', numquads='4',
                  offsamples='4', shadowsize='0')
    asset = root.find('asset')
    ET.SubElement(asset, 'mesh', name='reference_panel',
                  vertex='-.3 -.3 0  .3 -.3 0  .3 .3 0  -.3 .3 0  0 0 -.002',
                  texcoord='0 1  1 1  1 0  0 0  .5 .5',
                  face='0 1 2  0 2 3  1 0 4  2 1 4  3 2 4  0 3 4')
    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    offsets = np.array([[-.2, .2, 0.], [.2, .2, 0.], [.2, -.2, 0.], [-.2, -.2, 0.]])
    surveys = {}
    for camera, spawn, first_id in zip(CAMERAS, starts, (20, 24)):
        body = np.eye(4)
        body[:3, :3] = Rotation.from_rotvec([0., 0., spawn.yaw_rad]).as_matrix()
        body[:3, 3] = positions[spawn.robot_id]
        yaw = spawn.yaw_rad
        world.find(f"body[@name='{spawn.robot_id}_base']").set(
            'quat', f'{math.cos(yaw/2)} 0 0 {math.sin(yaw/2)}')
        anchor = body @ nominal_camera_mount()
        rotation, origin = anchor[:3, :3], anchor[:3, 3]
        quaternion = Rotation.from_matrix(rotation).as_quat()[[3, 0, 1, 2]]
        surveys[camera] = {}
        panels = list(zip(range(first_id, first_id+4), CENTRES))
        if redundant:
            panels.append((28 if camera == 'A' else 29, (0., .20, -2.20)))
        for identity, centre in panels:
            marker = cv2.aruco.generateImageMarker(dictionary, identity, 512)
            ok, png = cv2.imencode('.png', np.pad(marker, 128, constant_values=255))
            assert ok
            name = f'reference{identity}'
            assets[name+'.png'] = png.tobytes()
            ET.SubElement(asset, 'texture', name=name, type='2d', file=name+'.png')
            ET.SubElement(asset, 'material', name=name, texture=name, texuniform='false',
                          emission='1', reflectance='0', specular='0', shininess='0')
            centre = np.asarray(centre)
            surveys[camera][identity] = (offsets+centre) @ rotation.T + origin
            if identity not in missing_markers:
                ET.SubElement(world, 'geom', name=name, type='mesh', mesh='reference_panel',
                              material=name, group='2', contype='0', conaffinity='0', rgba='1 1 1 1',
                              pos=' '.join(map(str, centre @ rotation.T + origin)),
                              quat=' '.join(map(str, quaternion)))
    if initial_keyframe is not None:
        # Static authored qpos and named actuator order only. This model is
        # never stepped or used as an estimator's world-pose source.
        model = mujoco.MjModel.from_xml_string(ET.tostring(root, encoding='unicode'), assets)
        qpos = model.qpos0.copy()
        controls = np.zeros(model.nu)
        for robot, _ in CAMERAS.values():
            for name, angle in zip(Go2Platform().actuator_names(), STANDING_QPOS):
                joint = model.joint(f'{robot}_{name}_joint')
                qpos[joint.qposadr[0]] = angle
                controls[model.actuator(f'{robot}_{name}').id] = angle
        ET.SubElement(ET.SubElement(root, 'keyframe'), 'key', name=initial_keyframe,
                      qpos=' '.join(map(str, qpos)), ctrl=' '.join(map(str, controls)))
    return ET.tostring(root, encoding='unicode'), assets, surveys


def depth_samples(depth, pose, survey, observed):
    """Interior landmark ray/plane comparison using RGB-derived world pose."""
    records = []
    origin, rotation = pose[:3, 3], pose[:3, :3]
    for identity, world_corners in survey.items():
        if str(identity) not in observed:
            continue
        tl, tr, br, bl = np.asarray(observed[str(identity)])
        normal = np.cross(world_corners[1]-world_corners[0], world_corners[3]-world_corners[0])
        for t in (.25, .5, .75):
            for s in (.25, .5, .75):
                point = (1-t)*((1-s)*tl+s*tr) + t*((1-s)*bl+s*br)
                u, v = np.rint(point).astype(int)
                ray = rotation @ np.array([(u-K.cx)/K.fx, -(v-K.cy)/K.fy, -1.])
                denominator = normal @ ray
                expected = float((normal @ (world_corners[0]-origin)) / denominator) if denominator else None
                measured = float(depth[v, u]) if 0 <= v < depth.shape[0] and 0 <= u < depth.shape[1] else None
                valid = all(value is not None and math.isfinite(value) and value > 0
                            for value in (expected, measured))
                error = abs(measured-expected) if valid else None
                records.append(dict(marker_id=identity, pixel=[int(u), int(v)],
                                    expected_depth_m=expected if expected is not None and math.isfinite(expected) else None,
                                    measured_depth_m=measured if measured is not None and math.isfinite(measured) else None,
                                    error_m=error, passed=valid and error <= LIMITS['depth_m']))
    return records


def test_walking_fixture_preserves_obstacles_and_actuator_order():
    xml, assets, surveys = fixture()
    root = ET.fromstring(xml)
    environment = ET.fromstring(load_scenario('cluttered_room').mjcf_xml)
    defaults = environment.find('default/geom').attrib
    for geom in environment.findall('worldbody/geom'):
        assert root.find(f"worldbody/geom[@name='{geom.get('name')}']").attrib == {**defaults, **geom.attrib}
    assert set(surveys['A']) == set(range(20, 24)) and set(surveys['B']) == set(range(24, 28))
    for identity in range(20, 28):
        panel = root.find(f"worldbody/geom[@name='reference{identity}']")
        assert panel.get('contype') == panel.get('conaffinity') == '0'
        survey = surveys['A' if identity < 24 else 'B'][identity]
        np.testing.assert_allclose(survey.mean(axis=0), np.fromstring(panel.get('pos'), sep=' '), atol=1e-14)
    model = mujoco.MjModel.from_xml_string(xml, assets)
    names = [f'{robot}_{actuator}' for robot, _ in CAMERAS.values() for actuator in Go2Platform().actuator_names()]
    assert [model.actuator(i).name for i in range(model.nu)] == names
    assert model.opt.timestep == .002 and np.all(model.cam_fovy == 70.)
    key = model.key('standing').id
    assert model.key_time[key] == 0. and np.all(model.key_qvel[key] == 0.)
    np.testing.assert_array_equal(model.key_ctrl[key], np.tile(STANDING_QPOS, 2))
    for robot, _ in CAMERAS.values():
        indices = [model.joint(f'{robot}_{name}_joint').qposadr[0] for name in Go2Platform().actuator_names()]
        np.testing.assert_array_equal(model.key_qpos[key, indices], STANDING_QPOS)


def test_depth_samples_use_axial_not_euclidean_distance():
    depth = np.full((K.height, K.width), 2., dtype=np.float32)
    world = np.array([[-.2,.2,-2.], [.2,.2,-2.], [.2,-.2,-2.], [-.2,-.2,-2.]])
    observed = np.column_stack((K.cx+K.fx*world[:,0]/2, K.cy-K.fy*world[:,1]/2))
    rows = depth_samples(depth, np.eye(4), {20: world}, {'20': observed})
    assert len(rows) == 9 and all(row['passed'] and row['error_m'] == 0 for row in rows)
    depth.fill(0.)
    assert not any(row['passed'] for row in depth_samples(depth, np.eye(4), {20: world}, {'20': observed}))


def test_redundant_landmarks_preserve_original_geometry_and_survey():
    xml, _, baseline = fixture()
    augmented, _, surveys = fixture(redundant=True)
    old, new = ET.fromstring(xml), ET.fromstring(augmented)
    for geom in old.findall('worldbody/geom'):
        assert new.find(f"worldbody/geom[@name='{geom.get('name')}']").attrib == geom.attrib
    for key, identity in (('A', 28), ('B', 29)):
        assert set(surveys[key]) == set(baseline[key]) | {identity}
        for original, points in baseline[key].items():
            np.testing.assert_array_equal(surveys[key][original], points)
        panel = new.find(f"worldbody/geom[@name='reference{identity}']")
        assert panel.get('contype') == panel.get('conaffinity') == '0'


def pose_from_data(position, rotation):
    pose = np.eye(4)
    pose[:3, 3], pose[:3, :3] = position, rotation.reshape(3, 3)
    return pose


def errors(candidate, truth):
    return (float(np.linalg.norm(candidate[:3, 3]-truth[:3, 3])),
            float(Rotation.from_matrix(candidate[:3, :3].T@truth[:3, :3]).magnitude()))


def adapters(source, surveys, *, redundant=False):
    references = {}
    for camera, (robot, _) in CAMERAS.items():
        ids = tuple(sorted(surveys[camera]))
        allowed = [ids, *combinations(ids, 4)] if redundant else None
        references[camera] = OwnedRGBReference(source, surveys[camera], K, robot_id=robot, camera_id=camera,
            world_frame_id='cluttered-room-authored-108-v1', reference_artifact_id=f'dual-walking-{camera}',
            expected_configuration_sha256=source.configuration_sha256, permitted_marker_sets=allowed)
    return references


def verify_common_prefix(control_folder, observed_folder, report):
    payload = (control_folder/'report.json').read_bytes()
    if hashlib.sha256(payload).hexdigest() != CONTROL_SHA256:
        raise ValueError('Standing control report differs from the frozen archive')
    control = json.loads(payload)
    common = [frame for frame in control['frames'] if frame['tick'] <= 120]
    inputs = control['configuration_sha256'] == report['configuration_sha256']
    commands = control['commands'][:common[-1]['writer_events']] == report['commands'][:common[-1]['writer_events']]
    rows = []
    for before, after in zip(common, report['frames']):
        for key in CAMERAS:
            a, b = before['cameras'][key]['capture'], after['cameras'][key]['capture']
            fields = ('camera_id', 'configuration_sha256', 'simulation_time_s', 'epoch',
                      'writer_trace_sha256', 'rgb_digest', 'depth_digest')
            name = f"{before['tick']:03d}-{key}-diagnostic.npz"
            if hashlib.sha256((control_folder/name).read_bytes()).hexdigest() != control['artifact_sha256'][name]:
                raise ValueError(f'Frozen diagnostic archive differs: {name}')
            with np.load(control_folder/name) as old, np.load(observed_folder/name) as new:
                same_state = all(np.array_equal(old[field], new[field]) for field in old.files)
            rows.append(dict(tick=before['tick'], camera=key, metadata_match=all(a[field] == b[field] for field in fields),
                             state_match=same_state))
    return dict(reference_sha256=CONTROL_SHA256, same_inputs=inputs, same_commands=commands, comparisons=rows,
                passed=inputs and commands and len(rows) == 14 and all(row['metadata_match'] and row['state_match'] for row in rows))


@pytest.mark.timeout(600)
def test_dual_walking_camera_pose_campaign():
    output = os.environ.get('ARGUS_DUAL_WALKING_POSE_ARTIFACTS')
    folder = Path(output) if output else None
    if folder:
        folder.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    initial_keyframe = os.environ.get('ARGUS_DUAL_WALKING_POSE_INITIAL_KEYFRAME', 'standing') or None
    walk_ticks = int(os.environ.get('ARGUS_DUAL_WALKING_POSE_WALK_TICKS', '120'))
    redundant = os.environ.get('ARGUS_DUAL_WALKING_POSE_REDUNDANT', '') == '1'
    assert (initial_keyframe, walk_ticks) in CRITERIA_REVISIONS
    assert not redundant or (initial_keyframe, walk_ticks) == ('standing', 160)
    capture_ticks = (*range(0, walk_ticks+1, 20), walk_ticks+30)
    control_folder = os.environ.get('ARGUS_DUAL_WALKING_POSE_CONTROL')
    if walk_ticks == 160 and not redundant and (not control_folder or folder is None):
        raise ValueError('The extended frozen case requires output and standing control archive directories')
    criteria = REDUNDANT_CRITERIA_REVISION if redundant else CRITERIA_REVISIONS[initial_keyframe, walk_ticks]
    report = dict(version='dual_camera_walking_pose_v1', criteria_revision=criteria,
                  observed_revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                  initial_keyframe=initial_keyframe, walk_ticks=walk_ticks, redundant_landmarks=redundant,
                  versions=dict(mujoco=mujoco.__version__, opencv=cv2.__version__, numpy=np.__version__),
                  limits=LIMITS, artifact_complete=False, empirical_criteria_passed=False,
                  operational_evidence_ready=False, frames=[], commands=[], controls=[])

    def save():
        if folder:
            (folder/'report.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n', encoding='utf8')

    def archive_capture(label, capture):
        if folder:
            np.savez_compressed(folder/(label+'-capture.npz'), rgb=capture.rgb, depth=capture.depth)

    def fixture_archive(label, xml, assets, surveys):
        if folder:
            (folder/(label+'.xml')).write_text(xml, encoding='utf8')
            (folder/(label+'-survey.json')).write_text(json.dumps({cam: {identity: corners.tolist()
                for identity, corners in survey.items()} for cam, survey in surveys.items()}, indent=2), encoding='utf8')
        return {key: hashlib.sha256(value).hexdigest() for key, value in sorted(assets.items())}

    save()
    workers = cv2.getNumThreads()
    with cv_workers(16):
        xml, assets, surveys = fixture(initial_keyframe=initial_keyframe, redundant=redundant)
        report['assets_sha256'] = fixture_archive('walking', xml, assets, surveys)
        with OwnedCaptureSession(xml, CAMERAS, assets=assets, width=K.width, height=K.height,
                                 initial_keyframe=initial_keyframe) as source:
            reference = adapters(source, surveys, redundant=redundant)
            report['configuration_sha256'] = source.configuration_sha256
            expected_trace = root_digest(source.configuration_sha256)

            def advance(controls, steps):
                nonlocal expected_trace
                values = [float(value) for value in controls]
                source.set_controls(values)
                source.step(steps)
                for event in (dict(operation='set_controls', values=values), dict(operation='step', count=steps)):
                    report['commands'].append(event)
                    expected_trace = append(expected_trace, event)
                assert source.writer_trace_sha256 == expected_trace

            advance(np.tile(STANDING_QPOS, 2), STANDING_STEPS)
            gait = {key: TrotGaitController() for key in CAMERAS}
            for tick in range(capture_ticks[-1]+1):
                if tick:
                    commands = VELOCITIES if tick <= walk_ticks else dict.fromkeys(CAMERAS, (0.,0.,0.))
                    advance(np.concatenate([gait[key].compute(*commands[key], .01) for key in CAMERAS]), 5)
                if tick not in capture_ticks:
                    continue
                frame = dict(tick=tick, elapsed_s=tick*.01, writer_events=len(report['commands']),
                             simulation_time_s=source.simulation_time(), cameras={})
                report['frames'].append(frame)
                exposures, receipts = {}, {}
                for key in CAMERAS:
                    start = time.perf_counter()
                    exposure = source.capture(key)
                    capture_s = time.perf_counter()-start
                    result = reference[key].evaluate(exposure)
                    snapshot = result.snapshot()
                    row = dict(capture=exposure.snapshot(), result=snapshot, acquisition_s=capture_s,
                               body_candidate=None, depth_samples=[], depth_probe_s=None)
                    frame['cameras'][key] = row
                    exposures[key], receipts[key] = exposure, result.binding
                    if result.candidate_pose is not None:
                        candidate = np.asarray(result.candidate_pose)
                        row['body_candidate'] = (candidate @ np.linalg.inv(nominal_camera_mount())).tolist()
                        start = time.perf_counter()
                        row['depth_samples'] = depth_samples(exposure.depth, candidate, surveys[key],
                                                            snapshot['diagnostics']['observed_corners'])
                        row['depth_probe_s'] = time.perf_counter()-start
                    archive_capture(f'{tick:03d}-{key}', exposure)
                frame['same_epoch'] = (exposures['A'].epoch == exposures['B'].epoch
                    and exposures['A'].simulation_time_s == exposures['B'].simulation_time_s == frame['simulation_time_s']
                    and all(exposure.writer_trace_sha256 == expected_trace for exposure in exposures.values()))
                frame['current_bindings'] = all(receipt is not None and source.use_bound_decision(
                    receipt, consumer=lambda binding: binding.decision_simulation_time_s == frame['simulation_time_s'])
                    for receipt in receipts.values())
                save()
                print(f"tick {tick}: " + ', '.join(f"{key}={row['result']['status']}" for key, row in frame['cameras'].items()), flush=True)

            def control(label, result):
                report['controls'].append(dict(name=label, result=result.snapshot(),
                    passed=result.status == 'invalid' and result.candidate_pose is None))

            control('replay', reference['A'].evaluate(exposures['A']))
            wrong = source.capture('B')
            archive_capture('wrong-camera', wrong)
            control('wrong_camera', reference['A'].evaluate(wrong))
            stale = source.capture('A')
            archive_capture('stale', stale)
            source.step(1)
            control('writer_stale', reference['A'].evaluate(stale))
            with pytest.raises(CaptureBindingError, match='binding_not_current_in_source'):
                source.use_bound_decision(receipts['A'], consumer=lambda binding: None)
            report['controls'].append(dict(name='writer_invalidates_receipt', passed=True))
            older = source.capture('A')
            archive_capture('superseded', older)
            source.capture('A')
            control('superseded', reference['A'].evaluate(older))
        # No simulator world pose was read above. A new independent diagnostic
        # model replays the exact actuator bytes after all candidates are fixed.
        model = mujoco.MjModel.from_xml_string(xml, assets)
        data = mujoco.MjData(model)
        if initial_keyframe is not None:
            mujoco.mj_resetDataKeyframe(model, data, model.key(initial_keyframe).id)
        mujoco.mj_forward(model, data)
        cursor = 0
        initial = {}
        for frame in report['frames']:
            for event in report['commands'][cursor:frame['writer_events']]:
                if event['operation'] == 'set_controls':
                    data.ctrl[:] = event['values']
                else:
                    for _ in range(event['count']):
                        mujoco.mj_step(model, data)
                    mujoco.mj_forward(model, data)
            cursor = frame['writer_events']
            assert data.time == frame['simulation_time_s']
            truth_bodies, estimated_bodies = {}, {}
            for key, (robot, camera) in CAMERAS.items():
                row = frame['cameras'][key]
                cam, body = model.camera(camera).id, model.body(robot+'_base').id
                truth = pose_from_data(data.cam_xpos[cam], data.cam_xmat[cam])
                truth_bodies[key] = pose_from_data(data.xpos[body], data.xmat[body])
                initial.setdefault(key, truth_bodies[key])
                row['body_height_m'] = float(truth_bodies[key][2, 3])
                row['body_motion_from_baseline_m'], row['body_rotation_from_baseline_rad'] = errors(truth_bodies[key], initial[key])
                row.update(camera_translation_error_m=None, camera_attitude_error_rad=None,
                           body_translation_error_m=None, body_attitude_error_rad=None, criteria_passed=False)
                if row['body_candidate'] is not None:
                    estimated_bodies[key] = np.asarray(row['body_candidate'])
                    camera_m, camera_rad = errors(np.asarray(row['result']['candidate_world_from_camera']), truth)
                    body_m, body_rad = errors(estimated_bodies[key], truth_bodies[key])
                    expected_samples = 9*len(row['result']['diagnostics']['observed_corners'])
                    row.update(camera_translation_error_m=camera_m, camera_attitude_error_rad=camera_rad,
                               body_translation_error_m=body_m, body_attitude_error_rad=body_rad,
                               criteria_passed=camera_m <= LIMITS['camera_m'] and camera_rad <= LIMITS['attitude_rad']
                               and body_m <= LIMITS['body_m'] and body_rad <= LIMITS['attitude_rad']
                               and expected_samples in ((36, 45) if redundant else (36,))
                               and len(row['depth_samples']) == expected_samples and all(p['passed'] for p in row['depth_samples']))
                if folder:
                    np.savez_compressed(folder/(f"{frame['tick']:03d}-{key}-diagnostic.npz"),
                                        world_from_camera=truth, world_from_body=truth_bodies[key], qpos=data.qpos,
                                        qvel=data.qvel, simulation_time_s=data.time)
            frame['truth_peer_distance_m'] = float(np.linalg.norm(truth_bodies['A'][:3,3]-truth_bodies['B'][:3,3]))
            frame['peer_distance_error_m'] = None
            if len(estimated_bodies) == 2:
                distance = float(np.linalg.norm(estimated_bodies['A'][:3,3]-estimated_bodies['B'][:3,3]))
                frame['peer_distance_error_m'] = abs(distance-frame['truth_peer_distance_m'])
            frame['pair_passed'] = (frame['same_epoch'] and frame['current_bindings']
                and frame['peer_distance_error_m'] is not None and frame['peer_distance_error_m'] <= LIMITS['separation_m']
                and all(row['criteria_passed'] for row in frame['cameras'].values()))
            save()

        dropout_cases = (('dropout-one', (25,), True), ('dropout-two', (25, 27), False)) if redundant else (
            ('dropout', (27,), False),)
        for label, missing, expect_pair in dropout_cases:
            missing_xml, missing_assets, missing_surveys = fixture(missing_markers=missing,
                initial_keyframe=initial_keyframe, redundant=redundant)
            report[label+'_assets_sha256'] = fixture_archive(label, missing_xml, missing_assets, missing_surveys)
            with OwnedCaptureSession(missing_xml, CAMERAS, assets=missing_assets, width=K.width, height=K.height,
                                     initial_keyframe=initial_keyframe) as source:
                references = adapters(source, missing_surveys, redundant=redundant)
                source.set_controls(np.tile(STANDING_QPOS, 2))
                source.step(STANDING_STEPS)
                dropout = {}
                for key in CAMERAS:
                    exposure = source.capture(key)
                    dropout[key] = references[key].evaluate(exposure).snapshot()
                    archive_capture(f'{label}-{key}', exposure)
                pair_available = all(row['candidate_world_from_camera'] is not None for row in dropout.values())
                if expect_pair:
                    passed = pair_available and set(dropout['B']['diagnostics']['observed_corners']) == {
                        str(identity) for identity in missing_surveys['B'] if identity not in missing}
                else:
                    passed = dropout['A']['status'] == 'candidate' and dropout['B']['status'] == 'unavailable' and not pair_available
                report['controls'].append(dict(name=label, results=dropout, paired_candidate_available=pair_available, passed=passed))
    walk_end = next(frame for frame in report['frames'] if frame['tick'] == walk_ticks)
    report['motion_passed'] = all(row['body_motion_from_baseline_m'] >= LIMITS['motion_m'] for row in walk_end['cameras'].values())
    report['artifact_complete'] = len(report['frames']) == len(capture_ticks)
    report['empirical_criteria_passed'] = report['artifact_complete'] and report['motion_passed'] and all(
        frame['pair_passed'] for frame in report['frames'])
    if walk_ticks == 160 and not redundant:
        report['common_prefix'] = verify_common_prefix(Path(control_folder), folder, report)
        report['empirical_criteria_passed'] &= report['common_prefix']['passed']
    report['refusal_controls_passed'] = len(report['controls']) == (7 if redundant else 6) and all(row['passed'] for row in report['controls'])
    report['opencv_workers_restored'] = cv2.getNumThreads() == workers
    report['elapsed_wall_s'] = time.perf_counter()-started
    report['finished_utc'] = datetime.now(timezone.utc).isoformat()
    if folder:
        report['artifact_sha256'] = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(folder.iterdir()) if path.name != 'report.json'}
    save()
    assert report['artifact_complete'] and report['refusal_controls_passed'] and report['opencv_workers_restored']
    assert not report['operational_evidence_ready']
