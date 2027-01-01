"""Cooperative reservation and independently synchronized peer admission controls."""

from types import SimpleNamespace

import mujoco
import numpy as np
import pytest

from src.bridge.platforms.go2_geometry import audit_go2_envelope
from src.bridge.sensor_types import fixed_camera_mount
from src.control.motion_clearance import MotionClearanceGuard
from src.exploration.config import ExplorationConfig
from src.exploration.evaluation.cooperative_scene_prior import (
    GOALS, SEED, WORK_AREAS, CooperativeBodySource, reservation_grid, reserve_slack,
)
from src.exploration.evaluation.episode import _benchmark_model
from src.exploration.evaluation.scenarios import load_scenario
from src.exploration.evaluation.scene_prior import (
    COOPERATIVE_REVOKED, PLACEMENT_PADDING_M, RESOLUTION_M, SCENARIO, ScenePriorNavigation, prior_grid, static_geometry,
)
from src.exploration.occupancy_grid import CELL_FREE, CELL_OCCUPIED, CELL_UNKNOWN
from src.exploration.path_planner import PathPlanner


@pytest.fixture
def inputs():
    scene = load_scenario(SCENARIO)
    positions = {p.robot_id: (p.x, p.y, p.z) for p in scene.sample(SEED).spawn_poses}
    model = _benchmark_model(scene, positions)
    geometry = static_geometry(mujoco.MjModel.from_xml_string(scene.mjcf_xml))
    frames, poses, status = {}, {}, {}
    for rid, xyz in positions.items():
        poses[rid] = np.eye(4)
        poses[rid][:3, 3] = xyz
        mount = fixed_camera_mount(model, model.camera(f"{rid}_cam").id, model.body(f"{rid}_base").id)
        radius = audit_go2_envelope(model, rid, calf_range=None)["collision_radius_bound_m"]
        frames[rid] = SimpleNamespace(sim_time=0., collision_radius_m=radius, body_from_camera=mount)
        status[rid] = SimpleNamespace(disabled=False)
    bridge = SimpleNamespace(
        mj_model=model, mj_data=SimpleNamespace(time=1.), settled_sim_time=1.,
        get_frame=frames.__getitem__, get_runtime_status=status.__getitem__,
        _extract_pose=poses.__getitem__, get_body_position=lambda rid: poses[rid][:3, 3].copy(),
    )
    return scene, geometry, bridge, frames, poses, status


def test_both_routes_fit_and_crossing_work_area_refuses(inputs):
    scene, geometry, _, frames, poses, _ = inputs
    base = prior_grid(scene.bounds, geometry)
    for rid, area in WORK_AREAS.items():
        frame = frames[rid]
        radius = ExplorationConfig().planning_radius(np.linalg.norm(frame.body_from_camera[:3, 3]),
                                                     RESOLUTION_M, frame.collision_radius_m) + PLACEMENT_PADDING_M
        restricted = reservation_grid(base, area)
        planner = PathPlanner(allow_unknown=False, clearance_radius=radius)
        assert planner.path_is_clear([poses[rid][:3, 3], GOALS[rid]], restricted)
        assert planner.path_is_clear([(-4.8, 0., 0.), (4.8, 0., 0.)], base)
        assert not planner.path_is_clear([(-4.8, 0., 0.), (4.8, 0., 0.)], restricted)
        peer = "robot_b" if rid == "robot_a" else "robot_a"
        index = restricted.world_to_grid(poses[peer][:2, 3])
        assert base.grid[index] == CELL_FREE and restricted.grid[index] == CELL_OCCUPIED
        assert np.all(restricted.grid[base.grid == CELL_UNKNOWN] == CELL_UNKNOWN)
        assert not restricted.grid.flags.writeable


def test_existing_motion_guard_blocks_the_virtual_boundary(inputs):
    scene, geometry, _, frames, _, _ = inputs
    frame = frames["robot_a"]
    config = ExplorationConfig()
    radius = config.planning_radius(np.linalg.norm(frame.body_from_camera[:3, 3]),
                                    RESOLUTION_M, frame.collision_radius_m) + PLACEMENT_PADDING_M
    pose = np.eye(4)
    pose[:3, 3] = [-.95, 0., .3]
    assert reserve_slack(WORK_AREAS["robot_a"], pose[:2, 3], frame.collision_radius_m) > 0
    base = prior_grid(scene.bounds, geometry)
    for grid, expected in ((base, True), (reservation_grid(base, WORK_AREAS["robot_a"]), False)):
        guard = MotionClearanceGuard(config)
        for time in (0., .01):
            decision = guard.filter(np.array([.45, 0.]), 0., pose=pose, sim_time=time,
                                    observation_time=time, grid=grid, radius=radius,
                                    calibration_valid=True, tracking_ok=True)
        assert bool(decision.scale > 0) == expected
        if not expected:
            assert decision.reason == "stopping_obstacle_clearance"


