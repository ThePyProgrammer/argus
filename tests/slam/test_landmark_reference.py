"""Isolated calibration renders are unit tests, never live exploration attempts.

Survey coordinates/scene are authored before observations. True camera poses
are passed only to rendering/scoring, never RGB detection or PnP. Positive
results remain empirical and cannot authorize navigation.
"""
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import time

import cv2
import mujoco
import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from src.bridge.sensor_types import CameraIntrinsics, fixed_camera_mount
from src.slam.landmark_reference import (
    CV_FROM_MUJOCO, camera_matrix, estimate_observations, estimate_rgb,
)
from src.slam.uncertainty import DepthOnlyEvidenceProvider


INTRINSICS = CameraIntrinsics.from_fov(640, 480, 70.)
POSES = [
    ('development-origin', (0., 0., 0.), (0., 0., 0.)),
    ('development-x', (.10, 0., 0.), (0., .03, 0.)),
    ('development-y', (0., .08, 0.), (.02, 0., 0.)),
    ('development-z', (0., 0., .10), (0., 0., .02)),
    ('reserved-a', (-.07, .05, .04), (.015, -.025, .01)),
    ('reserved-b', (.06, -.05, -.08), (-.02, .015, -.015)),
]
CENTERS = [(-.55, .4, -2.), (.55, .4, -2.5),
           (-.55, -.4, -3.), (.55, -.4, -3.5)]


def survey():
    # Encoded marker corner order: top left, top right, bottom right, bottom left.
    offsets = np.array([[-.2, .2, 0.], [.2, .2, 0.], [.2, -.2, 0.], [-.2, -.2, 0.]])
    return {identity: np.asarray(center) + offsets for identity, center in enumerate(CENTERS)}


def pose(position=(0., 0., 0.), rotvec=(0., 0., 0.)):
    result = np.eye(4)
    result[:3, 3] = position
    result[:3, :3] = Rotation.from_rotvec(rotvec).as_matrix()
    return result


def project(world_from_camera, world, intrinsics=INTRINSICS):
    """Analytic offline scoring/projection, never an input to estimate_rgb()."""
    camera = (world - world_from_camera[:3, 3]) @ world_from_camera[:3, :3] @ CV_FROM_MUJOCO
    assert (camera[:, 2] > 0).all()
    return camera[:, :2] / camera[:, 2:] * [intrinsics.fx, intrinsics.fy] + [intrinsics.cx, intrinsics.cy]


def observations(world_from_camera=np.eye(4), surveyed=None, intrinsics=INTRINSICS):
    return [(key, project(world_from_camera, corners, intrinsics))
            for key, corners in (survey() if surveyed is None else surveyed).items()]


def pose_errors(candidate, truth):
    return (float(np.linalg.norm(candidate[:3, 3] - truth[:3, 3])),
            float(Rotation.from_matrix(candidate[:3, :3].T @ truth[:3, :3]).magnitude()))


def ambiguity_witnesses():
    """Exact synthetic pixels under a hypothetical 1 px measurement envelope."""
    world = np.concatenate(list(survey().values()))
    base = pose()
    rows = []
    for name, alternative in [('translation', pose((.006, 0., 0.))),
                              ('attitude', pose(rotvec=(0., .002, 0.)))]:
        first, second = project(base, world), project(alternative, world)
        measured = (first + second) / 2
        translation, attitude = pose_errors(base, alternative)
        rows.append(dict(name=name, translation_separation_m=translation,
                         attitude_separation_rad=attitude,
                         max_error_first_px=float(np.linalg.norm(first - measured, axis=1).max()),
                         max_error_second_px=float(np.linalg.norm(second - measured, axis=1).max()),
                         assumed_pixel_radius=1., physical_measurements=False))
    return rows


def depth_calibration_checks():
    """Finite authored-reference checks, with raw renderer readings retained."""
    rows = []
    for distance in (.2, 1., 3.5):
        model = mujoco.MjModel.from_xml_string(f'''<mujoco><statistic extent="1"/>
          <visual><map znear=".01" zfar="10"/></visual><worldbody>
          <camera name="camera" fovy="70"/><geom type="plane" size="10 10 .1"
          pos="0 0 {-distance}"/></worldbody></mujoco>''')
        data = mujoco.MjData(model)
        mujoco.mj_forward(model, data)
        with mujoco.Renderer(model, width=64, height=48) as renderer:
            renderer.update_scene(data, camera='camera')
            renderer.enable_depth_rendering()
            depth = renderer.render().copy()
        rows.append(dict(authored_distance_m=distance, sample_count=int(depth.size),
                         max_axial_error_m=float(np.max(np.abs(depth - distance))),
                         biased_scale_offset_max_error_m=float(np.max(np.abs(depth * 1.1 + .01 - distance))),
                         empirical_only=True))
    return rows


