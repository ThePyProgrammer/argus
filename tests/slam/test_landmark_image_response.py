"""D14-5 fast seed decoding and fixed renderer-response characterization.

All rendering is isolated unit-test calibration work. Truth enters only these
scoring wrappers; production candidates retain unavailable metric bounds.
"""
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

from src.bridge.sensor_types import CameraIntrinsics
from src.slam.landmark_edges import EdgeRefinement
from src.slam.landmark_reference import LandmarkCandidate, estimate_rgb
from tests.slam.test_landmark_reference import POSES, panel_model, survey
from tests.slam.test_landmark_error_model import HIGH_INTRINSICS, NEW_RESERVED
from tests.slam.test_landmark_edges import EDGE_RESERVED, score_method


FAST_RESERVED = [
    ('reserved-fast-a', (.020, .035, .045), (.011, -.019, .014)),
    ('reserved-fast-b', (-.065, .025, -.015), (-.016, .023, -.020)),
]


def test_half_decode_maps_pixel_centers_and_uses_full_size_measurement(monkeypatch):
    import src.slam.landmark_edges as edges
    import src.slam.landmark_reference as reference
    small = (np.arange(64 * 64).reshape(64, 64) % 256).astype(np.uint8)
    gray = np.repeat(np.repeat(small, 2, axis=0), 2, axis=1)
    rgb = np.repeat(gray[:, :, None], 3, axis=2)
    half_corners = np.array([[10., 20.], [30., 20.], [30., 40.], [10., 40.]])
    expected = np.array([[20.5, 40.5], [60.5, 40.5], [60.5, 80.5], [20.5, 80.5]])
    seen = []
    class Detector:
        def detectMarkers(self, image):
            np.testing.assert_array_equal(image, small)
            return ([half_corners[None]], np.array([[0]]), [])
    def refine(image, corners):
        np.testing.assert_array_equal(image, gray)
        np.testing.assert_array_equal(corners, expected)
        seen.append(True)
        return EdgeRefinement(corners.copy(), 'test_only')
    def estimate(observations, surveyed, intrinsics, image_shape):
        np.testing.assert_array_equal(observations[0][1], expected)
        assert image_shape == (128, 128, 3)
        return LandmarkCandidate(None, 'test_only')
    monkeypatch.setattr(cv2.aruco, 'ArucoDetector', lambda *args, **kwargs: Detector())
    monkeypatch.setattr(edges, 'refine_marker_edges', refine)
    monkeypatch.setattr(reference, 'estimate_observations', estimate)
    result = estimate_rgb(rgb, survey(), CameraIntrinsics.from_fov(128, 128), corner_method='edge_lines_half')
    assert seen == [True]
    assert result.diagnostics['decode_scale'] == 2
    assert result.diagnostics['detection_image_shape'] == [64, 64]
    assert result.snapshot()['metric_status'] == 'unavailable'


def test_half_decode_refuses_odd_dimensions_and_unsupported_edges(monkeypatch):
    rgb = np.zeros((128, 129, 3), np.uint8)
    result = estimate_rgb(rgb, survey(), CameraIntrinsics.from_fov(129, 128), corner_method='edge_lines_half')
    assert result.pose is None and result.reason == 'half_decode_requires_even_dimensions'
    class Detector:
        def detectMarkers(self, gray):
            assert gray.shape == (64, 64)
            return ([np.array([[[0., 12.], [48., 12.], [48., 46.], [0., 46.]]])], np.array([[0]]), [])
    monkeypatch.setattr(cv2.aruco, 'ArucoDetector', lambda *args, **kwargs: Detector())
    result = estimate_rgb(np.full((128, 128, 3), 255, np.uint8), survey(),
                          CameraIntrinsics.from_fov(128, 128), corner_method='edge_lines_half')
    assert result.pose is None and result.reason == 'edge_refinement_unavailable'
    assert 'observed_corners' not in result.diagnostics
    assert result.snapshot()['metric_status'] == 'unavailable'


@pytest.mark.parametrize('identities,reason', [([], 'insufficient_distinct_landmarks'),
    ([49], 'unknown_landmark_id'), ([0, 0], 'duplicate_landmark_id')])
