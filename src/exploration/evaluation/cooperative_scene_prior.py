"""Simulator-only cooperative body acquisition and disjoint work-area masks."""

from __future__ import annotations

import hashlib
import math

import mujoco
import numpy as np

from src.bridge.platforms.go2_geometry import audit_go2_envelope
from src.bridge.sensor_types import fixed_camera_mount
from src.exploration.evaluation.scenarios import Rectangle
from src.exploration.evaluation.scene_prior import COOPERATIVE_REVOKED, PLACEMENT_PADDING_M, VERSION, static_geometry
from src.exploration.occupancy_grid import CELL_OCCUPIED, CELL_UNKNOWN, OccupancyGrid2D


SEED, HORIZON_S = 108, 10.
WITHDRAWAL_TIME_S, WITHDRAWAL_HORIZON_S = 3., 5.
GOALS = {"robot_a": (-4.8, -.8, 0.), "robot_b": (4.8, .8, 0.)}
WORK_AREAS = {
    "robot_a": Rectangle(-6., -4., -.25, 4.),
    "robot_b": Rectangle(.25, -4., 6., 4.),
}


def reservation_grid(grid, area):
    """Virtual blockers make an entire peer work area unavailable to this route."""
    x = grid.origin[0] + np.arange(grid.width) * grid.resolution
    y = grid.origin[1] + np.arange(grid.height) * grid.resolution
    owned = ((x >= area.x_min - 1e-9) & (x + grid.resolution <= area.x_max + 1e-9))[None, :]
    owned = owned & ((y >= area.y_min - 1e-9) & (y + grid.resolution <= area.y_max + 1e-9))[:, None]
    cells = grid.grid.copy()
    cells[(~owned) & (cells != CELL_UNKNOWN)] = CELL_OCCUPIED
    return OccupancyGrid2D(np.frombuffer(cells.tobytes(), dtype=np.int8).reshape(cells.shape),
                           grid.resolution, grid.origin.copy(), grid.width, grid.height)


def reserve_slack(area, xy, radius):
    """Minimum signed distance from an inflated body circle to its work-area edges."""
    x, y = np.asarray(xy, dtype=float).T
    return np.minimum.reduce([x - area.x_min, area.x_max - x,
                              y - area.y_min, area.y_max - y]) - radius - PLACEMENT_PADDING_M


# Inputs to the geometric calibration and model association, distinct from
# changing runtime body state. No dynamics or renderer error bound follows.
GEOMETRY_FIELDS = (
    "body_parentid", "body_pos", "body_quat", "body_jntnum", "body_jntadr",
    "jnt_type", "jnt_bodyid", "jnt_qposadr", "jnt_pos", "jnt_axis", "jnt_range", "qpos0",
    "geom_bodyid", "geom_type", "geom_pos", "geom_quat", "geom_size",
    "geom_contype", "geom_conaffinity", "geom_margin", "geom_gap",
    "cam_bodyid", "cam_mode", "cam_pos", "cam_quat",
)


def geometry_digest(model):
    digest = hashlib.sha256()
    for field in GEOMETRY_FIELDS:
        data = np.asarray(getattr(model, field))
        digest.update(field.encode() + b"\0")
        digest.update(str((data.dtype.str, data.shape)).encode() + b"\0")
        digest.update(data.tobytes())
    return digest.hexdigest()


def proper_pose(pose):
    return (pose.shape == (4, 4) and np.isfinite(pose).all()
            and np.allclose(pose[3], [0, 0, 0, 1], atol=1e-8, rtol=0)
            and np.allclose(pose[:3, :3].T @ pose[:3, :3], np.eye(3), atol=1e-8, rtol=0)
            and np.isclose(np.linalg.det(pose[:3, :3]), 1., atol=1e-8, rtol=0))


