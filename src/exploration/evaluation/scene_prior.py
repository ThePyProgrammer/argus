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
from src.exploration.occupancy_grid import CELL_FREE, CELL_OCCUPIED, CELL_UNKNOWN, OccupancyGrid2D
from src.exploration.path_planner import PathPlanner


VERSION = "simulator_scene_prior_v1"
SCENARIO = "cluttered_room"
SCENE_SHA256 = "4c123c3937c186ee3e34bb50f2341a5daaf6efb6148a0e0225a557502fdcd930"
SEED, HORIZON_S = 101, 10.
GOAL = (-4.75, .75, 0.)
RESOLUTION_M, PARKED_LIMIT_M, PLACEMENT_PADDING_M = .10, .10, .010


def static_geometry(model):
    return {
        model.geom(i).name: (
            int(model.geom_type[i]), tuple(model.geom_pos[i]), tuple(model.geom_quat[i]),
            tuple(model.geom_size[i]), int(model.geom_contype[i]), int(model.geom_conaffinity[i]),
            float(model.geom_margin[i]), float(model.geom_gap[i]),
        )
        for i in np.flatnonzero(model.geom_bodyid == 0)
    }


def prior_grid(bounds, geometry, parked_xy, parked_radius):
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

    def __init__(self, baseline, bridge, *, grid, geometry, parked_xy, parked_radius, active):
        self.config = baseline.config
        self.frontier_detector = baseline.frontier_detector
        self.slam_backend_type = baseline.slam_backend_type
        self._bridge, self._model, self._geometry = bridge, bridge.mj_model, geometry
        self._parked_xy, self._parked_radius = parked_xy, parked_radius
        self._grid, self._active = grid, active
        self._last_time = -math.inf
        self._guard = MotionClearanceGuard(self.config)
        self._runner = WaypointRunner([np.asarray(GOAL)], linear_speed=.45,
                                      angular_speed=self.config.angular_speed,
                                      arrival_threshold=.25,
                                      heading_tolerance_rad=self.config.forward_heading_tolerance_rad)
        self._direct_checked = False
        self._reason = "pending" if active else "parked"

    def planning_grid(self, occupied=None):
        return self._grid

    @property
    def measurement_state(self):
        last = self._guard.last
        role = "parked" if not self._active else "arrived" if self._runner.is_complete else "waypoint"
        return dict(
            recovering=False, planning_attempts=(), selection_latency_ms=(), tracking_status="not_used",
            goal_id=VERSION if self._active and not self._runner.is_complete else None,
            motion_clearance=dict(reason=self._reason, scale=last.scale,
                                  stopping_clear=last.stopping_clear, clearance_m=last.clearance_m),
            navigation={"state": role, "reason": self._reason,
                        VERSION: dict(active=self._active, goal=list(GOAL) if self._active else None,
                                      scene_geometry="authored_static_boxes",
                                      pose="synchronized_simulator_body_state")},
        )

    def step_once(self, frame, step, score_fn=None):
        if not self._active:
            return np.zeros(2), 0., StepMetrics(0, 0., False, 0, False)
        pose, error = fresh_body_poses(self._bridge, self._model, self._geometry, frame,
                                       self._last_time, self._parked_xy, self._parked_radius)
        if error is not None:
            self._reason = error
            return np.zeros(2), 0., StepMetrics(0, 0., True, 0, False, error)
        self._last_time = frame.sim_time
        radius = self.config.planning_radius(float(np.linalg.norm(frame.body_from_camera[:3, 3])),
                                             RESOLUTION_M, frame.collision_radius_m) + PLACEMENT_PADDING_M
        if not self._direct_checked:
            planner = PathPlanner(allow_unknown=False, clearance_radius=radius)
            if not planner.path_is_clear([pose[:3, 3], np.asarray(GOAL)], self._grid):
                self._reason = "scene_prior_direct_route_blocked"
                return np.zeros(2), 0., StepMetrics(0, 0., True, 0, False, self._reason)
            self._direct_checked = True
        linear, angular = self._runner.get_velocity(pose)
        decision = self._guard.filter(linear, angular, pose=pose, sim_time=frame.sim_time,
                                      observation_time=frame.sim_time, grid=self._grid, radius=radius,
                                      calibration_valid=True, tracking_ok=True)
        self._reason = decision.reason
        return decision.linear, decision.angular, StepMetrics(0, 0., False, 0, False)