def test_half_decode_retains_id_refusals(monkeypatch, identities, reason):
    import src.slam.landmark_edges as edges
    corners = np.array([[[10., 10.], [40., 10.], [40., 40.], [10., 40.]]])
    class Detector:
        def detectMarkers(self, gray):
            return ([corners.copy() for _ in identities], np.array(identities).reshape(-1, 1), [])
    monkeypatch.setattr(cv2.aruco, 'ArucoDetector', lambda *args, **kwargs: Detector())
    monkeypatch.setattr(edges, 'refine_marker_edges', lambda image, points: EdgeRefinement(points, 'test_only'))
    result = estimate_rgb(np.zeros((128, 128, 3), np.uint8), survey(),
                          CameraIntrinsics.from_fov(128, 128), corner_method='edge_lines_half')
    assert result.pose is None and result.reason == reason


@pytest.fixture(scope='module')
def image_artifacts():
    path = os.environ.get('ARGUS_LANDMARK_IMAGE_ARTIFACTS')
    folder = None if path is None else Path(path)
    if folder is not None:
        folder.mkdir(parents=True, exist_ok=False)
    return folder


def rendered_frames(model, definitions):
    data = mujoco.MjData(model)
    with mujoco.Renderer(model, width=1920, height=1440) as renderer:
        for name, position, rotvec in definitions:
            model.cam_pos[0] = position
            quaternion = Rotation.from_rotvec(rotvec).as_quat()
            model.cam_quat[0] = quaternion[[3, 0, 1, 2]]
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera='camera')
            rgb = renderer.render().copy()
            truth = np.eye(4)
            truth[:3, 3] = data.cam_xpos[0]
            truth[:3, :3] = data.cam_xmat[0].reshape(3, 3)
            yield name, rgb, truth, int(renderer._mjr_context.offSamples)


def save_image(folder, name, rgb):
    if folder is not None:
        assert cv2.imwrite(str(folder/f'{name}.png'), cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))


def save_report(folder, name, report):
    if folder is not None:
        (folder/name).write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')


@pytest.fixture(scope='module')
def fast_report(image_artifacts):
    folder = None if image_artifacts is None else image_artifacts/'fast-decoding'
    if folder is not None:
        folder.mkdir()
    model, xml, assets = panel_model(1920, 1440)
    definitions = [*POSES, *NEW_RESERVED, *EDGE_RESERVED, *FAST_RESERVED]
    cases = []
    started = time.perf_counter()
    for index, (name, rgb, truth, samples) in enumerate(rendered_frames(model, definitions)):
        methods = ('edge_lines', 'edge_lines_half') if index % 2 == 0 else ('edge_lines_half', 'edge_lines')
        results, timings = {}, {method: [] for method in methods}
        for repetition in range(3):
            for method in methods:
                row = score_method(rgb, survey(), truth, method)
                timings[method].append(row['estimator_wall_s'])
                if repetition == 0:
                    results[method] = row
                else:
                    assert row['candidate'] == results[method]['candidate'], 'Nonrepeatable candidate diagnostics'
        for method in methods:
            results[method].update(estimator_calls_wall_s=timings[method],
                                   estimator_calls_over_10ms=sum(t > .010 for t in timings[method]))
        cases.append(dict(name=name, newly_reserved=name.startswith('reserved-fast'), method_order=list(methods),
                          actual_msaa=samples, rgb_sha256=hashlib.sha256(rgb.tobytes()).hexdigest(),
                          methods=[results['edge_lines'], results['edge_lines_half']]))
        save_image(folder, name, rgb)
    report = dict(kind='empirical_half_decoding_comparison', criteria_revision='275de81',
                  cases=cases, physical_trials=0, certified_pose_bounds=None,
                  scene_sha256=hashlib.sha256(xml.encode()).hexdigest(),
                  texture_sha256={key: hashlib.sha256(value).hexdigest() for key, value in assets.items()},
                  versions=dict(opencv=cv2.__version__, mujoco=mujoco.__version__),
                  elapsed_wall_s=time.perf_counter() - started)
    save_report(folder, 'fast-decoding-report.json', report)
    return report


