"""D14-16 exact subcomponent checks; no live exploration or GPU render."""
from dataclasses import replace
from fractions import Fraction
import hashlib
import inspect
import json
import os
from pathlib import Path
from types import SimpleNamespace

import mujoco
import numpy as np
import pytest

from src.bridge.sensor_types import CameraIntrinsics
from src.slam.simulator_sensor_bounds import (
    classic_depth_coefficients, depth_conversion_budget, ideal_frustum_ray_budget,
)


PAIRS = ((.01, 10.), (.1, 20.), (.005, 50.))
DELTAS = (0., 2. ** -24, 2. ** -20)
REVIEWED_RENDERER_SHA256 = 'c2b792bec4e0072cced1f402fdda10f46f49a4c0dbf524f0f162ca47692321bc'


def assert_unavailable(result):
    s = result.snapshot()
    assert s['metric_status'] == 'unavailable'
    assert s['translation_bound_m'] is s['attitude_bound_rad'] is s['point_measurement_bound_m'] is None
    assert s['missing_evidence']
    json.dumps(s, allow_nan=False)


def static_frustum(width, height, fovy=70.):
    model = mujoco.MjModel.from_xml_string(f'''<mujoco><statistic extent="1"/>
      <worldbody><camera name="camera" fovy="{fovy}"/></worldbody></mujoco>''')
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    scene = mujoco.MjvScene(model, maxgeom=8)
    camera = mujoco.MjvCamera()
    camera.type = mujoco.mjtCamera.mjCAMERA_FIXED
    camera.fixedcamid = 0
    mujoco.mjv_updateScene(model, data, mujoco.MjvOption(), None, camera, mujoco.mjtCatBit.mjCAT_ALL, scene)
    # Mono renderer uses the average camera; only frustum fields leave this fixture.
    gl = mujoco.mjv_averageCamera(scene.camera[0], scene.camera[1])
    return dict(near_m=float(gl.frustum_near), bottom_m=float(gl.frustum_bottom),
                top_m=float(gl.frustum_top), center_m=float(gl.frustum_center), width_m=float(gl.frustum_width))


