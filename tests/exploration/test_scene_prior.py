"""Frozen simulator scene-prior admission and static whole-cell checks."""

from types import SimpleNamespace
from unittest.mock import Mock

import mujoco
import numpy as np
import pytest

from src.exploration.config import ExplorationConfig
from src.exploration.path_planner import PathPlanner
from src.exploration.evaluation.episode import _benchmark_model
from src.exploration.evaluation.scenarios import load_scenario
from src.exploration.evaluation.scene_prior import (
    GOAL, HELD_OUT_ROUTE, HELD_OUT_SEED, REVOKED, SCENARIO, SEED, VERSION, ScenePriorNavigation,
    fresh_body_poses, prior_grid, run_scene_prior, static_geometry,
)
from src.exploration.occupancy_grid import CELL_FREE, CELL_OCCUPIED, CELL_UNKNOWN


@pytest.fixture(scope="module")
def scene_inputs():
    scene = load_scenario(SCENARIO)
    sample = scene.sample(SEED)
    positions = {p.robot_id: (p.x, p.y, p.z) for p in sample.spawn_poses}
    nominal = static_geometry(mujoco.MjModel.from_xml_string(scene.mjcf_xml))
    return scene, positions, nominal


def test_prior_uses_whole_cells_and_keeps_exterior_unknown(scene_inputs):
    scene, positions, geometry = scene_inputs
    parked = np.array(positions["robot_b"][:2])
    grid = prior_grid(scene.bounds, geometry, parked, .35)
    assert grid.grid[grid.world_to_grid(GOAL[:2])] == CELL_FREE
    assert grid.grid[grid.world_to_grid((-3.5, -2.))] == CELL_OCCUPIED
    assert grid.grid[grid.world_to_grid(parked)] == CELL_OCCUPIED
    assert grid.grid[grid.world_to_grid((-6.18, 4.18))] == CELL_OCCUPIED
    wider = prior_grid(scene.bounds, {k: v for k, v in geometry.items() if k != "boundary_west"},
                       parked, .35)
    assert wider.grid[wider.world_to_grid((-6.18, 0.))] == CELL_UNKNOWN
    assert not grid.grid.flags.writeable


@pytest.mark.parametrize("mutation,reason", [
    (None, None),
    ("mutate_box", "scene_prior_model_mismatch"),
    ("frame", "scene_prior_stale_state"),
    ("replay", "scene_prior_stale_state"),
    ("clock", "scene_prior_stale_state"),
    ("parked_escape", "scene_prior_parked_reserve_exceeded"),
])
def test_scene_and_pose_binding(scene_inputs, mutation, reason):
    scene, positions, geometry = scene_inputs
    model = _benchmark_model(scene, positions)
    assert static_geometry(model) == geometry
    frame = SimpleNamespace(sim_time=0., collision_radius_m=.35, body_from_camera=np.eye(4))
    partner = SimpleNamespace(sim_time=0., collision_radius_m=.35)
    parked_xy = np.asarray(positions["robot_b"][:2])
    bridge = SimpleNamespace(mj_model=model, mj_data=SimpleNamespace(time=1.),
                             settled_sim_time=1.,
                             get_frame={"robot_a": frame, "robot_b": partner}.__getitem__,
                             get_runtime_status=Mock(return_value=SimpleNamespace(disabled=False)),
                             _extract_pose=Mock(return_value=np.eye(4)),
                             get_body_position=Mock(return_value=np.r_[parked_xy, .3]))
    last_time = -np.inf
    if mutation == "mutate_box":
        model.geom_size[model.geom("boundary_west").id, 0] += .01
    elif mutation == "frame":
        frame = SimpleNamespace(**vars(frame))
    elif mutation == "replay":
        last_time = 0.
    elif mutation == "clock":
        bridge.mj_data.time += .01
    elif mutation == "parked_escape":
        bridge.get_body_position.return_value[0] += .11
    pose, error = fresh_body_poses(bridge, model, geometry, frame, last_time, parked_xy, .35)
    assert error == reason
    assert (pose is None) == (reason is not None)


def test_evaluation_scope_refuses_unregistered_scenario(tmp_path):
    with pytest.raises(ValueError, match="requires cluttered_room"):
        run_scene_prior("connected_rooms", SEED, 10., tmp_path)


def test_prior_diagnostics_name_the_actual_navigation_sources():
    baseline = SimpleNamespace(config=ExplorationConfig(), frontier_detector=None, slam_backend_type=object)
    policy = ScenePriorNavigation(baseline, SimpleNamespace(mj_model=None), grid=None, geometry={},
                                  parked_xy=np.zeros(2), parked_radius=.35, active=True)
    state = policy.measurement_state
    assert state["tracking_status"] == "not_used"
    assert state["navigation"]["state"] == "waypoint"
    assert state["navigation"][VERSION]["pose"] == "synchronized_simulator_body_state"
    assert "pose_map_support" not in state["navigation"]