def test_frozen_fast_comparison_retains_all_cases_and_timings(fast_report):
    assert len(fast_report['cases']) == 12
    assert sum(case['newly_reserved'] for case in fast_report['cases']) == 2
    for case in fast_report['cases']:
        full, half = case['methods']
        assert full['smoke_passed'], case
        for row in (full, half):
            assert len(row['estimator_calls_wall_s']) == 3
            assert row['candidate']['metric_status'] == 'unavailable'
            if row['candidate']['candidate_world_from_camera'] is not None:
                assert row['smoke_passed'], row
                assert row['scored_corner_count'] >= 12
            else:
                assert row['method'] == 'edge_lines_half'
                assert row['scored_corner_count'] == 0


@pytest.fixture(scope='module')
def response_report(image_artifacts):
    folder = None if image_artifacts is None else image_artifacts/'renderer-response'
    if folder is not None:
        folder.mkdir()
    settings = []
    started = time.perf_counter()
    for marker_pixels in (128, 512):
        for requested_msaa in (0, 4):
            model, xml, assets = panel_model(1920, 1440, marker_pixels=marker_pixels, offsamples=requested_msaa)
            setting_folder = None if folder is None else folder/f'tex-{marker_pixels}-msaa-{requested_msaa}'
            if setting_folder is not None:
                setting_folder.mkdir()
            definitions = []
            labels = {}
            for angle_index, angle in enumerate((0., .02, .12)):
                for step in range(16):
                    phase = step / 16
                    name = f'angle-{angle_index}-phase-{step:02d}'
                    labels[name] = dict(rotation_rad=angle, reference_phase_px=phase)
                    definitions.append((name, (phase * 2 / HIGH_INTRINSICS.fx,
                                               phase * 2 / HIGH_INTRINSICS.fy, 0.), (0., 0., angle)))
            cases = []
            for name, rgb, truth, actual_msaa in rendered_frames(model, definitions):
                row = score_method(rgb, survey(), truth, 'edge_lines')
                cases.append(dict(name=name, **labels[name], actual_msaa=actual_msaa,
                                  rgb_sha256=hashlib.sha256(rgb.tobytes()).hexdigest(), result=row))
                save_image(setting_folder, name, rgb)
            setting = dict(marker_pixels=marker_pixels, requested_msaa=requested_msaa,
                           texture_widths=model.tex_width.tolist(), texture_heights=model.tex_height.tolist(),
                           cases=cases, scene_sha256=hashlib.sha256(xml.encode()).hexdigest(),
                           texture_sha256={key: hashlib.sha256(value).hexdigest() for key, value in assets.items()})
            settings.append(setting)
            save_report(setting_folder, 'response-report.json', setting)
    report = dict(kind='empirical_renderer_response_sweep', criteria_revision='275de81', settings=settings,
                  physical_trials=0, certified_corner_bounds=None, certified_pose_bounds=None,
                  primary_renderer_source='https://github.com/google-deepmind/mujoco/blob/3.6.0/src/render/classic/render_context.c#L1251',
                  versions=dict(opencv=cv2.__version__, mujoco=mujoco.__version__),
                  elapsed_wall_s=time.perf_counter() - started)
    save_report(folder, 'renderer-response-report.json', report)
    return report


def test_renderer_response_sweep_reports_all_settings_frames_and_rejections(response_report):
    assert len(response_report['settings']) == 4
    assert sum(len(setting['cases']) for setting in response_report['settings']) == 192
    for setting in response_report['settings']:
        assert len(setting['cases']) == 48
        assert setting['texture_widths'] == [setting['marker_pixels'] * 3 // 2] * 4
        assert setting['texture_widths'] == setting['texture_heights']
        for case in setting['cases']:
            result = case['result']
            assert result['candidate']['metric_status'] == 'unavailable'
            if result['candidate']['candidate_world_from_camera'] is not None:
                assert result['scored_corner_count'] >= 12
                assert result['corner_requirement_exceedances'] is not None
            else:
                assert result['scored_corner_count'] == 0
                assert result['candidate']['reason'] == 'edge_refinement_unavailable'
