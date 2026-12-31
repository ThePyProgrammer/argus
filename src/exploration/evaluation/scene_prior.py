"""Opt-in known-scene waypoint pilot with owned simulator state inputs."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import mujoco
import numpy as np

from src.control.motion_clearance import MotionClearanceGuard
from src.control.waypoint_runner import WaypointRunner
from src.exploration.evaluation.episode import ExplorationEpisode
from src.exploration.evaluation.scenarios import SCENARIO_DIR, load_scenario
from src.exploration.exploration_loop import StepMetrics
from src.exploration.occupancy_grid import (
    CELL_FREE, CELL_OCCUPIED, CELL_UNKNOWN, OccupancyGrid2D, project_voxels_to_2d,
)
from src.exploration.path_planner import PathPlanner


VERSION = "simulator_scene_prior_v1"
SCENARIO = "cluttered_room"
SCENE_SHA256 = "4c123c3937c186ee3e34bb50f2341a5daaf6efb6148a0e0225a557502fdcd930"
SEED, HORIZON_S = 101, 10.
GOAL = (-4.75, .75, 0.)
RESOLUTION_M, PARKED_LIMIT_M, PLACEMENT_PADDING_M = .10, .10, .010
WITHDRAWAL_TIME_S, WITHDRAWAL_HORIZON_S = 3., 5.
REVOKED = "scene_prior_binding_revoked"
COOPERATIVE_REVOKED = "cooperative_body_binding_revoked"
HELD_OUT_SEED, HELD_OUT_HORIZON_S = 108, 18.
HELD_OUT_ROUTE = ((-4.65, -.20, 0.), (-3.15, -.20, 0.))


def static_geometry(model):
    return {
        model.geom(i).name: (
            int(model.geom_type[i]), tuple(model.geom_pos[i]), tuple(model.geom_quat[i]),
            tuple(model.geom_size[i]), int(model.geom_contype[i]), int(model.geom_conaffinity[i]),
            float(model.geom_margin[i]), float(model.geom_gap[i]),
        )
        for i in np.flatnonzero(model.geom_bodyid == 0)
    }


def prior_grid(bounds, geometry, parked_xy=None, parked_radius=None):
    origin = np.array([bounds.x_min, bounds.y_min]) - 2 * RESOLUTION_M
    width = round((bounds.x_max - bounds.x_min) / RESOLUTION_M) + 4
    height = round((bounds.y_max - bounds.y_min) / RESOLUTION_M) + 4
    x = origin[0] + np.arange(width) * RESOLUTION_M
    y = origin[1] + np.arange(height) * RESOLUTION_M
    x, y = np.meshgrid(x, y)
    grid = np.full((height, width), CELL_UNKNOWN, dtype=np.int8)
    inside = ((x >= bounds.x_min - 1e-9) & (x + RESOLUTION_M <= bounds.x_max + 1e-9)
              & (y >= bounds.y_min - 1e-9) & (y + RESOLUTION_M <= bounds.y_max + 1e-9))
    grid[inside] = CELL_FREE

    def occupy(cx, cy, hx, hy):
        touched = ((x <= cx + hx + 1e-9) & (x + RESOLUTION_M >= cx - hx - 1e-9)
                   & (y <= cy + hy + 1e-9) & (y + RESOLUTION_M >= cy - hy - 1e-9))
        grid[touched] = CELL_OCCUPIED

    for name, (_, centre, _, size, *_) in geometry.items():
        if name != "floor":
            occupy(*centre[:2], *size[:2])
    if parked_xy is not None:
        extent = parked_radius + PARKED_LIMIT_M
        occupy(*parked_xy, extent, extent)
    return OccupancyGrid2D(np.frombuffer(grid.tobytes(), dtype=np.int8).reshape(grid.shape),
                           RESOLUTION_M, origin, width, height)


def fresh_body_poses(bridge, model, geometry, frame, last_time, parked_xy, parked_radius):
    parked_frame = bridge.get_frame("robot_b")
    if (bridge.mj_model is not model or any((model.nmocap, model.nflex, model.nskin, model.npair))
            or static_geometry(model) != geometry):
        return None, "scene_prior_model_mismatch"
    if (bridge.get_frame("robot_a") is not frame or not math.isfinite(frame.sim_time)
            or frame.sim_time <= last_time or frame.sim_time != parked_frame.sim_time
            or not math.isclose(bridge.mj_data.time - bridge.settled_sim_time, frame.sim_time,
                                rel_tol=0, abs_tol=1e-8)):
        return None, "scene_prior_stale_state"
    if (parked_frame.collision_radius_m != parked_radius or bridge.get_runtime_status("robot_b").disabled
            or frame.body_from_camera is None or frame.collision_radius_m is None
            or not math.isfinite(frame.collision_radius_m) or frame.collision_radius_m <= 0):
        return None, "scene_prior_missing_calibration"
    pose = bridge._extract_pose("robot_a")
    parked = bridge.get_body_position("robot_b")
    if not np.isfinite(pose).all() or not np.isfinite(parked).all():
        return None, "scene_prior_invalid_pose"
    if np.linalg.norm(parked[:2] - parked_xy) > PARKED_LIMIT_M:
        return None, "scene_prior_parked_reserve_exceeded"
    return pose, None


class ScenePriorNavigation:
    """Evaluation-only navigation role used by the ordinary coordinator tick."""

    def __init__(self, baseline, bridge, *, grid, geometry, parked_xy=None, parked_radius=None, active,
                 withdraw_at=None, route=(GOAL,), cooperative_source=None, robot_id="robot_a"):
        self.config = baseline.config
        self.frontier_detector = baseline.frontier_detector
        self.slam_backend_type = baseline.slam_backend_type
        self._bridge, self._model, self._geometry = bridge, bridge.mj_model, geometry
        self._parked_xy, self._parked_radius = parked_xy, parked_radius
        self._cooperative_source, self._robot_id = cooperative_source, robot_id
        self._grid, self._active = grid, active
        self._withdraw_at = withdraw_at
        self._binding_revoked = False
        self._last_time = -math.inf
        self._guard = MotionClearanceGuard(self.config)
        self._route = [np.asarray(point) for point in route]
        self._leg = 0
        self._runner = self._runner_for_leg()
        self._direct_clear = self._route_clear = None
        self._reason = "pending" if active else "parked"

    def _runner_for_leg(self):
        # Continuous lookahead may shortcut the bend of a validated polyline.
        return WaypointRunner([self._route[self._leg]], linear_speed=.45,
                              angular_speed=self.config.angular_speed, arrival_threshold=.25,
                              heading_tolerance_rad=self.config.forward_heading_tolerance_rad)

    def planning_grid(self, occupied=None):
        if self._binding_revoked or self._cooperative_source is not None and self._cooperative_source.fault:
            return project_voxels_to_2d(np.empty((0, 3)), RESOLUTION_M)
        return self._grid

    @property
    def measurement_state(self):
        last = self._guard.last
        role = "parked" if not self._active else "arrived" if self._runner.is_complete else "waypoint"
        cooperative_fault = None if self._cooperative_source is None else self._cooperative_source.fault
        bound = not self._binding_revoked and cooperative_fault is None
        reason = cooperative_fault or self._reason
        if not bound:
            role = "holding"
        return dict(
            recovering=False, planning_attempts=(), selection_latency_ms=(), tracking_status="not_used",
            goal_id=VERSION if role == "waypoint" else None,
            motion_clearance=dict(reason=reason, scale=last.scale if bound else 0.,
                                  stopping_clear=last.stopping_clear and bound,
                                  clearance_m=last.clearance_m if bound else None),
            navigation={"state": role, "reason": reason,
                        VERSION: dict(active=self._active, goal=self._route[-1].tolist() if self._active else None,
                                      next_route_leg=self._leg + 1 if role == "waypoint" else None,
                                      prior_bound=bound,
                                      direct_clear=self._direct_clear, route_clear=self._route_clear,
                                      scene_geometry="authored_static_boxes",
                                      pose="synchronized_simulator_body_state")},
        )

    def step_once(self, frame, step, score_fn=None):
        if not self._active:
            return np.zeros(2), 0., StepMetrics(0, 0., False, 0, False)
        if self._cooperative_source is None:
            pose, error = fresh_body_poses(self._bridge, self._model, self._geometry, frame,
                                           self._last_time, self._parked_xy, self._parked_radius)
        else:
            pose, error = self._cooperative_source.read_for(self._robot_id, frame, self._last_time)
        if error is not None:
            self._reason = error
            if error == COOPERATIVE_REVOKED:
                # Explicit validation fault: record the real idle coast.
                return np.zeros(2), 0., StepMetrics(0, 0., False, 0, False)
            return np.zeros(2), 0., StepMetrics(0, 0., True, 0, False, error)
        self._last_time = frame.sim_time
        radius = self.config.planning_radius(float(np.linalg.norm(frame.body_from_camera[:3, 3])),
                                             RESOLUTION_M, frame.collision_radius_m) + PLACEMENT_PADDING_M
        if self._binding_revoked or self._withdraw_at is not None and frame.sim_time >= self._withdraw_at:
            self._binding_revoked = True
            decision = self._guard.filter(np.zeros(2), 0., pose=pose, sim_time=frame.sim_time,
                                          observation_time=frame.sim_time, grid=None, radius=radius,
                                          calibration_valid=True, tracking_ok=True, pose_map_error=REVOKED)
            self._reason = decision.reason
            # Keep measuring physics with idle commands through the frozen tail.
            return decision.linear, decision.angular, StepMetrics(0, 0., False, 0, False)
        if self._route_clear is None:
            planner = PathPlanner(allow_unknown=False, clearance_radius=radius)
            start = pose[:3, 3]
            self._direct_clear = planner.path_is_clear([start, self._route[-1]], self._grid)
            self._route_clear = (planner.path_is_clear([start, *self._route], self._grid)
                                 if len(self._route) > 1 else self._direct_clear)
            if not self._route_clear or len(self._route) > 1 and self._direct_clear:
                self._reason = ("scene_prior_required_route_not_admitted" if len(self._route) > 1
                                else "scene_prior_direct_route_blocked")
                return np.zeros(2), 0., StepMetrics(0, 0., True, 0, False, self._reason)
        linear, angular = self._runner.get_velocity(pose)
        if self._runner.is_complete and self._leg + 1 < len(self._route):
            self._leg += 1
            self._runner = self._runner_for_leg()
        decision = self._guard.filter(linear, angular, pose=pose, sim_time=frame.sim_time,
                                      observation_time=frame.sim_time, grid=self._grid, radius=radius,
                                      calibration_valid=True, tracking_ok=True)
        self._reason = decision.reason
        return decision.linear, decision.angular, StepMetrics(0, 0., False, 0, False)


def pilot_result(history, parked_xy, *, horizon=HORIZON_S, route=(GOAL,)):
    steps = history["steps"]
    result = history["result"]
    travel = np.asarray([row["positions"]["robot_a"][:2] for row in history["trajectory"]])
    parked = np.asarray([row["positions"]["robot_b"][:2] for row in history["trajectory"]])
    net_m = float(np.linalg.norm(travel[-1] - travel[0]))
    goal = np.asarray(route[-1][:2])
    goal_m = float(np.linalg.norm(travel[-1] - goal))
    parked_m = float(np.linalg.norm(parked - parked_xy, axis=1).max())
    contacts = result["contact_measurements"]["episodes_by_kind"]
    falls = sum(robot["falls"] for robot in result["reliability"]["per_robot"].values())
    gain = steps[-1]["coverage"] - steps[0]["coverage"]
    moving = sum(cmd["motion_clearance"]["robot_a"]["scale"] > 0 and
                 np.linalg.norm(cmd["commands"]["robot_a"]["linear"]) > .01 for cmd in history["commands"])
    checks = dict(horizon=result["termination_reason"] == "horizon"
                  and math.isclose(result["elapsed_s"], horizon, rel_tol=0, abs_tol=1e-8),
                  useful_displacement=net_m >= (2.50 if len(route) > 1 else 1.50), goal_arrival=goal_m <= .35,
                  parked_reserve=parked_m <= PARKED_LIMIT_M, zero_falls=falls == 0,
                  zero_external_contacts=contacts["robot_obstacle"] == contacts["robot_robot"] == 0,
                  guarded_translation=bool(moving), coverage_gain=gain >= .01)
    result = dict(checks=checks, robot_a_net_m=net_m, robot_a_goal_error_m=goal_m,
                  robot_b_max_from_spawn_m=parked_m, falls=falls, contacts=contacts,
                  guarded_translation_ticks=int(moving), coverage_start=steps[0]["coverage"],
                  coverage_end=steps[-1]["coverage"], coverage_gain=gain)
    if len(route) > 1:
        state = history["result"]["navigation"]["robot_a"][VERSION]
        checks["detour_required_and_admitted"] = state["direct_clear"] is False and state["route_clear"] is True
        arrival = np.flatnonzero(np.linalg.norm(travel - goal, axis=1) <= .35)
        before_goal = travel[:arrival[0]] if len(arrival) else travel
        gap = np.linalg.norm(before_goal - np.asarray(route[0][:2]), axis=1)
        result["min_bend_error_before_goal_m"] = float(gap.min()) if len(gap) else None
        checks["bend_before_goal"] = bool(len(arrival) and len(gap) and gap.min() <= .55)
    result["passed"] = all(checks.values())
    return result


def withdrawal_result(history, parked_xy):
    result = pilot_result(history, parked_xy, horizon=WITHDRAWAL_HORIZON_S)
    checks = {key: result["checks"][key] for key in ("horizon", "parked_reserve", "zero_falls", "zero_external_contacts")}
    commands = history["commands"]
    states = history["trajectory"]
    times = np.array([row["elapsed_s"] for row in states])
    xy = np.array([row["positions"]["robot_a"][:2] for row in states])
    fault = next((i for i, row in enumerate(commands)
                  if row["motion_clearance"]["robot_a"]["reason"] == REVOKED), None)
    checks["withdrawn_at_frozen_time"] = fault is not None and math.isclose(
        commands[fault]["elapsed_s"], WITHDRAWAL_TIME_S, rel_tol=0, abs_tol=1e-8)
    if checks["withdrawn_at_frozen_time"]:
        before = int(np.searchsorted(times, WITHDRAWAL_TIME_S - .10 - 1e-9))
        speed_before = float(np.linalg.norm(xy[fault] - xy[before]) / (times[fault] - times[before]))
        excursion = float(np.linalg.norm(xy[fault:] - xy[fault], axis=1).max())
        settled = xy[times >= times[-1] - .25 - 1e-9]
        tail_length = float(np.linalg.norm(np.diff(settled, axis=0), axis=1).sum())
        tail_speed = tail_length / .25
        no_commands = all(
            cmd["linear"] == [0., 0.] and cmd["yaw_rate"] == 0.
            for row in commands[fault:] for cmd in row["commands"].values()
        )
        checks.update(moving_before_fault=speed_before >= .10, all_applied_commands_idle=no_commands,
                      coast_within_limit=excursion <= .35, final_tail_settled=tail_speed <= .02 and tail_length <= .010)
        result.update(fault_time_s=times[fault], pre_fault_speed_mps=speed_before,
                      max_post_fault_excursion_m=excursion, final_tail_length_m=tail_length,
                      final_tail_speed_mps=tail_speed)
    result.update(passed=all(checks.values()), checks=checks)
    return result


def run_scene_prior(scenario_id, seed, horizon, output: Path, *, case="pilot"):
    """Run the frozen pilot and preserve history in the validator's format."""
    from src.exploration.evaluation import cooperative_scene_prior as cooperative

    cases = {"pilot": (SEED, HORIZON_S), "withdrawal": (SEED, WITHDRAWAL_HORIZON_S),
             "held-out": (HELD_OUT_SEED, HELD_OUT_HORIZON_S),
             "cooperative": (cooperative.SEED, cooperative.HORIZON_S),
             "cooperative-withdrawal": (cooperative.SEED, cooperative.WITHDRAWAL_HORIZON_S)}
    if case not in cases:
        raise ValueError(f"Unsupported scene-prior case: {case}")
    expected_seed, expected_horizon = cases[case]
    if (scenario_id, seed, horizon) != (SCENARIO, expected_seed, expected_horizon):
        raise ValueError(f"Scene-prior {case} requires cluttered_room, seed {expected_seed}, and {expected_horizon:.2f} s")
    route = HELD_OUT_ROUTE if case == "held-out" else (GOAL,)
    inputs = [(SCENARIO_DIR / f"{SCENARIO}.{ext}").read_bytes().replace(b"\r\n", b"\n")
              for ext in ("json", "xml")]
    if hashlib.sha256(b"\0".join(inputs)).hexdigest() != SCENE_SHA256:
        raise ValueError("Scene-prior fixture differs from the frozen input")
    scene = load_scenario(scenario_id)
    geometry = static_geometry(mujoco.MjModel.from_xml_string(scene.mjcf_xml))
    parked_spawn = scene.sample(seed).spawn_poses[1]
    parked_xy = np.asarray([parked_spawn.x, parked_spawn.y])
    episode = ExplorationEpisode.from_scenario(scenario_id, seed, horizon_s=horizon)
    provenance_fields = ("sample", "exploration_config", "gait_config", "gait_rule", "gait_idle_rule",
                         "gait_transition_rule", "gait_stride_rule", "camera_calibration", "execution_geometry")
    episode.provenance = {key: episode.provenance[key] for key in provenance_fields}
    episode.provenance.update(method=VERSION, slam_backend="unused", merge_strategy="unused",
                              scene_prior_case=case,
                              planning_free_space="authored_static_scene_whole_cells",
                              navigation_pose="synchronized_simulator_body_state",
                              navigation_target_rule="fixed_detour_after_direct_and_polyline_checks" if case == "held-out"
                              else "fixed_waypoint_after_direct_route_check",
                              route_following="ordered_waypoint_legs",
                              stopping_guard="existing_swept_stop_model_with_simulator_state",
                              placement_padding_m=PLACEMENT_PADDING_M, parked_reserve_m=PARKED_LIMIT_M,
                              configuration_sha256=SCENE_SHA256, goal=list(route[-1]), route=route)
    report = {}
    body_source = None
    cooperative_case = case in ("cooperative", "cooperative-withdrawal")
    try:
        with episode:
            if cooperative_case:
                from dataclasses import asdict

                body_source = cooperative.CooperativeBodySource(
                    episode.bridge, geometry,
                    withdraw_at=cooperative.WITHDRAWAL_TIME_S if case == "cooperative-withdrawal" else None,
                )
                grid = prior_grid(scene.bounds, geometry)
                episode.provenance.pop("parked_reserve_m")
                episode.provenance.update(
                    navigation_target_rule="fixed_disjoint_work_area_waypoints",
                    navigation_pose="synchronized_simulator_body_state_both_robots",
                    peer_occupancy="disjoint_virtual_work_area_reservations",
                    robot_reservations={rid: asdict(area) for rid, area in body_source.areas.items()},
                    robot_collision_radii_m=body_source.radii.copy(),
                    reservation_geometry_sha256=body_source.geometry_sha256,
                    goals={rid: list(goal) for rid, goal in cooperative.GOALS.items()},
                    goal=list(cooperative.GOALS["robot_a"]), route=(cooperative.GOALS["robot_a"],),
                )
                for rid, robot in episode.coordinator.robots.items():
                    reserved = cooperative.reservation_grid(grid, body_source.areas[rid])
                    np.savez_compressed(output / f"scene-prior-grid-{rid}.npz", grid=reserved.grid,
                                        origin=reserved.origin, resolution=reserved.resolution)
                    robot.exploration = ScenePriorNavigation(
                        robot.exploration, episode.bridge, grid=reserved, geometry=geometry, active=True,
                        route=(cooperative.GOALS[rid],), cooperative_source=body_source, robot_id=rid,
                    )
            else:
                parked_radius = episode.bridge.get_frame("robot_b").collision_radius_m
                if parked_radius is None or not math.isfinite(parked_radius) or parked_radius <= 0:
                    raise ValueError("Parked Go2 model radius unavailable")
                grid = prior_grid(scene.bounds, geometry, parked_xy, parked_radius)
                np.savez_compressed(output / "scene-prior-grid.npz", grid=grid.grid,
                                    origin=grid.origin, resolution=grid.resolution)
                for rid, robot in episode.coordinator.robots.items():
                    robot.exploration = ScenePriorNavigation(
                        robot.exploration, episode.bridge, grid=grid, geometry=geometry,
                        parked_xy=parked_xy, parked_radius=parked_radius, active=rid == "robot_a",
                        withdraw_at=WITHDRAWAL_TIME_S if case == "withdrawal" else None, route=route,
                    )
            while episode.inspect()["state"] == "running":
                state = episode.advance()
                if round(state["elapsed_s"] / episode.bridge.frame_dt) % 100 == 0 or state["state"] != "running":
                    print(json.dumps(dict(elapsed_s=state["elapsed_s"], state=state["state"])), flush=True)
    finally:
        report["episode"] = episode.inspect(include_history=True)
        (output / "diagnosis.json").write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
    if case == "cooperative-withdrawal":
        report["scene_prior_pilot"] = cooperative.cooperative_withdrawal_result(report["episode"], body_source.radii)
    elif case == "cooperative":
        report["scene_prior_pilot"] = cooperative.cooperative_result(report["episode"], body_source.radii)
    else:
        report["scene_prior_pilot"] = (withdrawal_result(report["episode"], parked_xy) if case == "withdrawal"
                                      else pilot_result(report["episode"], parked_xy, horizon=horizon, route=route))
    (output / "scene-prior-result.json").write_text(
        json.dumps(report["scene_prior_pilot"], indent=2, allow_nan=False), encoding="utf-8")
    return report