def test_withdrawal_latches_idle_while_valid_pose_frames_continue(monkeypatch):
    baseline = SimpleNamespace(config=ExplorationConfig(), frontier_detector=None, slam_backend_type=object)
    policy = ScenePriorNavigation(baseline, SimpleNamespace(mj_model=None), grid=None, geometry={},
                                  parked_xy=np.zeros(2), parked_radius=.35, active=True, withdraw_at=3.)
    monkeypatch.setattr("src.exploration.evaluation.scene_prior.fresh_body_poses",
                        lambda *args: (np.eye(4), None))
    frame = SimpleNamespace(sim_time=3., body_from_camera=np.eye(4), collision_radius_m=.35)
    for step in (301, 302):
        linear, yaw, metrics = policy.step_once(frame, step)
        assert np.array_equal(linear, [0., 0.]) and yaw == 0.
        assert not metrics.terminated and metrics.error is None
        assert policy.measurement_state["motion_clearance"]["reason"] == REVOKED
        assert policy.measurement_state["navigation"][VERSION]["prior_bound"] is False
        assert np.all(policy.planning_grid().grid == CELL_UNKNOWN)
        policy._withdraw_at = None
        frame.sim_time += .01


def test_held_out_fixture_requires_a_detour(scene_inputs):
    from src.bridge.platforms.go2_geometry import audit_go2_envelope
    from src.bridge.sensor_types import fixed_camera_mount
    from src.exploration.evaluation.scene_prior import PLACEMENT_PADDING_M, RESOLUTION_M

    scene, _, geometry = scene_inputs
    a, b = scene.sample(HELD_OUT_SEED).spawn_poses
    model = _benchmark_model(scene, {p.robot_id: (p.x, p.y, p.z) for p in (a, b)})
    radii = {p.robot_id: audit_go2_envelope(model, p.robot_id, calf_range=None)["collision_radius_bound_m"]
             for p in (a, b)}
    mount = fixed_camera_mount(model, model.camera("robot_a_cam").id, model.body("robot_a_base").id)
    radius = ExplorationConfig().planning_radius(np.linalg.norm(mount[:3, 3]), RESOLUTION_M,
                                                 radii["robot_a"]) + PLACEMENT_PADDING_M
    grid = prior_grid(scene.bounds, geometry, np.asarray([b.x, b.y]), radii["robot_b"])
    check = PathPlanner(allow_unknown=False, clearance_radius=radius)
    points = [np.asarray(p) for p in ((a.x, a.y, a.z), *HELD_OUT_ROUTE)]
    assert not check.path_is_clear([points[0], points[-1]], grid)
    assert check.path_is_clear(points, grid)


def test_held_out_follower_reaches_the_bend_before_aiming_for_goal(monkeypatch):
    baseline = SimpleNamespace(config=ExplorationConfig(), frontier_detector=None, slam_backend_type=object)
    policy = ScenePriorNavigation(baseline, SimpleNamespace(mj_model=None), grid=None, geometry={},
                                  parked_xy=np.zeros(2), parked_radius=.35, active=True, route=HELD_OUT_ROUTE)
    policy._route_clear = True  # Route geometry is independently checked above.
    pose = np.eye(4)
    pose[:2, :2] = [[0, -1], [1, 0]]
    pose[:3, 3] = [-4.8, -2.8, .3]
    monkeypatch.setattr("src.exploration.evaluation.scene_prior.fresh_body_poses", lambda *args: (pose, None))
    monkeypatch.setattr(policy._guard, "filter", lambda linear, yaw, **kw: SimpleNamespace(
        linear=linear, angular=yaw, reason="test_passthrough"))
    frame = SimpleNamespace(sim_time=0., body_from_camera=np.eye(4), collision_radius_m=.35)

    linear, yaw, _ = policy.step_once(frame, 1)
    assert linear[0] > 0. and abs(yaw) < .25
    assert policy.measurement_state["navigation"][VERSION]["next_route_leg"] == 1

    pose[:2, 3] = HELD_OUT_ROUTE[0][:2]
    frame.sim_time += .01
    linear, yaw, _ = policy.step_once(frame, 2)
    assert np.array_equal(linear, [0., 0.]) and yaw == 0.
    assert policy.measurement_state["navigation"][VERSION]["next_route_leg"] == 2

    frame.sim_time += .01
    linear, yaw, _ = policy.step_once(frame, 3)
    assert np.array_equal(linear, [0., 0.]) and yaw < -.95