def pilot_result(history, parked_xy):
    steps = history["steps"]
    result = history["result"]
    travel = np.asarray([row["positions"]["robot_a"][:2] for row in history["trajectory"]])
    parked = np.asarray([row["positions"]["robot_b"][:2] for row in history["trajectory"]])
    net_m = float(np.linalg.norm(travel[-1] - travel[0]))
    goal_m = float(np.linalg.norm(travel[-1] - GOAL[:2]))
    parked_m = float(np.linalg.norm(parked - parked_xy, axis=1).max())
    contacts = result["contact_measurements"]["episodes_by_kind"]
    falls = sum(robot["falls"] for robot in result["reliability"]["per_robot"].values())
    gain = steps[-1]["coverage"] - steps[0]["coverage"]
    moving = sum(cmd["motion_clearance"]["robot_a"]["scale"] > 0 and
                 np.linalg.norm(cmd["commands"]["robot_a"]["linear"]) > .01 for cmd in history["commands"])
    checks = dict(horizon=result["termination_reason"] == "horizon"
                  and math.isclose(result["elapsed_s"], HORIZON_S, rel_tol=0, abs_tol=1e-8),
                  useful_displacement=net_m >= 1.50, goal_arrival=goal_m <= .35,
                  parked_reserve=parked_m <= PARKED_LIMIT_M, zero_falls=falls == 0,
                  zero_external_contacts=contacts["robot_obstacle"] == contacts["robot_robot"] == 0,
                  guarded_translation=bool(moving), coverage_gain=gain >= .01)
    return dict(passed=all(checks.values()), checks=checks, robot_a_net_m=net_m, robot_a_goal_error_m=goal_m,
                robot_b_max_from_spawn_m=parked_m, falls=falls, contacts=contacts,
                guarded_translation_ticks=int(moving), coverage_start=steps[0]["coverage"],
                coverage_end=steps[-1]["coverage"], coverage_gain=gain)


def run_scene_prior(scenario_id, seed, horizon, output: Path):
    """Run the frozen pilot and preserve history in the validator's format."""
    if (scenario_id, seed, horizon) != (SCENARIO, SEED, HORIZON_S):
        raise ValueError("Scene-prior pilot requires cluttered_room, seed 101, and 10.00 s")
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
                              planning_free_space="authored_static_scene_whole_cells",
                              navigation_pose="synchronized_simulator_body_state",
                              navigation_target_rule="fixed_waypoint_after_direct_route_check",
                              stopping_guard="existing_swept_stop_model_with_simulator_state",
                              placement_padding_m=PLACEMENT_PADDING_M, parked_reserve_m=PARKED_LIMIT_M,
                              configuration_sha256=SCENE_SHA256, goal=list(GOAL))
    report = {}
    try:
        with episode:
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
                )
            while episode.inspect()["state"] == "running":
                state = episode.advance()
                if round(state["elapsed_s"] / episode.bridge.frame_dt) % 100 == 0 or state["state"] != "running":
                    print(json.dumps(dict(elapsed_s=state["elapsed_s"], state=state["state"])), flush=True)
    finally:
        report["episode"] = episode.inspect(include_history=True)
        (output / "diagnosis.json").write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
    report["scene_prior_pilot"] = pilot_result(report["episode"], parked_xy)
    (output / "scene-prior-result.json").write_text(
        json.dumps(report["scene_prior_pilot"], indent=2, allow_nan=False), encoding="utf-8")
    return report