@pytest.fixture(scope='module')
def budgets():
    report = dict(kind='D14-16_conditional_sensor_subcomponents', criteria_revision='2f5384b',
        artifact_complete=False, source_kind='analytical_not_a_sensor_certificate',
        live_exploration_attempts=0, new_gpu_renders=0, physical_trials=0,
        missing_upstream_evidence=True, depth_cases=[], actual_clip_development_cases=[], ray_cases=[],
        versions=dict(mujoco=mujoco.__version__, numpy=np.__version__))
    for n, f in PAIRS:
        for delta in DELTAS:
            result = depth_conversion_budget(n, f, (.2, 3.5), raw_error_upper=delta)
            report['depth_cases'].append(dict(near=n, far=f, delta=delta, result=result.snapshot()))
    for maximum in (3.5, 10.):
        for delta in DELTAS:
            result = depth_conversion_budget(.00800000037997961, 80., (.2, maximum), raw_error_upper=delta)
            report['actual_clip_development_cases'].append(dict(near=.00800000037997961, far=80.,
                domain=[.2, maximum], delta=delta, scope='static_config_conditional_math_not_runtime_certification',
                result=result.snapshot()))
    for w, h in ((64, 48), (65, 49), (320, 240), (1920, 1440)):
        frustum = static_frustum(w, h)
        result = ideal_frustum_ray_budget(CameraIntrinsics.from_fov(w, h), **frustum)
        report['ray_cases'].append(dict(viewport=[w, h], fovy=70., frustum=frustum, result=result.snapshot()))
    frustum = static_frustum(320, 240, 63.)
    wrong = ideal_frustum_ray_budget(CameraIntrinsics.from_fov(320, 240), **frustum)
    report['ray_cases'].append(dict(viewport=[320, 240], fovy=63., interpreted_fovy=70.,
                                    frustum=frustum, result=wrong.snapshot()))
    report['artifact_complete'] = True
    path = os.environ.get('ARGUS_SENSOR_SOURCE_ARTIFACTS')
    if path:
        folder = Path(path)
        folder.mkdir(parents=True, exist_ok=False)
        (folder / 'sensor-source-report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
    return report


def test_every_frozen_budget_is_reported_without_operational_permission(budgets):
    assert len(budgets['depth_cases']) == 9 and len(budgets['actual_clip_development_cases']) == 6 and len(budgets['ray_cases']) == 5
    for row in budgets['depth_cases'] + budgets['actual_clip_development_cases'] + budgets['ray_cases']:
        s = row['result']
        assert s['analysis_status'] == 'conditional'
        assert s['metric_status'] == 'unavailable' and s['point_measurement_bound_m'] is None
    # This is an expected mismatch control, never an automatic FOV correction.
    assert not budgets['ray_cases'][-1]['result']['diagnostics']['satisfies_0p0002_necessary_screen']


@pytest.mark.parametrize('near,far', PAIRS)
@pytest.mark.parametrize('delta', DELTAS)
def test_exact_generated_depths_cover_adverse_raw_errors_and_host_source_arithmetic(near, far, delta):
    check_exact_depth(near, far, delta, 3.5)


@pytest.mark.parametrize('maximum', [3.5, 10.])
@pytest.mark.parametrize('delta', DELTAS)
def test_actual_clip_development_budget_encloses_adverse_endpoint_and_interior_values(maximum, delta):
    check_exact_depth(.00800000037997961, 80., delta, maximum)


def check_exact_depth(near, far, delta, maximum):
    result = depth_conversion_budget(near, far, (.2, maximum), raw_error_upper=delta)
    assert_unavailable(result)
    assert result.analysis_status == 'conditional'
    nf, ff, cf, df = classic_depth_coefficients(near, far)
    n, f, c, d = map(Fraction, (nf, ff, cf, df))
    c0, d0 = n / (f-n), f*n / (f-n)
    bound = Fraction(result.conditional_depth_error_upper_m)
    checked = 0
    for nominal in np.linspace(.2, maximum, 33):
        target = Fraction(float(nominal))
        ideal = d0 / target - c0
        for sign in (-1, 1):
            raw = np.float32(float(ideal + sign * Fraction(delta)))
            if delta == 0:
                # Choose an exact ideal depth compatible with this binary raw,
                # rather than falsely claiming raw rounding has zero error.
                target = d0 / (Fraction(float(raw)) + c0)
                if not Fraction(.2) <= target <= Fraction(maximum):
                    continue
            else:
                while abs(Fraction(float(raw)) - ideal) > Fraction(delta):
                    raw = np.nextafter(raw, np.float32(float(ideal)))
            actual_raw = Fraction(float(raw))
            assert abs(actual_raw - (d0/target-c0)) <= Fraction(delta)
            denominator = actual_raw + c
            ideal_host_ratio = d / denominator
            reported = np.float32(df / (np.float64(raw) + cf))
            assert abs(Fraction(float(reported)) - target) <= bound
            host_error = Fraction(result.diagnostics['host_rounding_error_upper_m'])
            assert abs(Fraction(float(reported)) - ideal_host_ratio) <= host_error
            checked += 1
    assert checked >= 60


def test_pinned_installed_renderer_is_exercised_with_mocked_raw_readback(monkeypatch):
    from mujoco.rendering.classic import renderer
    source = Path(inspect.getsourcefile(renderer)).read_bytes()
    assert mujoco.__version__ == '3.6.0' and hashlib.sha256(source).hexdigest() == REVIEWED_RENDERER_SHA256, 'Unsupported installed renderer source; provenance review required'
    monkeypatch.setattr(mujoco, 'mjr_render', lambda *args: None)
    raw = np.array([[0., .001, .01, .1, 1.]], np.float32)
    monkeypatch.setattr(mujoco, 'mjr_readPixels', lambda rgb, out, *args: np.copyto(out, raw))
    for near, far in PAIRS:
        fake = SimpleNamespace(_scene=SimpleNamespace(flags=np.zeros(32, dtype=bool)), _depth_rendering=True,
            _segmentation_rendering=False, _mjr_context=object(), _gl_context=None,
            _height=1, _width=5, _rect=None,
            _model=SimpleNamespace(stat=SimpleNamespace(extent=1.),
                vis=SimpleNamespace(map=SimpleNamespace(znear=near, zfar=far))))
        actual = renderer.Renderer.render(fake)
        _, _, c, d = classic_depth_coefficients(near, far)
        expected = (d / (raw.astype(np.float64) + c)).astype(np.float32)
        np.testing.assert_array_equal(actual, expected)


def test_unknown_raw_error_is_missing_rather_than_assumed_zero():
    result = depth_conversion_budget(.01, 10., (.2, 3.5))
    assert result.analysis_status == 'unavailable'
    assert result.conditional_depth_error_upper_m is None
    assert result.reason == 'total_raw_buffer_error_bound_missing'
    assert_unavailable(result)
    with pytest.raises(ValueError):
        replace(result, point_measurement_bound_m=0.)


def test_even_exact_ideal_subcomponent_results_are_refused_by_navigation():
    from src.exploration.pose_uncertainty import PoseMapUncertainty
    result = depth_conversion_budget(.01, 10., (.2, 3.5), raw_error_upper=0.)
    gate = PoseMapUncertainty()
    assert gate.check(result.snapshot(), now=0., max_age=.010, pose=np.eye(4), points=np.empty((0, 3)),
        camera_offset=.4, budget=.05, body_xy=np.zeros(2)) == 'pose_uncertainty_unavailable'
    assert gate.navigation is None


@pytest.mark.parametrize('near,far,domain,delta', [
    (True, 10., (.2, 3.5), 0.), (.01, float('inf'), (.2, 3.5), 0.),
    (.01, .01, (.2, 3.5), 0.), (-.1, 10., (.2, 3.5), 0.),
    (.01, 10., (.2, 11.), 0.), (.01, 10., (3.5, .2), 0.),
    (.01, 10., (.2, 3.5), -.1), (.01, 10., (.2, 3.5), True),
    (.01, 10., (.2, 3.5), float('nan')), (.01, 10., (.2, 3.5), 1.),
    (1e-100, 10., (.2, 3.5), 0.), (1., 1e100, (1., 2.), 0.),
])
def test_invalid_or_singular_depth_premises_cannot_publish_bounds(near, far, domain, delta):
    result = depth_conversion_budget(near, far, domain, raw_error_upper=delta)
    assert result.analysis_status == 'invalid' and result.conditional_depth_error_upper_m is None
    assert_unavailable(result)


def test_subnormal_coefficient_regime_and_raw_singularity_are_explicit():
    eta = float(np.nextafter(np.float32(0.), np.float32(1.)))
    result = depth_conversion_budget(eta, 8., (.2, 3.5), raw_error_upper=0.)
    assert result.analysis_status == 'conditional'
    assert not result.diagnostics['satisfies_1mm_necessary_screen']
    assert_unavailable(result)
    bad = depth_conversion_budget(eta, 8., (.2, 3.5), raw_error_upper=eta)
    assert bad.analysis_status == 'invalid'


def test_actual_frustum_ray_radius_encloses_independent_grid_computations(budgets):
    for row in budgets['ray_cases']:
        w, h = row['viewport']; camera = CameraIntrinsics.from_fov(w, h)
        r = row['result']; info = r['diagnostics']; frustum = row['frustum']
        l, right, n, top, bottom = map(Fraction, (info['float32_left'], info['float32_right'],
            frustum['near_m'], frustum['top_m'], frustum['bottom_m']))
        squared_bound = Fraction(r['conditional_ideal_ray_discrepancy_upper']) ** 2
        for u in (0, w//4, w//2, w-1):
            for v in (0, h//4, h//2, h-1):
                # Independent inverse intrinsic expression from ideal frustum.
                fx, fy = n*w/(right-l), n*h/(top-bottom)
                cx, cy = -l*w/(right-l)-Fraction(1, 2), top*h/(top-bottom)-Fraction(1, 2)
                x, y = (u-cx)/fx, (v-cy)/fy
                dx = x - (u-Fraction(camera.cx))/Fraction(camera.fx)
                dy = y - (v-Fraction(camera.cy))/Fraction(camera.fy)
                assert dx*dx+dy*dy <= squared_bound


@pytest.mark.parametrize('bad', [dict(orthographic=True), dict(stereo=True), dict(stereo=1),
    dict(near_m=0.), dict(top_m=-1.), dict(center_m=.01), dict(width_m=-1.), dict(near_m=float('nan'))])
def test_unsupported_frustum_domains_have_no_numeric_ray_bound(bad):
    fields = static_frustum(320, 240)
    result = ideal_frustum_ray_budget(CameraIntrinsics.from_fov(320, 240), **{**fields, **bad})
    assert result.analysis_status == 'invalid'
    assert result.conditional_ideal_ray_discrepancy_upper is None
    assert_unavailable(result)


def test_asymmetric_frustum_is_retained_as_an_explicit_discrepancy():
    fields = static_frustum(320, 240)
    fields['center_m'] = float(np.float32(.001))
    result = ideal_frustum_ray_budget(CameraIntrinsics.from_fov(320, 240), **fields)
    assert result.analysis_status == 'conditional'
    assert not result.diagnostics['satisfies_0p0002_necessary_screen']
    assert_unavailable(result)


def test_open3d_float_depth_unprojection_preserves_metric_units_and_integer_centers():
    from src.slam.depth_to_cloud import depth_to_pointcloud
    depth = np.array([[.2, 1.], [2., 3.5]], np.float32)
    k = CameraIntrinsics(200., 210., .5, .5, 2, 2)
    points = np.asarray(depth_to_pointcloud(depth, None, k, max_depth=10., cloud_config_key='1').points)
    for (v, u), p in zip(np.ndindex(depth.shape), points):
        z = Fraction(float(depth[v, u]))
        expected = np.array([float((u-Fraction(k.cx))*z/Fraction(k.fx)),
                             -float((v-Fraction(k.cy))*z/Fraction(k.fy)), -float(z)])
        np.testing.assert_allclose(p, expected, rtol=0., atol=2e-18)
