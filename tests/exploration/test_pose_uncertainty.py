"""Metric evidence is independent of numerical registration acceptance."""
import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from src.exploration.pose_uncertainty import PoseMapUncertainty, placement_allowance, NavigationUncertainty
from src.slam.protocol import SLAMResult, TrackingStatus
from tests.exploration.test_pose_support_integration import certificate, setup_loop
from tests.exploration.test_motion_clearance_integration import frame
from tests.control.test_motion_clearance import pose, room, evaluate, primed


def check(gate, changes=None, points=None, **kwargs):
    args = dict(now=1., max_age=.15, pose=pose(), points=np.array([[1., 0., 0.]]) if points is None else points,
                camera_offset=.4, budget=.05, body_xy=np.array([-.4, 0.]))
    args.update(kwargs)
    return gate.check({**certificate(args['now']), **(changes or {})}, **args)


@pytest.mark.parametrize('changes,reason', [
    ({'kind': 'empirical_estimate'}, 'unavailable'),
    ({'kind': 'covariance'}, 'unavailable'),
    ({'translation_bound_m': None}, 'invalid'),
    ({'translation_bound_m': -1.}, 'invalid'),
    ({'translation_bound_m': float('nan')}, 'invalid'),
    ({'attitude_bound_rad': float('inf')}, 'invalid'),
    ({'attitude_bound_rad': True}, 'invalid'),
    ({'attitude_bound_rad': 3.15}, 'invalid'),
    ({'historical_map_bound_m': None}, 'invalid'),
    ({'point_measurement_bound_m': None}, 'invalid'),
    ({'frame_id': ''}, 'invalid'),
    ({'scope': 'relative_increment'}, 'invalid'),
    ({'observed_at_s': .99}, 'stale'),
    ({'observed_at_s': 1.01}, 'stale'),
    ({'observed_at_s': True}, 'invalid'),
])
def test_missing_empirical_and_malformed_bounds_cannot_authorize(changes, reason):
    gate = PoseMapUncertainty()
    assert check(gate, changes) == 'pose_uncertainty_' + reason
    assert gate.navigation is None and gate.history_m == 0


@pytest.mark.parametrize('points', [np.array([[np.nan, 0., 0.]]), np.zeros((2, 2)),
                                  np.array([[1e308, 0., 0.]])])
def test_bad_observation_geometry_cannot_bypass_range_check(points):
    assert check(PoseMapUncertainty(), points=points) == 'pose_uncertainty_invalid'


def test_translation_budget_counts_current_pose_and_map_together_in_3d():
    # Each 3 cm contribution fits separately; their sum does not fit 5 cm.
    gate = PoseMapUncertainty()
    assert check(gate, {'translation_bound_m': .03, 'attitude_bound_rad': 0.}) == 'pose_uncertainty_budget_exceeded'
    assert gate.diagnostics['combined_bound_m'] == pytest.approx(.06)


def test_sensor_error_and_body_trajectory_are_part_of_map_allowance():
    gate = PoseMapUncertainty()
    assert check(gate, {'point_measurement_bound_m': .05}) == 'pose_uncertainty_budget_exceeded'
    assert check(gate, {'translation_bound_m': 0., 'attitude_bound_rad': .02,
                       'historical_map_bound_m': 0.}, points=np.empty((0, 3)), camera_offset=1.) is None
    assert gate.navigation.historical_map_m == pytest.approx(2 * np.sin(.01))


def test_attitude_range_amplification_and_nonzero_camera_origin():
    gate = PoseMapUncertainty()
    changes = {'translation_bound_m': 0., 'attitude_bound_rad': .01, 'historical_map_bound_m': 0.}
    camera = pose(x=100.)
    assert check(gate, changes, points=np.array([[101., 0., 0.]]), pose=camera) is None
    near = gate.diagnostics['insertion_bound_m']
    assert check(gate, changes, points=np.array([[100., 0., 10.]]), pose=camera) == 'pose_uncertainty_budget_exceeded'
    assert gate.diagnostics['observation_range_m'] == 10.
    assert gate.diagnostics['insertion_bound_m'] == pytest.approx(10 * near)


def test_placement_formula_encloses_independent_transforms_and_is_tight():
    for axis in np.eye(3):
        for angle in [0., .01, .5, np.pi]:
            rotation = Rotation.from_rotvec(axis * angle).as_matrix()
            for point in [[1., 2., 3.], [0., 0., 10.], [0., 0., 0.]]:
                point = np.array(point)
                actual = point @ rotation.T + np.array([.03, -.02, .01])
                bound = placement_allowance(np.linalg.norm([.03, -.02, .01]), angle, np.linalg.norm(point))
                assert np.linalg.norm(actual - point) <= bound + 1e-12
    assert placement_allowance(0., np.pi, 10.) == pytest.approx(20.)


def test_old_map_allowance_survives_smaller_current_error_and_frame_reset():
    gate = PoseMapUncertainty()
    old = {'translation_bound_m': .02, 'attitude_bound_rad': 0., 'historical_map_bound_m': 0.}
    assert check(gate, old) is None
    gate.commit({**certificate(1.), **old})
    assert check(gate, {'translation_bound_m': 0., 'attitude_bound_rad': 0.}, points=np.empty((0, 3))) is None
    assert gate.navigation.historical_map_m == .02
    assert check(gate, {'translation_bound_m': .031, 'attitude_bound_rad': 0.}, points=np.empty((0, 3))) == 'pose_uncertainty_budget_exceeded'
    assert check(gate, {'frame_id': 'backend-reset'}) == 'pose_uncertainty_frame_changed'
    assert check(gate) == 'pose_uncertainty_frame_changed'  # Cannot switch back to erase loss.