class CooperativeBodySource:
    """Fresh shared simulator placement with a latched reservation refusal."""

    def __init__(self, bridge, geometry, *, withdraw_at=None):
        self.bridge = bridge
        self.model = bridge.mj_model
        self.geometry = geometry
        self.areas = WORK_AREAS.copy()
        self.fault = None
        self.withdraw_at = withdraw_at
        if self._unsupported_model() or static_geometry(self.model) != geometry:
            raise ValueError("Cooperative scene model is outside the frozen fixture")
        self.radii, self.mounts = {}, {}
        roots = set()
        for robot in self.areas:
            root = self.model.body(f"{robot}_base").id
            roots.add(root)
            joint = self.model.body_jntadr[root]
            if (self.model.body_parentid[root] != 0 or self.model.body_jntnum[root] != 1
                    or self.model.jnt_type[joint] != mujoco.mjtJoint.mjJNT_FREE):
                raise ValueError("Cooperative body placement requires the supported free root")
            camera = self.model.camera(f"{robot}_cam").id
            self.mounts[robot] = fixed_camera_mount(self.model, camera, root)
            self.radii[robot] = audit_go2_envelope(self.model, robot, calf_range=None)["collision_radius_bound_m"]
        for geom in range(self.model.ngeom):
            if not (self.model.geom_contype[geom] or self.model.geom_conaffinity[geom]):
                continue
            body = int(self.model.geom_bodyid[geom])
            if body:
                while self.model.body_parentid[body]:
                    body = int(self.model.body_parentid[body])
                if body not in roots:
                    raise ValueError("Unsupported moving collision geometry in cooperative scene")
        self.geometry_sha256 = geometry_digest(self.model)

    def _unsupported_model(self):
        return any((self.model.nmocap, self.model.nflex, self.model.nskin, self.model.npair, self.model.nplugin))

    def _refuse(self, reason):
        self.fault = reason
        return None, reason

    def read_for(self, robot, frame, last_time):
        if self.fault is not None:
            return None, self.fault
        if (self.bridge.mj_model is not self.model or self._unsupported_model()
                or geometry_digest(self.model) != self.geometry_sha256 or static_geometry(self.model) != self.geometry):
            return self._refuse("cooperative_model_mismatch")
        try:
            frames = {rid: self.bridge.get_frame(rid) for rid in self.areas}
        except KeyError:
            return self._refuse("cooperative_missing_peer_frame")
        if any(value is None for value in frames.values()):
            return self._refuse("cooperative_missing_peer_frame")
        stamp = getattr(frame, "sim_time", math.nan)
        if (frames.get(robot) is not frame or not isinstance(stamp, (int, float)) or not math.isfinite(stamp)
                or stamp <= last_time or any(getattr(value, "sim_time", None) != stamp for value in frames.values())
                or not math.isclose(self.bridge.mj_data.time - self.bridge.settled_sim_time, stamp,
                                    rel_tol=0, abs_tol=1e-8)):
            return self._refuse("cooperative_stale_state")
        poses = {}
        for rid, current in frames.items():
            if (getattr(current, "collision_radius_m", None) != self.radii[rid]
                    or not np.array_equal(getattr(current, "body_from_camera", None), self.mounts[rid])):
                return self._refuse("cooperative_missing_calibration")
            if self.bridge.get_runtime_status(rid).disabled:
                return self._refuse("cooperative_peer_disabled")
            try:
                pose = np.asarray(self.bridge._extract_pose(rid), dtype=float)
                position = self.bridge.get_body_position(rid)
            except (KeyError, ValueError, TypeError):
                return self._refuse("cooperative_invalid_pose")
            if not proper_pose(pose) or not np.array_equal(pose[:3, 3], position):
                return self._refuse("cooperative_invalid_pose")
            if reserve_slack(self.areas[rid], pose[:2, 3], self.radii[rid]) < 0:
                return self._refuse("cooperative_reserve_exceeded")
            poses[rid] = pose
        if self.withdraw_at is not None and stamp >= self.withdraw_at:
            return self._refuse(COOPERATIVE_REVOKED)
        return poses[robot], None


