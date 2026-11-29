"""D14-4 known-image-model tests and frozen RGB edge-method comparison."""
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

from src.slam.landmark_edges import refine_marker_edges
from src.slam.landmark_reference import estimate_rgb, ray_error_requirements
from tests.slam.test_landmark_reference import POSES, panel_model, pose_errors, project, survey
from tests.slam.test_landmark_error_model import (
    HIGH_INTRINSICS, NEW_RESERVED, acquisition_requirements, normalized_rays,
)


EDGE_RESERVED = [
    ('reserved-edge-a', (.025, -.015, .035), (.009, -.016, .019)),
    ('reserved-edge-b', (-.055, .045, -.025), (-.013, .024, -.018)),
]


def area_rectangle(phase=0., *, left=28., top=24., right=96., bottom=92.):
    corners = np.array([[left, top], [right, top], [right, bottom], [left, bottom]]) + phase
    y, x = np.indices((128, 128))
    width = np.maximum(0., np.minimum(x + .5, right + phase) - np.maximum(x - .5, left + phase))
    height = np.maximum(0., np.minimum(y + .5, bottom + phase) - np.maximum(y - .5, top + phase))
    return np.rint(255 * (1 - width * height)).astype(np.uint8), corners


@pytest.mark.parametrize('phase', [0., 1/8, 3/8, 5/8, 7/8])
def test_known_pixel_area_model_refines_rectangle_phase(phase):
    image, truth = area_rectangle(phase)
    seeds = truth + [.2, -.15]  # Euclidean seed displacement exactly 0.25 px.
    result = refine_marker_edges(image, seeds)
    assert result.corners is not None, result.reason
    assert np.linalg.norm(result.corners - truth, axis=1).max() <= .01
    assert result.diagnostics['accuracy_bound_px'] is None
    assert result.diagnostics['image_formation_provenance'] == 'not_available'


def test_point_sampled_raster_cannot_certify_point1_pixel_edges():
    # An explicitly synthetic alternative image model: each pixel records only
    # whether its integer-center point is inside the rectangle. No assertion
    # is made that this is MuJoCo's texture/raster response.
    y, x = np.indices((128, 128))
    pictures = []
    for phase in (.1, .8):
        inside = ((x >= 28 + phase) & (x <= 96 + phase)
                  & (y >= 24 + phase) & (y <= 92 + phase))
        pictures.append(np.where(inside, 0, 255).astype(np.uint8))
    np.testing.assert_array_equal(*pictures)
    assert np.linalg.norm([.7, .7]) > 2 * .10


def test_unsupported_images_geometry_and_clipped_profiles_are_rejected():
    image, corners = area_rectangle()
    clipped, clipped_corners = area_rectangle(left=1.)
    low_contrast = np.where(image == 0, 120, 160).astype(np.uint8)
    inconsistent = image.copy()
    inconsistent[25:27, 40:85] = 255
    for gray, seeds in [
        (np.full_like(image, 255), corners), (low_contrast, corners),
        (clipped, clipped_corners), (image.astype(float), corners),
        (image, np.zeros((4, 2))), (image, corners[[0, 2, 1, 3]]),
        (image, [[float('nan'), 0.]] * 4), (image, [[1e308, 1e308]] * 4),
        (image, [[0., 0.]]),
        (inconsistent, corners),
    ]:
        result = refine_marker_edges(gray, seeds)
        assert result.corners is None, result.reason
        assert result.diagnostics['accuracy_bound_px'] is None


def test_failed_opt_in_refinement_has_no_seed_fallback(monkeypatch):
    image, corners = area_rectangle()
    rgb = np.repeat(image[:, :, None], 3, axis=2)
    # Inject a decoded marker with clipped edge support. This checks refusal,
    # not real detector performance or decoding correctness.
    class Detector:
        def detectMarkers(self, gray):
            return ([np.array([[[1., 24.], [96., 24.], [96., 92.], [1., 92.]]])],
                    np.array([[0]]), [])
    monkeypatch.setattr(cv2.aruco, 'ArucoDetector', lambda *args, **kwargs: Detector())
    from src.bridge.sensor_types import CameraIntrinsics
    intrinsics = CameraIntrinsics.from_fov(128, 128)
    result = estimate_rgb(rgb, survey(), intrinsics, corner_method='edge_lines')
    assert result.pose is None and result.reason == 'edge_refinement_unavailable'
    assert result.diagnostics['failed_marker_id'] == 0
    assert result.snapshot()['metric_status'] == 'unavailable'
    assert 'observed_corners' not in result.diagnostics
    assert estimate_rgb(rgb, survey(), intrinsics, corner_method='unknown').reason == 'invalid_corner_method'