def test_stopping_path_and_preview_use_real_observation_anchor():
    grid, guard = room(), primed(room())
    uncertainty = NavigationUncertainty(.001, .1, .0, .001, .05, (0., 0.))
    assert uncertainty.path_error([[0., 0.]]) < .05
    result = evaluate(guard, grid, (.8, 0.), pose_uncertainty=uncertainty)
    assert result.scale < 1  # The unmodified guard accepts full speed here.
    state = dict(pose=pose(), sim_time=.1, observation_time=.1, grid=grid, radius=.4,
                 calibration_valid=True, tracking_ok=True, pose_uncertainty=uncertainty)
    before = list(guard._poses)
    preview = guard.preview(np.array([.8, 0.]), 0., **state)
    assert preview.scale < 1 and len(guard._poses) == len(before)
    from src.exploration.route_preview import _Forecast
    forecast = _Forecast(guard, state)
    forecast.pose[:2, 3] = [1., 0.]
    forecast.guard._poses.clear()
    forecast.guard._poses.append((.05, np.array([1., 0.]), 0.))
    # A later hypothetical pose cannot re-anchor the real bound to itself.
    assert forecast.check(np.zeros(2), 0.).reason == 'stopping_pose_uncertainty_budget_exceeded'


@pytest.mark.parametrize('kind', [None, 'empirical_estimate', 'unavailable'])
def test_full_rank_consumer_stops_map_floor_and_trajectory_when_uncertainty_absent(monkeypatch, kind):
    loop, support, evidence = setup_loop(monkeypatch)
    support.update(.05, accepted=True, rank=6)
    evidence[0] = support.snapshot()
    prior = (loop._octomap.insert_scan.call_count, len(loop._robot_positions), set(loop._observed_floor_cells))
    metrics = dict(pose_map_support=evidence[0], accepted=True, fitness=1., inlier_rmse=0.)
    if kind:
        metrics['pose_map_uncertainty'] = {**certificate(.05), 'kind': kind}
    monkeypatch.setattr(loop._slam, 'process_frame', lambda f: SLAMResult(
        pose=pose(), points=np.array([[0., 0., .5]]), colors=np.zeros((1, 3)),
        metrics=metrics, tracking_status=TrackingStatus.OK))
    linear, angular, result = loop.step_once(frame(.05), 1)
    assert not linear.any() and angular == 0 and result.terminated
    assert loop.measurement_state['navigation']['reason'] == 'pose_uncertainty_unavailable'
    assert (loop._octomap.insert_scan.call_count, len(loop._robot_positions), loop._observed_floor_cells) == prior
    loop.set_waypoint_target([np.array([2., 0., 0.])])
    linear, angular, result = loop.step_once(frame(.1), 2)
    assert not linear.any() and angular == 0 and result.terminated


def test_goal_cannot_erase_accumulated_allowance_and_teammate_can_continue(monkeypatch):
    affected, support, evidence = setup_loop(monkeypatch)
    teammate, other_support, other_evidence = setup_loop(monkeypatch)
    current = [{**certificate(.05), 'attitude_bound_rad': .003}]
    monkeypatch.setattr(affected._slam, 'process_frame', lambda f: SLAMResult(
        pose=pose(), points=np.array([[0., 0., 10.]]), colors=np.zeros((1, 3)),
        metrics={'pose_map_support': evidence[0], 'pose_map_uncertainty': current[0]},
        tracking_status=TrackingStatus.OK))
    support.update(.05, accepted=True, rank=6)
    evidence[0] = support.snapshot()
    affected.step_once(frame(.05), 1)
    historical = affected._pose_uncertainty.history_m
    assert historical > .03
    inserted = affected._octomap.insert_scan.call_count
    affected.set_waypoint_target([np.array([2., 0., 0.])])
    current[0] = {**certificate(.1), 'translation_bound_m': .025, 'attitude_bound_rad': 0.}
    support.update(.1, accepted=True, rank=6)
    evidence[0] = support.snapshot()
    linear, angular, metrics = affected.step_once(frame(.1), 2)
    assert not linear.any() and angular == 0 and metrics.terminated
    assert affected._pose_uncertainty.history_m == historical
    assert affected._octomap.insert_scan.call_count == inserted
    assert affected.measurement_state['navigation']['reason'] == 'pose_uncertainty_budget_exceeded'
    other_support.update(.1, accepted=True, rank=6)
    other_evidence[0] = other_support.snapshot()
    assert teammate.step_once(frame(.1), 1)[0][0] > 0


def test_full_rank_frozen_biased_scan_has_good_fitness_and_wrong_absolute_pose():
    from src.bridge.sensor_types import CameraIntrinsics
    from src.slam.backends.icp_backend import ICPBackend
    from tests.slam.test_icp_motion import room_frame
    intrinsics = CameraIntrinsics.from_fov(96, 72)
    backend = ICPBackend(intrinsics, cloud_config_key='1')
    backend.process_frame(room_frame(pose(), intrinsics, 0., pose()))
    # Deliberately frozen observation while the physical camera translates.
    # Exercise the real full-rank solver, with no mocked rank or fitness.
    actual_camera = pose(x=.2)
    result = backend.process_frame(room_frame(pose(), intrinsics, .1, actual_camera))
    assert result.metrics['accepted'] and result.metrics['observable_rank'] == 6
    assert result.metrics['fitness'] > .99 and result.metrics['inlier_rmse'] < 1e-6
    assert result.metrics['pose_map_support']['state'] == 'observable'
    assert np.linalg.norm(result.pose[:3, 3] - actual_camera[:3, 3]) > .19
    assert result.metrics['pose_map_uncertainty']['kind'] == 'unavailable'
