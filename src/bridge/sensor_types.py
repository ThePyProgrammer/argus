"""Shared data types and utilities for sensor frames and camera intrinsics.

These types define the interface between the simulation bridge and all
downstream consumers (SLAM pipeline, visualization, metrics).
Backend-agnostic: works with MuJoCo or any future sim.
"""


from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

import numpy as np


# Standing joint positions from go2.xml keyframe (position-controlled).
STANDING_QPOS = np.array([
    0.0, 0.9, -1.8,   # FR: hip, thigh, calf
    0.0, 0.9, -1.8,   # FL
    0.0, 0.9, -1.8,   # RR
    0.0, 0.9, -1.8,   # RL
])


def quat_to_rotation_matrix(q: np.ndarray) -> np.ndarray:
    """Convert MuJoCo quaternion (w, x, y, z) to 3x3 rotation matrix."""
    w, x, y, z = q
    return np.array([
        [1 - 2*(y*y + z*z), 2*(x*y - w*z),     2*(x*z + w*y)],
        [2*(x*y + w*z),     1 - 2*(x*x + z*z), 2*(y*z - w*x)],
        [2*(x*z - w*y),     2*(y*z + w*x),     1 - 2*(x*x + y*y)],
    ], dtype=np.float64)


@dataclass
class IMUReading:
    """A single IMU measurement from the simulation.

    Attributes:
        accel: Accelerometer reading (3,) in m/s^2, body frame.
        gyro: Gyroscope reading (3,) in rad/s, body frame.
        timestamp: Simulation timestamp in seconds.
    """

    accel: np.ndarray  # (3,) float64
    gyro: np.ndarray   # (3,) float64
    timestamp: float


@dataclass
class SensorFrame:
    """A single timestep of sensor data from the simulation.

    Attributes:
        rgb: Color image as (H, W, 3) uint8 array (BGR from OpenCV).
        depth: Depth image as (H, W) float32 in meters, or None if unavailable.
        ground_truth_pose: Diagnostic 4x4 camera-to-world transform, or None for
            an explicitly seeded owned SLAM path. It is not an accuracy certificate.
        sim_time: Simulation timestamp in seconds (computed as step_count * dt).
        body_from_camera: Optional fixed camera-to-body mounting calibration.
    """

    rgb: np.ndarray  # (H, W, 3) uint8
    depth: np.ndarray | None  # (H, W) float32 or (H, W, 3) uint8 JET; None if unavailable
    ground_truth_pose: np.ndarray | None  # (4, 4) diagnostic transform; absent in owned path
    sim_time: float  # simulation timestamp in seconds
    imu_readings: list[IMUReading] = field(default_factory=list)
    # Fixed sensor mounting calibration, not a measured world/body pose.
    # None preserves the coincident sensor/body convention of legacy producers.
    body_from_camera: np.ndarray | None = None
    # Static collision-geometry calibration: contains all joint/body rotations.
    # This is a model dimension, not a live simulator position or joint estimate.
    collision_radius_m: float | None = None

    def body_pose_from_camera(self, world_from_camera: np.ndarray) -> np.ndarray:
        """Convert an estimated camera pose to the robot's navigation frame."""
        if self.body_from_camera is None:
            return world_from_camera.copy()
        mount = self.body_from_camera
        camera_from_body = np.eye(4)
        camera_from_body[:3, :3] = mount[:3, :3].T
        camera_from_body[:3, 3] = -mount[:3, :3].T @ mount[:3, 3]
        return world_from_camera @ camera_from_body


def fixed_camera_mount(model, camera_id: int, body_id: int) -> np.ndarray:
    """Read a fixed camera's body-relative calibration from the compiled model.

    Only a camera attached directly to the navigation body is supported. This
    avoids substituting simulator world poses for estimated navigation poses.
    """
    if int(model.cam_bodyid[camera_id]) != body_id or int(model.cam_mode[camera_id]) != 0:
        raise ValueError("Navigation requires a fixed camera mounted on the robot root body")
    mount = np.eye(4)
    mount[:3, :3] = quat_to_rotation_matrix(model.cam_quat[camera_id])
    mount[:3, 3] = model.cam_pos[camera_id]
    return mount


@dataclass
class CameraIntrinsics:
    """Pinhole camera intrinsic parameters.

    Attributes:
        fx: Focal length in x (pixels).
        fy: Focal length in y (pixels).
        cx: Principal point x coordinate.
        cy: Principal point y coordinate.
        width: Image width in pixels.
        height: Image height in pixels.
    """

    fx: float
    fy: float
    cx: float
    cy: float
    width: int
    height: int

    @classmethod
    def from_fov(cls, width: int, height: int, fov_degrees: float = 70.0) -> "CameraIntrinsics":
        """Create centered intrinsics with integer coordinates at pixel centers.

        MuJoCo's symmetric viewport spans pixel edges at -0.5 and size-0.5.
        Open3D indexes depth samples at integer coordinates, so its principal
        point is (size-1)/2 rather than size/2.
        """
        import math
        fov_rad = math.radians(fov_degrees)
        fx = height / (2.0 * math.tan(fov_rad / 2.0))
        return cls(fx=fx, fy=fx, cx=(width - 1) / 2.0, cy=(height - 1) / 2.0, width=width, height=height)


@runtime_checkable
class BridgeProtocol(Protocol):
    """Minimal interface for a single-robot simulation bridge.

    Used by ExplorationLoop and RobotInstance. MuJoCoBridge implements
    this directly. For multi-robot scenarios, the Coordinator provides
    per-robot bridge wrappers that satisfy this protocol -- MultiRobotBridge
    itself has a different (dict-based) API and does NOT implement this protocol.
    """

    def start(self) -> SensorFrame: ...
    def step(self) -> SensorFrame: ...
    def set_velocity(self, linear: np.ndarray, angular: float) -> None: ...
    def stop(self) -> None: ...
