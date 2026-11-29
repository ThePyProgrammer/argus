"""D14-7 analytic/SVD TLS equivalence and fixed same-image evaluation."""
import hashlib
import os
from pathlib import Path
import time

import cv2
import mujoco
import numpy as np
import pytest

from src.slam.landmark_edges import _normal_and_spread, refine_marker_edges
from src.slam.landmark_reference import estimate_rgb
from src.bridge.sensor_types import CameraIntrinsics
from tests.slam.test_landmark_reference import POSES, panel_model, pose_errors, survey
from tests.slam.test_landmark_error_model import NEW_RESERVED
from tests.slam.test_landmark_edges import EDGE_RESERVED, area_rectangle, score_method
from tests.slam.test_landmark_image_response import FAST_RESERVED, rendered_frames, save_image, save_report
from tests.slam.test_landmark_oblique_performance import OBLIQUE_RESERVED, cv_workers


TLS_RESERVED = [
    ('reserved-tls-a', (.055, -.025, .030), (.031, -.027, .017)),
    ('reserved-tls-b', (-.035, .040, -.045), (-.029, .030, -.022)),
]


@pytest.mark.parametrize('angle', [0., .1, .7, np.pi / 2, -1.3])
@pytest.mark.parametrize('noise', [0., .03])
def test_analytic_and_svd_tls_normals_spread_and_residual_are_equivalent(angle, noise):
    coordinate = np.linspace(-50., 50., 128)
    axis = np.array([np.cos(angle), np.sin(angle)])
    perpendicular = np.array([-axis[1], axis[0]])
    for origin in ([0., 0.], [1e5, -2e5]):
        points = (np.asarray(origin) + coordinate[:, None] * axis
                  + noise * np.sin(coordinate)[:, None] * perpendicular)
        centered = points - points.mean(axis=0)
        normal_a, spread_a = _normal_and_spread(centered, 'svd')
        normal_b, spread_b = _normal_and_spread(centered, 'analytic')
        if normal_a @ normal_b < 0:
            normal_b = -normal_b
        np.testing.assert_allclose(normal_a, normal_b, atol=1e-10, rtol=0.)
        assert abs(spread_a - spread_b) <= 1e-8
        np.testing.assert_allclose(centered @ normal_a, centered @ normal_b, atol=1e-8, rtol=0.)


@pytest.mark.parametrize('phase', [0., 1/8, 3/8, 5/8, 7/8])
def test_analytic_corner_fit_matches_svd_and_known_area_model(phase):
    image, truth = area_rectangle(phase)
    seeds = truth + [.2, -.15]
    svd = refine_marker_edges(image, seeds)
    analytic = refine_marker_edges(image, seeds, line_fit='analytic')
    assert svd.corners is not None and analytic.corners is not None
    np.testing.assert_allclose(analytic.corners, svd.corners, atol=1e-8, rtol=0.)
    assert np.linalg.norm(analytic.corners - truth, axis=1).max() <= .01
    assert analytic.diagnostics['accuracy_bound_px'] is None


def test_invalid_fit_and_unsupported_input_are_refused_without_lowered_checks():
    image, seeds = area_rectangle()
    assert refine_marker_edges(image, seeds, line_fit='unknown').reason == 'invalid_line_fit_method'
    for gray, corners in [(np.full_like(image, 255), seeds),
                          (image, np.zeros((4, 2))), (image, seeds[[0, 2, 1, 3]])]:
        first = refine_marker_edges(gray, corners)
        second = refine_marker_edges(gray, corners, line_fit='analytic')
        assert first.corners is second.corners is None
        assert first.reason == second.reason


def test_analytic_half_path_refuses_unsupported_edge_without_seed_fallback(monkeypatch):
    class Detector:
        def detectMarkers(self, gray):
            return ([np.array([[[0., 12.], [48., 12.], [48., 46.], [0., 46.]]])], np.array([[0]]), [])
    monkeypatch.setattr(cv2.aruco, 'ArucoDetector', lambda *args, **kwargs: Detector())
    result = estimate_rgb(np.full((128, 128, 3), 255, np.uint8), survey(),
                          CameraIntrinsics.from_fov(128, 128), corner_method='edge_lines_half_tls')
    assert result.pose is None and result.reason == 'edge_refinement_unavailable'
    assert result.snapshot()['metric_status'] == 'unavailable'
    assert 'observed_corners' not in result.diagnostics


