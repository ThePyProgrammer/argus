"""D14-3 conditional error requirements and predeclared unit-test renders."""
from dataclasses import replace
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import time

import cv2
import mujoco
import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from src.bridge.sensor_types import CameraIntrinsics
from src.slam.landmark_reference import (
    RayErrorAssumptions, SurveyErrorAssumptions, ray_error_requirements,
    survey_error_requirements, estimate_rgb, estimate_observations,
)
from tests.slam.test_landmark_reference import POSES, panel_model, pose, pose_errors, project, survey


HIGH_INTRINSICS = CameraIntrinsics.from_fov(1920, 1440, 70.)
NEW_RESERVED = [
    ('reserved-new-a', (.035, .025, .02), (.012, -.018, .022)),
    ('reserved-new-b', (-.045, -.035, -.03), (-.017, .021, -.012)),
]


def acquisition_requirements(intrinsics):
    return RayErrorAssumptions(.10, .02, .02, intrinsics.fx * 1e-5,
                               intrinsics.fy * 1e-5, 1e-5, 1e-12)


def normalized_rays(pixels, intrinsics):
    return np.column_stack(((pixels - [intrinsics.cx, intrinsics.cy])
                            / [intrinsics.fx, intrinsics.fy], np.ones(len(pixels))))


def test_joint_ray_inequality_encloses_simultaneous_shared_calibration_errors():
    intrinsics = CameraIntrinsics.from_fov(640, 480)
    pixels = np.array([[0., 0.], [639., 0.], [0., 479.], [639., 479.], [319.5, 239.5]])
    assumed = acquisition_requirements(intrinsics)
    bounds = np.array(ray_error_requirements(pixels, intrinsics, assumed)['ray_error_per_corner'])
    nominal = normalized_rays(pixels, intrinsics)
    # Shared focal/principal errors perturb every corner together. Detector
    # perturbations lie on a 0.10 px Euclidean circle, not a statistical draw.
    for signs in itertools.product((-1., 1.), repeat=4):
        actual_intrinsics = replace(intrinsics,
            fx=intrinsics.fx + signs[0] * assumed.focal_x_error_px,
            fy=intrinsics.fy + signs[1] * assumed.focal_y_error_px,
            cx=intrinsics.cx + signs[2] * assumed.principal_x_error_px,
            cy=intrinsics.cy + signs[3] * assumed.principal_y_error_px)
        for angle in np.arange(8) * np.pi / 4:
            observed = pixels + .1 * np.array([np.cos(angle), np.sin(angle)])
            actual = normalized_rays(observed, actual_intrinsics)
            # Add a normalized-ray distortion vector in the error direction.
            difference = actual - nominal
            difference += (assumed.distortion_ray_error * difference
                           / np.linalg.norm(difference, axis=1)[:, None])
            assert (np.linalg.norm(difference, axis=1) <= bounds + 1e-12).all()


def test_survey_model_encloses_common_rigid_error_and_local_error():
    points = np.concatenate(list(survey().values()))
    assumed = SurveyErrorAssumptions(.0001, .0005, .0001, (.1, -.2, .3))
    bounds = np.array(survey_error_requirements(points, assumed)['point_error_per_corner_m'])
    for axis in np.vstack((np.eye(3), -np.eye(3))):
        rotation = Rotation.from_rotvec(axis * assumed.common_attitude_rad).as_matrix()
        actual = (points - assumed.origin) @ rotation.T + assumed.origin
        actual += axis * (assumed.common_translation_m + assumed.local_error_m)
        assert (np.linalg.norm(actual - points, axis=1) <= bounds + 1e-12).all()
    # Repeating a common bias never changes its contribution or its envelope.
    repeated = np.tile(points[0], (100, 1))
    repeated_bounds = survey_error_requirements(repeated, assumed)['point_error_per_corner_m']
    assert repeated_bounds == [bounds[0]] * 100


@pytest.mark.parametrize('bad', [True, -1., float('nan'), float('inf')])
def test_malformed_assumptions_are_rejected(bad):
    with pytest.raises(ValueError):
        replace(acquisition_requirements(HIGH_INTRINSICS), corner_error_px=bad)
    with pytest.raises(ValueError):
        SurveyErrorAssumptions(.0001, bad, .0001)