@pytest.mark.parametrize("mutation,reason", [
    ("missing_peer", "cooperative_missing_peer_frame"),
    ("peer_clock", "cooperative_stale_state"),
    ("frame_replay", "cooperative_stale_state"),
    ("clock", "cooperative_stale_state"),
    ("frame_identity", "cooperative_stale_state"),
    ("peer_radius", "cooperative_missing_calibration"),
    ("peer_mount", "cooperative_missing_calibration"),
    ("body_geometry", "cooperative_model_mismatch"),
    ("peer_disabled", "cooperative_peer_disabled"),
    ("peer_escape", "cooperative_reserve_exceeded"),
    ("peer_pose", "cooperative_invalid_pose"),
])
def test_shared_body_binding_latches_refusal_for_both_robots(inputs, mutation, reason):
    _, geometry, bridge, frames, poses, status = inputs
    source = CooperativeBodySource(bridge, geometry)
    frame = frames["robot_a"]
    last_time = -np.inf
    if mutation == "missing_peer":
        del frames["robot_b"]
    elif mutation == "peer_clock":
        frames["robot_b"].sim_time = .01
    elif mutation == "frame_replay":
        last_time = 0.
    elif mutation == "clock":
        bridge.mj_data.time += .01
    elif mutation == "frame_identity":
        frame = SimpleNamespace(**vars(frame))
    elif mutation == "peer_radius":
        frames["robot_b"].collision_radius_m += .01
    elif mutation == "peer_mount":
        frames["robot_b"].body_from_camera[0, 3] += .01
    elif mutation == "body_geometry":
        geom = next(i for i, body in enumerate(bridge.mj_model.geom_bodyid)
                    if body == bridge.mj_model.body("robot_b_base").id and bridge.mj_model.geom_contype[i])
        bridge.mj_model.geom_size[geom, 0] += .001
    elif mutation == "peer_disabled":
        status["robot_b"].disabled = True
    elif mutation == "peer_escape":
        poses["robot_b"][0, 3] = .3
    elif mutation == "peer_pose":
        poses["robot_b"][2, 2] = 0.
    pose, error = source.read_for("robot_a", frame, last_time)
    assert pose is None and error == reason and source.fault == reason
    assert source.read_for("robot_b", frames.get("robot_b"), -np.inf) == (None, reason)
    baseline = SimpleNamespace(config=ExplorationConfig(), frontier_detector=None, slam_backend_type=object)
    for rid in WORK_AREAS:
        nav = ScenePriorNavigation(baseline, bridge, grid=None, geometry=geometry, active=True,
                                   cooperative_source=source, robot_id=rid, route=(GOALS[rid],))
        linear, angular, metrics = nav.step_once(frames.get(rid), 1)
        assert np.array_equal(linear, [0., 0.]) and angular == 0. and metrics.error == reason
        assert np.all(nav.planning_grid().grid == CELL_UNKNOWN)


def test_both_body_poses_admitted_from_the_same_fresh_state(inputs):
    _, geometry, bridge, frames, poses, _ = inputs
    source = CooperativeBodySource(bridge, geometry)
    for rid in WORK_AREAS:
        pose, error = source.read_for(rid, frames[rid], -np.inf)
        assert error is None and np.array_equal(pose, poses[rid])


def test_deliberate_shared_withdrawal_keeps_both_roles_idle_during_tail(inputs):
    _, geometry, bridge, frames, _, _ = inputs
    source = CooperativeBodySource(bridge, geometry, withdraw_at=3.)
    baseline = SimpleNamespace(config=ExplorationConfig(), frontier_detector=None, slam_backend_type=object)
    roles = {rid: ScenePriorNavigation(baseline, bridge, grid=None, geometry=geometry, active=True,
                                      cooperative_source=source, robot_id=rid, route=(GOALS[rid],))
             for rid in WORK_AREAS}
    for frame in frames.values():
        frame.sim_time = 2.99
    bridge.mj_data.time = 3.99
    assert all(source.read_for(rid, frames[rid], -np.inf)[1] is None for rid in roles)
    for time in (3., 3.01):
        for frame in frames.values():
            frame.sim_time = time
        bridge.mj_data.time = 1. + time
        for rid, nav in roles.items():
            linear, yaw, metrics = nav.step_once(frames[rid], round(100*time)+1)
            assert np.array_equal(linear, [0., 0.]) and yaw == 0
            assert not metrics.terminated and metrics.error is None
            assert nav.measurement_state["motion_clearance"]["reason"] == COOPERATIVE_REVOKED
            assert np.all(nav.planning_grid().grid == CELL_UNKNOWN)
        source.withdraw_at = None