def assert_method_equivalence(first, second):
    a, b = first['candidate'], second['candidate']
    assert a['reason'] == b['reason']
    observations_a = a['diagnostics'].get('observed_corners', {})
    observations_b = b['diagnostics'].get('observed_corners', {})
    assert observations_a.keys() == observations_b.keys()
    for identity in observations_a:
        np.testing.assert_allclose(observations_a[identity], observations_b[identity], atol=1e-8, rtol=0.)
    if a['candidate_world_from_camera'] is None:
        assert b['candidate_world_from_camera'] is None
    else:
        translation, attitude = pose_errors(np.asarray(a['candidate_world_from_camera']),
                                             np.asarray(b['candidate_world_from_camera']))
        assert translation <= 1e-10 and attitude <= 1e-10


@pytest.fixture(scope='module')
def tls_report():
    path = os.environ.get('ARGUS_LANDMARK_TLS_ARTIFACTS')
    folder = None if path is None else Path(path)
    if folder is not None:
        folder.mkdir(parents=True, exist_ok=False)
    model, xml, assets = panel_model(1920, 1440, marker_pixels=512)
    definitions = [*POSES, *NEW_RESERVED, *EDGE_RESERVED, *FAST_RESERVED, *OBLIQUE_RESERVED, *TLS_RESERVED]
    cases = []
    initial_workers = cv2.getNumThreads()
    started = time.perf_counter()
    with cv_workers(16) as actual_workers:
        for index, (name, rgb, truth, msaa) in enumerate(rendered_frames(model, definitions)):
            methods = ['edge_lines_half', 'edge_lines_half_tls']
            if index % 2:
                methods.reverse()
            results, times = {}, {method: [] for method in methods}
            repeatable = {method: True for method in methods}
            for repetition in range(3):
                for method in methods:
                    row = score_method(rgb, survey(), truth, method)
                    times[method].append(row['estimator_wall_s'])
                    if repetition == 0:
                        results[method] = row
                    else:
                        repeatable[method] &= row['candidate'] == results[method]['candidate']
            for method in methods:
                results[method].update(estimator_calls_wall_s=times[method],
                                       estimator_calls_over_10ms=sum(t > .010 for t in times[method]),
                                       repeated_output_identical=repeatable[method])
            equivalent, failure = True, None
            try:
                assert_method_equivalence(results['edge_lines_half'], results['edge_lines_half_tls'])
            except AssertionError as error:
                equivalent, failure = False, str(error)
            cases.append(dict(name=name, newly_reserved=name.startswith('reserved-tls'),
                              method_order=methods, actual_workers=actual_workers, actual_msaa=msaa,
                              numerically_equivalent=equivalent, equivalence_failure=failure,
                              rgb_sha256=hashlib.sha256(rgb.tobytes()).hexdigest(),
                              methods=[results['edge_lines_half'], results['edge_lines_half_tls']]))
            save_image(folder, name, rgb)
    assert cv2.getNumThreads() == initial_workers
    report = dict(kind='empirical_equivalent_analytic_tls_comparison', criteria_revision='2a52bbe',
                  physical_trials=0, certified_corner_bounds=None, certified_pose_bounds=None,
                  startup_workers=initial_workers, restored_workers=cv2.getNumThreads(), cases=cases,
                  scene_sha256=hashlib.sha256(xml.encode()).hexdigest(),
                  texture_sha256={key: hashlib.sha256(value).hexdigest() for key, value in assets.items()},
                  versions=dict(opencv=cv2.__version__, mujoco=mujoco.__version__),
                  elapsed_wall_s=time.perf_counter() - started)
    save_report(folder, 'tls-comparison-report.json', report)
    return report


def test_frozen_tls_comparison_retains_every_case_and_accuracy_timing_result(tls_report):
    assert len(tls_report['cases']) == 16
    assert sum(c['newly_reserved'] for c in tls_report['cases']) == 2
    assert tls_report['startup_workers'] == tls_report['restored_workers']
    for case in tls_report['cases']:
        assert case['numerically_equivalent'], case
        for result in case['methods']:
            assert result['repeated_output_identical'], result
            assert len(result['estimator_calls_wall_s']) == 3
            assert result['candidate']['metric_status'] == 'unavailable'
            assert result['candidate']['translation_bound_m'] is None
            if result['candidate']['candidate_world_from_camera'] is not None:
                assert result['smoke_passed'], result
                assert result['scored_corner_count'] >= 12
            else:
                assert result['scored_corner_count'] == 0