def score_method(rgb, surveyed, truth, method):
    started = time.perf_counter()
    candidate = estimate_rgb(rgb, surveyed, HIGH_INTRINSICS, corner_method=method)
    duration = time.perf_counter() - started
    translation, attitude = (None, None) if candidate.pose is None else pose_errors(candidate.pose, truth)
    deltas, ray_errors, ray_limits = [], [], []
    for identity, pixels in candidate.diagnostics.get('observed_corners', {}).items():
        pixels = np.asarray(pixels)
        actual = project(truth, surveyed[int(identity)], HIGH_INTRINSICS)
        deltas.extend(pixels - actual)
        ray_errors.extend(np.linalg.norm(normalized_rays(pixels, HIGH_INTRINSICS)
                                         - normalized_rays(actual, HIGH_INTRINSICS), axis=1))
        ray_limits.extend(ray_error_requirements(pixels, HIGH_INTRINSICS,
                                                acquisition_requirements(HIGH_INTRINSICS))['ray_error_per_corner'])
    deltas, ray_errors, ray_limits = np.asarray(deltas), np.asarray(ray_errors), np.asarray(ray_limits)
    errors = np.linalg.norm(deltas, axis=1) if len(deltas) else np.array([])
    return dict(method=method, candidate=candidate.snapshot(), estimator_wall_s=duration,
                estimator_over_10ms=duration > .010, translation_error_m=translation, attitude_error_rad=attitude,
                pose_target_passed=translation is not None and translation <= .002 and attitude <= .0005,
                smoke_passed=translation is not None and translation <= .025 and attitude <= .020,
                scored_corner_count=len(errors), corner_error_vectors_px=deltas.tolist(),
                corner_errors_px=errors.tolist(),
                max_corner_error_px=None if not len(errors) else float(errors.max()),
                mean_corner_bias_px=None if not len(errors) else deltas.mean(axis=0).tolist(),
                corner_requirement_exceedances=None if not len(errors) else int(np.count_nonzero(errors > .10)),
                ray_errors=ray_errors.tolist(), ray_limits=ray_limits.tolist(),
                ray_requirement_exceedances=None if not len(errors) else int(np.count_nonzero(ray_errors > ray_limits)))


@pytest.fixture(scope='module')
def comparison_report():
    path = os.environ.get('ARGUS_LANDMARK_EDGE_ARTIFACTS')
    folder = None if path is None else Path(path)
    if folder is not None:
        folder.mkdir(parents=True, exist_ok=False)
    model, xml, assets = panel_model(1920, 1440)
    data = mujoco.MjData(model)
    surveyed = survey()
    cases = []
    started = time.perf_counter()
    origin_rgb = origin_truth = None
    with mujoco.Renderer(model, width=1920, height=1440) as renderer:
        for name, position, rotvec in [*POSES, *NEW_RESERVED, *EDGE_RESERVED]:
            model.cam_pos[0] = position
            quaternion = Rotation.from_rotvec(rotvec).as_quat()
            model.cam_quat[0] = quaternion[[3, 0, 1, 2]]
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera='camera')
            rgb = renderer.render().copy()
            # Score truth is never passed into either image estimator. It is
            # passed to this test's scoring wrapper only, as an offline label.
            truth = np.eye(4)
            truth[:3, 3] = data.cam_xpos[0]
            truth[:3, :3] = data.cam_xmat[0].reshape(3, 3)
            cases.append(dict(name=name, newly_reserved=name.startswith('reserved-edge'),
                              rgb_sha256=hashlib.sha256(rgb.tobytes()).hexdigest(),
                              methods=[score_method(rgb, surveyed, truth, method)
                                       for method in ('subpix', 'edge_lines')]))
            if origin_rgb is None:
                origin_rgb, origin_truth = rgb, truth
            if folder is not None:
                assert cv2.imwrite(str(folder/f'{name}.png'), cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
    from dataclasses import replace
    controls = []
    for name, wrong_survey, intrinsics, truth in [
        ('wrong_room_6m', {key: points + [6., 0., 0.] for key, points in surveyed.items()}, HIGH_INTRINSICS, origin_truth),
        ('frozen_rgb', surveyed, HIGH_INTRINSICS, _authored_pose(POSES[1][1], POSES[1][2])),
        ('principal_point_2px', surveyed, replace(HIGH_INTRINSICS, cx=HIGH_INTRINSICS.cx + 2.), origin_truth),
    ]:
        candidate = estimate_rgb(origin_rgb, wrong_survey, intrinsics, corner_method='edge_lines')
        translation, attitude = (None, None) if candidate.pose is None else pose_errors(candidate.pose, truth)
        controls.append(dict(name=name, candidate=candidate.snapshot(), translation_error_m=translation,
                             attitude_error_rad=attitude))
    report = dict(kind='empirical_edge_corner_comparison', criteria_revision='b93ee48', physical_trials=0,
                  certified_corner_bounds=None, certified_pose_bounds=None, cases=cases, negative_controls=controls,
                  scene_sha256=hashlib.sha256(xml.encode()).hexdigest(),
                  texture_sha256={key: hashlib.sha256(value).hexdigest() for key, value in assets.items()},
                  versions=dict(opencv=cv2.__version__, mujoco=mujoco.__version__),
                  elapsed_wall_s=time.perf_counter() - started)
    if folder is not None:
        (folder/'edge-comparison-report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
    return report


def _authored_pose(position, rotvec):
    result = np.eye(4)
    result[:3, 3] = position
    result[:3, :3] = Rotation.from_rotvec(rotvec).as_matrix()
    return result


def test_frozen_comparison_reports_every_acceptance_or_rejection(comparison_report):
    assert len(comparison_report['cases']) == 10
    assert sum(row['newly_reserved'] for row in comparison_report['cases']) == 2
    for case in comparison_report['cases']:
        baseline, edge = case['methods']
        assert baseline['smoke_passed'], case
        for row in (baseline, edge):
            assert row['candidate']['metric_status'] == 'unavailable'
            assert row['candidate']['translation_bound_m'] is None
            if row['candidate']['candidate_world_from_camera'] is not None:
                assert row['smoke_passed'], row
                assert row['scored_corner_count'] >= 12
                assert row['corner_requirement_exceedances'] is not None
                assert row['ray_requirement_exceedances'] is not None
            else:
                assert row['method'] == 'edge_lines'
                assert row['candidate']['reason'] == 'edge_refinement_unavailable'
    for row in comparison_report['negative_controls']:
        assert row['candidate']['metric_status'] == 'unavailable'
        if row['candidate']['candidate_world_from_camera'] is not None:
            assert row['translation_error_m'] > .002 or row['attitude_error_rad'] > .0005