def cooperative_result(history, radii):
    result = history["result"]
    contacts = result["contact_measurements"]["episodes_by_kind"]
    falls = sum(robot["falls"] for robot in result["reliability"]["per_robot"].values())
    steps = history["steps"]
    checks = dict(horizon=result["termination_reason"] == "horizon"
                  and math.isclose(result["elapsed_s"], HORIZON_S, rel_tol=0, abs_tol=1e-8),
                  zero_falls=falls == 0, zero_external_contacts=contacts["robot_obstacle"] == contacts["robot_robot"] == 0,
                  coverage_gain=steps[-1]["coverage"] - steps[0]["coverage"] >= .01)
    robot_results = {}
    active = {}
    for rid, goal in GOALS.items():
        xy = np.asarray([row["positions"][rid][:2] for row in history["trajectory"]])
        slack = float(reserve_slack(WORK_AREAS[rid], xy, radii[rid]).min())
        ticks = [row["motion_clearance"][rid]["scale"] > 0 and np.linalg.norm(row["commands"][rid]["linear"]) > .01
                 for row in history["commands"]]
        active[rid] = np.asarray(ticks, dtype=bool)
        net = float(np.linalg.norm(xy[-1] - xy[0]))
        error = float(np.linalg.norm(xy[-1] - np.asarray(goal[:2])))
        admitted = result["navigation"][rid][VERSION]["route_clear"] is True
        robot_results[rid] = dict(net_m=net, goal_error_m=error, reserve_min_slack_m=slack,
                                  guarded_translation_ticks=int(active[rid].sum()), direct_route_admitted=admitted)
        checks.update({f"{rid}_useful_displacement": net >= 1.50, f"{rid}_goal_arrival": error <= .35,
                       f"{rid}_reserve": slack >= 0, f"{rid}_guarded_translation": any(ticks),
                       f"{rid}_route_admitted": admitted})
    concurrent = int(np.count_nonzero(active["robot_a"] & active["robot_b"]))
    checks["concurrent_guarded_translation"] = concurrent > 0
    return dict(checks=checks, passed=all(checks.values()), robots=robot_results,
                concurrent_guarded_translation_ticks=concurrent, falls=falls, contacts=contacts,
                coverage_start=steps[0]["coverage"], coverage_end=steps[-1]["coverage"],
                coverage_gain=steps[-1]["coverage"]-steps[0]["coverage"])


def cooperative_withdrawal_result(history, radii):
    result = cooperative_result(history, radii)
    checks = {key: result["checks"][key] for key in ("zero_falls", "zero_external_contacts", "robot_a_reserve", "robot_b_reserve")}
    checks["horizon"] = (history["result"]["termination_reason"] == "horizon"
                         and math.isclose(history["result"]["elapsed_s"], WITHDRAWAL_HORIZON_S,
                                          rel_tol=0, abs_tol=1e-8))
    commands = history["commands"]
    times = np.asarray([row["elapsed_s"] for row in history["trajectory"]])
    fault = next((i for i, row in enumerate(commands)
                  if all(row["motion_clearance"][rid]["reason"] == COOPERATIVE_REVOKED for rid in GOALS)), None)
    checks["shared_binding_revoked_on_schedule"] = (fault is not None and math.isclose(
        commands[fault]["elapsed_s"], WITHDRAWAL_TIME_S, rel_tol=0, abs_tol=1e-8))
    if checks["shared_binding_revoked_on_schedule"]:
        before = int(np.searchsorted(times, WITHDRAWAL_TIME_S - .10 - 1e-9))
        checks["all_roles_idle_after_fault"] = all(
            row["commands"][rid]["linear"] == [0., 0.] and row["commands"][rid]["yaw_rate"] == 0.
            and row["navigation"][rid][VERSION]["prior_bound"] is False
            for row in commands[fault:] for rid in GOALS
        )
        result["fault_time_s"] = float(times[fault])
        for rid in GOALS:
            xy = np.asarray([row["positions"][rid][:2] for row in history["trajectory"]])
            speed = float(np.linalg.norm(xy[fault] - xy[before]) / (times[fault] - times[before]))
            excursion = float(np.linalg.norm(xy[fault:] - xy[fault], axis=1).max())
            settled = xy[times >= times[-1] - .25 - 1e-9]
            tail = float(np.linalg.norm(np.diff(settled, axis=0), axis=1).sum())
            checks.update({f"{rid}_moving_before_fault": speed >= .10,
                           f"{rid}_coast_within_limit": excursion <= .35,
                           f"{rid}_final_tail_settled": tail <= .010 and tail / .25 <= .02})
            result["robots"][rid].update(pre_fault_speed_mps=speed, max_post_fault_excursion_m=excursion,
                                         final_tail_length_m=tail, final_tail_speed_mps=tail / .25)
    result.update(checks=checks, passed=all(checks.values()))
    return result