def test_bad_focal_intervals_points_and_origins_are_rejected():
    nominal = acquisition_requirements(HIGH_INTRINSICS)
    for value in (HIGH_INTRINSICS.fx, HIGH_INTRINSICS.fx * 1.1):
        with pytest.raises(ValueError):
            ray_error_requirements([[0., 0.]], HIGH_INTRINSICS, replace(nominal, focal_x_error_px=value))
    for pixels in ([[float('nan'), 0.]], [[1920., 0.]], [[-1., 0.]], [], [1., 2.]):
        with pytest.raises(ValueError):
            ray_error_requirements(pixels, HIGH_INTRINSICS, nominal)
    with pytest.raises(ValueError):
        SurveyErrorAssumptions(0., 0., math.pi + .001)
    with pytest.raises(ValueError):
        SurveyErrorAssumptions(0., 0., 0., (0., float('nan'), 0.))
    with pytest.raises(ValueError):
        survey_error_requirements([[0., float('inf'), 0.]], SurveyErrorAssumptions(0., 0., 0.))


def resolution_requirements_and_witnesses():
    requirements, witnesses = [], []
    world = np.concatenate(list(survey().values()))
    for width, height in ((640, 480), (1920, 1440)):
        intrinsics = CameraIntrinsics.from_fov(width, height, 70.)
        probes = np.array([[0., 0.], [width - 1., 0.], [0., height - 1.],
                           [width - 1., height - 1.], [intrinsics.cx, intrinsics.cy]])
        result = ray_error_requirements(probes, intrinsics, acquisition_requirements(intrinsics))
        requirements.append(dict(width=width, height=height, requirements=result,
                                 ray_target_compatible=max(result['ray_error_per_corner']) <= .0002))
        first = project(np.eye(4), world, intrinsics)
        for name, other in [('translation', pose((.0042, 0., 0.))),
                            ('attitude', pose(rotvec=(0., .0011, 0.)))]:
            second = project(other, world, intrinsics)
            midpoint = (first + second) / 2
            radius = float(max(np.linalg.norm(first - midpoint, axis=1).max(),
                               np.linalg.norm(second - midpoint, axis=1).max()))
            translation, attitude = pose_errors(np.eye(4), other)
            witnesses.append(dict(width=width, name=name, translation_separation_m=translation,
                                  attitude_separation_rad=attitude, required_midpoint_radius_px=radius,
                                  compatible_with_1px=radius <= 1., compatible_with_point1px=radius <= .1))
    return requirements, witnesses


def test_model_outputs_are_requirements_with_unavailable_pose_evidence():
    requirements, witnesses = resolution_requirements_and_witnesses()
    assert len(requirements) == 2 and len(witnesses) == 4
    for row in requirements:
        result = row['requirements']
        assert result['metric_status'] == 'unavailable'
        assert result['calibration_provenance'] == 'not_available'
        assert result['translation_bound_m'] is result['attitude_bound_rad'] is None
        json.dumps(result, allow_nan=False)