def panel_model(width=640, height=480, *, marker_pixels=128, offsamples=4):
    """Textured surveyed panels; the image pipeline must detect actual markers."""
    assets, textures, materials, geoms = {}, [], [], []
    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    for identity, center in enumerate(CENTERS):
        marker = cv2.aruco.generateImageMarker(dictionary, identity, marker_pixels)
        texture = np.pad(marker, marker_pixels // 4, constant_values=255)
        ok, encoded = cv2.imencode('.png', texture)
        assert ok
        assets[f'marker{identity}.png'] = encoded.tobytes()
        textures.append(f'<texture name="tex{identity}" type="2d" file="marker{identity}.png"/>')
        materials.append(f'<material name="mat{identity}" texture="tex{identity}" texuniform="false" emission="1" reflectance="0" specular="0" shininess="0"/>')
        geoms.append(f'<geom type="mesh" mesh="panel" pos="{" ".join(map(str, center))}" material="mat{identity}"/>')
    quality_samples = '' if offsamples == 4 else f' offsamples="{offsamples}"'
    xml = f'''<mujoco><visual><global offwidth="{width}" offheight="{height}"/><quality shadowsize="0"{quality_samples}/><map znear=".01" zfar="10"/></visual>
      <statistic extent="1"/><asset>{''.join(textures)}{''.join(materials)}
      <!-- A thin closed backing satisfies MuJoCo's 3D mesh hull requirement.
           The surveyed/textured front face remains exactly at local z=0. -->
      <mesh name="panel" vertex="-.3 -.3 0  .3 -.3 0  .3 .3 0  -.3 .3 0  0 0 -.002"
        texcoord="0 1  1 1  1 0  0 0  .5 .5"
        face="0 1 2  0 2 3  1 0 4  2 1 4  3 2 4  0 3 4"/></asset>
      <worldbody><camera name="camera" fovy="70"/>{''.join(geoms)}</worldbody></mujoco>'''
    return mujoco.MjModel.from_xml_string(xml, assets), xml, assets


@pytest.fixture(scope='module')
def rendered_report():
    artifact_path = os.environ.get('ARGUS_LANDMARK_ARTIFACTS')
    folder = None if artifact_path is None else Path(artifact_path)
    if folder is not None:
        folder.mkdir(parents=True, exist_ok=False)
    model, xml, assets = panel_model()
    data = mujoco.MjData(model)
    rows, images, truths = [], [], []
    started = time.perf_counter()
    with mujoco.Renderer(model, width=640, height=480) as renderer:
        for name, position, rotvec in POSES:
            model.cam_pos[0] = position
            quaternion = Rotation.from_rotvec(rotvec).as_quat()  # xyzw -> wxyz
            model.cam_quat[0] = quaternion[[3, 0, 1, 2]]
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera='camera')
            rgb = renderer.render().copy()
            candidate_started = time.perf_counter()
            candidate = estimate_rgb(rgb, survey(), INTRINSICS)
            duration = time.perf_counter() - candidate_started
            # Truth is read only after candidate estimation, for offline scoring.
            truth = np.eye(4)
            truth[:3, 3] = data.cam_xpos[0]
            truth[:3, :3] = data.cam_xmat[0].reshape(3, 3)
            projected_errors = []
            for identity, pixels in candidate.diagnostics.get('observed_corners', {}).items():
                projected_errors.extend(np.linalg.norm(np.asarray(pixels) - project(truth, survey()[int(identity)]), axis=1))
            translation, attitude = (None, None) if candidate.pose is None else pose_errors(candidate.pose, truth)
            row = dict(name=name, candidate=candidate.snapshot(), translation_error_m=translation,
                       attitude_error_rad=attitude,
                       max_corner_measurement_error_px=None if not projected_errors else float(max(projected_errors)),
                       source_latency_s=duration, rgb_sha256=hashlib.sha256(rgb.tobytes()).hexdigest())
            row['smoke_passed'] = (translation is not None and translation <= .025 and attitude <= .020)
            row['useful_reference_target_passed'] = (translation is not None and translation <= .002 and attitude <= .0005)
            rows.append(row)
            images.append(rgb)
            truths.append(truth)
            if folder is not None:
                assert cv2.imwrite(str(folder/f'{name}.png'), cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
    controls = []
    shifted_survey = {key: corners + [6., 0., 0.] for key, corners in survey().items()}
    for name, reference_survey, intrinsics, truth in [
        ('wrong_room_survey_6m', shifted_survey, INTRINSICS, truths[0]),
        ('frozen_rgb_at_moved_camera', survey(), INTRINSICS, truths[1]),
        ('principal_point_bias_2px', survey(), replace(INTRINSICS, cx=INTRINSICS.cx + 2.), truths[0]),
        ('fov_bias_71_instead_of_70_degrees', survey(), CameraIntrinsics.from_fov(640, 480, 71.), truths[0]),
    ]:
        candidate = estimate_rgb(images[0], reference_survey, intrinsics)
        translation, attitude = (None, None) if candidate.pose is None else pose_errors(candidate.pose, truth)
        controls.append(dict(name=name, candidate=candidate.snapshot(), translation_error_m=translation,
                             attitude_error_rad=attitude))
    report = dict(kind='empirical_unit_test_rendered_landmark_experiment',
                  criteria_revision='4a13359', physical_trials=0, certified_bounds=None,
                  scene_sha256=hashlib.sha256(xml.encode()).hexdigest(),
                  texture_sha256={key: hashlib.sha256(value).hexdigest() for key, value in assets.items()},
                  versions=dict(opencv=cv2.__version__, mujoco=mujoco.__version__), cases=rows,
                  negative_controls=controls, synthetic_ambiguity_witnesses=ambiguity_witnesses(),
                  depth_checks=depth_calibration_checks(),
                  elapsed_wall_s=time.perf_counter() - started)
    if folder is not None:
        (folder/'rendered-report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
    return report, images, truths


def test_actual_rendered_rgb_recovers_candidates_without_truth_or_depth(rendered_report):
    report, _, _ = rendered_report
    assert len(report['cases']) == 6
    for row in report['cases']:
        assert row['smoke_passed'], row
        candidate = row['candidate']
        assert candidate['metric_status'] == 'unavailable'
        assert candidate['translation_bound_m'] is candidate['attitude_bound_rad'] is None
        assert not candidate['diagnostics']['globally_exhaustive']


def test_exact_analytic_pixels_check_camera_convention_without_rendering():
    truth = pose((.1, -.1, .05), (.02, -.03, .01))
    candidate = estimate_observations(observations(truth), survey(), INTRINSICS, (480, 640))
    assert candidate.pose is not None, candidate.reason
    translation, attitude = pose_errors(candidate.pose, truth)
    assert translation <= 1e-8 and attitude <= 1e-8


def test_missing_duplicate_unknown_and_degenerate_landmarks_are_unavailable():
    nominal = observations()
    cases = [([], survey(), 'insufficient_distinct_landmarks'),
             (nominal[:2], survey(), 'insufficient_distinct_landmarks'),
             (nominal + [nominal[0]], survey(), 'duplicate_landmark_id'),
             (nominal + [(49, nominal[0][1])], survey(), 'unknown_landmark_id')]
    flat = {key: value * [1., 1., 0.] + [0., 0., -2.] for key, value in survey().items()}
    cases.append((observations(surveyed=flat), flat, 'degenerate_survey_geometry'))
    for detected, surveyed, reason in cases:
        result = estimate_observations(detected, surveyed, INTRINSICS, (480, 640))
        assert result.pose is None and result.reason == reason


@pytest.mark.parametrize('change', [dict(fx=0.), dict(fy=-1.), dict(fx=float('nan')),
                                        dict(cx=float('inf')), dict(width=320), dict(fx=True)])
def test_malformed_calibration_is_unavailable(change):
    result = estimate_observations(observations(), survey(), replace(INTRINSICS, **change), (480, 640))
    assert result.pose is None and result.reason == 'invalid_observation_or_nominal_calibration'


def test_malformed_pixels_survey_and_image_fail_conservatively():
    nominal = observations()
    corrupted = nominal[0][1].copy()
    corrupted[0, 0] = float('nan')
    assert estimate_observations([(0, corrupted)] + nominal[1:], survey(), INTRINSICS, (480, 640)).pose is None
    corrupted_survey = survey()
    corrupted_survey[0][0, 0] = float('inf')
    assert estimate_observations(nominal, corrupted_survey, INTRINSICS, (480, 640)).pose is None
    assert estimate_rgb(np.zeros((480, 640), np.uint8), survey(), INTRINSICS).pose is None
    assert estimate_rgb(np.zeros((480, 640, 3), np.uint8), survey(), INTRINSICS).pose is None


def test_excess_residual_and_solver_failure_are_unavailable(monkeypatch):
    nominal = observations()
    displaced = nominal[0][1].copy()
    displaced[0] += [15., -15.]
    assert estimate_observations([(0, displaced)] + nominal[1:], survey(), INTRINSICS, (480, 640)).reason == 'excess_reprojection_error'
    monkeypatch.setattr(cv2, 'solvePnPGeneric', lambda *args, **kwargs: (0, (), (), None))
    assert estimate_observations(nominal, survey(), INTRINSICS, (480, 640)).reason == 'pnp_failed'


def test_behind_camera_and_multiple_returned_candidates_are_unavailable(monkeypatch):
    # This test injects candidate lists to check refusal, not estimator accuracy.
    monkeypatch.setattr(cv2, 'solvePnPGeneric', lambda *args, **kwargs:
                        (1, (np.zeros((3, 1)),), (np.zeros((3, 1)),), None))
    assert estimate_observations(observations(), survey(), INTRINSICS, (480, 640)).reason == 'behind_camera_candidate'
    rotation = np.array([[np.pi], [0.], [0.]])
    monkeypatch.setattr(cv2, 'solvePnPGeneric', lambda *args, **kwargs:
                        (2, (rotation, rotation), (np.zeros((3, 1)), np.zeros((3, 1))), None))
    assert estimate_observations(observations(), survey(), INTRINSICS, (480, 640)).reason == 'multiple_pnp_candidates'


def test_one_pixel_premise_admits_poses_too_far_apart_for_useful_targets():
    # Exact constructed pixels, not empirically detected ones. Both hypotheses
    # fit the midpoint observations within 1 px; this disproves the small bound
    # under that hypothetical pixel premise without claiming a global enclosure.
    for row in ambiguity_witnesses():
        assert row['max_error_first_px'] <= 1.
        assert row['max_error_second_px'] <= 1.
        assert row['translation_separation_m'] > .004 or row['attitude_separation_rad'] > .001


def test_wrong_room_survey_and_frozen_image_are_not_detected_by_a_good_fit(rendered_report):
    report, _, _ = rendered_report
    wrong_room, frozen = report['negative_controls'][:2]
    assert wrong_room['candidate']['candidate_world_from_camera'] is not None
    assert wrong_room['translation_error_m'] > 5.9
    assert frozen['candidate']['candidate_world_from_camera'] is not None
    assert frozen['translation_error_m'] > .075
    assert wrong_room['candidate']['metric_status'] == frozen['candidate']['metric_status'] == 'unavailable'


def test_intrinsic_bias_cannot_be_treated_as_independent_pose_evidence(rendered_report):
    report, _, _ = rendered_report
    # Rejection OR observable pose degradation is expected; good fit alone must
    # not be considered an intrinsic-calibration test.
    for row in report['negative_controls'][2:]:
        if row['candidate']['candidate_world_from_camera'] is not None:
            assert row['translation_error_m'] > .002 or row['attitude_error_rad'] > .0005
        assert row['candidate']['metric_status'] == 'unavailable'


def test_depth_against_independently_authored_frontal_plane(rendered_report):
    # Finite empirical calibration check, not a sensor/fault certificate.
    report, _, _ = rendered_report
    assert len(report['depth_checks']) == 3
    for row in report['depth_checks']:
        assert row['max_axial_error_m'] <= .001
        # Deliberately faulty scale/offset is not hidden by using a plane fit.
        assert row['biased_scale_offset_max_error_m'] > .001


def test_authored_mount_check_remains_nominal_and_production_bounds_unavailable():
    model = mujoco.MjModel.from_xml_string('''<mujoco><worldbody>
      <body name="base"><geom type="sphere" size=".1"/>
      <camera name="camera" pos=".4 0 .05" quat="1 0 0 0"/>
      </body></worldbody></mujoco>''')
    mount = fixed_camera_mount(model, 0, model.body('base').id)
    np.testing.assert_allclose(mount[:3, 3], [.4, 0., .05], rtol=0, atol=1e-12)
    provider = DepthOnlyEvidenceProvider()
    seed = provider.observe(0., accepted=True, seeded=True, support_state='seeded')
    provider.observe(.1, accepted=True, seeded=False, support_state='unobservable_motion')
    later = provider.observe(.2, accepted=True, seeded=False, support_state='observable')
    assert seed.translation_bound_m is later.translation_bound_m is None
    assert later.history_lost and 'without_error_certificate' in seed.seed_provenance