@pytest.fixture(scope='module')
def higher_resolution_report():
    path = os.environ.get('ARGUS_LANDMARK_MODEL_ARTIFACTS')
    folder = None if path is None else Path(path)
    if folder is not None:
        folder.mkdir(parents=True, exist_ok=False)
    model, xml, assets = panel_model(1920, 1440)
    data = mujoco.MjData(model)
    assumed = acquisition_requirements(HIGH_INTRINSICS)
    world = survey()
    rows = []
    started = time.perf_counter()
    with mujoco.Renderer(model, width=1920, height=1440) as renderer:
        for name, position, rotvec in [*POSES, *NEW_RESERVED]:
            model.cam_pos[0] = position
            quaternion = Rotation.from_rotvec(rotvec).as_quat()
            model.cam_quat[0] = quaternion[[3, 0, 1, 2]]
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera='camera')
            rgb = renderer.render().copy()
            estimate_started = time.perf_counter()
            candidate = estimate_rgb(rgb, world, HIGH_INTRINSICS)
            estimate_wall = time.perf_counter() - estimate_started
            # Truth enters scoring only after the RGB-only estimate is complete.
            truth = np.eye(4)
            truth[:3, 3] = data.cam_xpos[0]
            truth[:3, :3] = data.cam_xmat[0].reshape(3, 3)
            translation, attitude = (None, None) if candidate.pose is None else pose_errors(candidate.pose, truth)
            measured_pixels, true_pixels = [], []
            for identity, pixels in candidate.diagnostics.get('observed_corners', {}).items():
                measured_pixels.extend(pixels)
                true_pixels.extend(project(truth, world[int(identity)], HIGH_INTRINSICS))
            measured_pixels, true_pixels = np.asarray(measured_pixels), np.asarray(true_pixels)
            if len(measured_pixels):
                pixel_errors = np.linalg.norm(measured_pixels - true_pixels, axis=1)
                ray_errors = np.linalg.norm(normalized_rays(measured_pixels, HIGH_INTRINSICS)
                                            - normalized_rays(true_pixels, HIGH_INTRINSICS), axis=1)
                ray_limits = ray_error_requirements(measured_pixels, HIGH_INTRINSICS, assumed)['ray_error_per_corner']
                pixel_failures = int(np.count_nonzero(pixel_errors > .1))
                ray_failures = int(np.count_nonzero(ray_errors > ray_limits))
            else:
                pixel_errors, ray_errors, ray_limits = [], [], []
                pixel_failures = ray_failures = None
            rows.append(dict(name=name, reserved_new=name.startswith('reserved-new'),
                             candidate=candidate.snapshot(), translation_error_m=translation,
                             attitude_error_rad=attitude, estimator_wall_s=estimate_wall,
                             smoke_passed=translation is not None and translation <= .025 and attitude <= .020,
                             pose_target_passed=translation is not None and translation <= .002 and attitude <= .0005,
                             detected_corner_count=len(measured_pixels), pixel_errors=pixel_errors.tolist() if len(pixel_errors) else [],
                             ray_errors=ray_errors.tolist() if len(ray_errors) else [], ray_limits=ray_limits,
                             corner_requirement_exceedances=pixel_failures, ray_requirement_exceedances=ray_failures,
                             rgb_sha256=hashlib.sha256(rgb.tobytes()).hexdigest()))
            if folder is not None:
                assert cv2.imwrite(str(folder/f'{name}.png'), cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
    requirements, witnesses = resolution_requirements_and_witnesses()
    common_transform = pose((.005, 0., 0.), (0., 0., .001))
    biased_survey = {key: corners @ common_transform[:3, :3].T + common_transform[:3, 3]
                     for key, corners in world.items()}
    observations = [(key, project(np.eye(4), corners, HIGH_INTRINSICS)) for key, corners in world.items()]
    biased = estimate_observations(observations, biased_survey, HIGH_INTRINSICS, (1440, 1920))
    bias_translation, bias_attitude = (None, None) if biased.pose is None else pose_errors(biased.pose, np.eye(4))
    report = dict(kind='conditional_requirements_and_empirical_resolution_experiment', criteria_revision='6201e79',
                  certified_pose_bounds=None, physical_trials=0, cases=rows,
                  ray_requirements= requirements, midpoint_witnesses=witnesses,
                  survey_requirements=survey_error_requirements(np.concatenate(list(world.values())),
                      SurveyErrorAssumptions(.0001, .0005, .0001)),
                  shared_survey_bias_control=dict(candidate=biased.snapshot(), translation_error_m=bias_translation,
                                                  attitude_error_rad=bias_attitude),
                  scene_sha256=hashlib.sha256(xml.encode()).hexdigest(),
                  texture_sha256={key: hashlib.sha256(value).hexdigest() for key, value in assets.items()},
                  versions=dict(mujoco=mujoco.__version__, opencv=cv2.__version__),
                  elapsed_wall_s=time.perf_counter() - started)
    if folder is not None:
        (folder/'joint-error-report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
    return report


def test_frozen_resolution_experiment_reports_all_targets_and_retains_unavailability(higher_resolution_report):
    report = higher_resolution_report
    assert len(report['cases']) == 8
    assert sum(row['reserved_new'] for row in report['cases']) == 2
    for row in report['cases']:
        assert row['smoke_passed'], row
        assert row['candidate']['metric_status'] == 'unavailable'
        assert row['detected_corner_count'] >= 12
        assert row['corner_requirement_exceedances'] is not None
        assert row['ray_requirement_exceedances'] is not None
    # Useful pose and acquisition-premise outcomes are measured, not required
    # to pass this reporting test. The fixed targets are never widened.
    control = report['shared_survey_bias_control']
    assert control['translation_error_m'] == pytest.approx(.005, abs=1e-8)
    assert control['attitude_error_rad'] == pytest.approx(.001, abs=1e-8)
    # SQPnP is a numerical candidate solver, not exact gauge algebra. Apply the
    # frozen all-corner 2 px screen rather than an additional unfrozen 1e-6 px
    # solver precision target. The actual residual is retained in the report.
    assert control['candidate']['diagnostics']['max_reprojection_px'] <= 2.
    assert control['candidate']['metric_status'] == 'unavailable'
