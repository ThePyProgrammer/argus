"""Conditional metric permission gate, independent of ICP numerical support.

A provider's certificate is a trust boundary, not something fitness can prove.
Bounds cover the absolute camera pose chain and all prior map placements in a
fixed frame, including seed, calibration and sensor error. No current backend
supplies that certificate. Empirical estimates must never authorize this gate.
"""
from dataclasses import dataclass
import math

import numpy as np


UNCERTAINTY_VERSION = 'absolute_pose_map_upper_bound_v1'
BOUND_SCOPE = 'absolute_camera_pose_chain_and_map'


def finite_nonnegative(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def placement_allowance(translation_m, attitude_rad, range_m):
    """Rigid-transform displacement bound in 3D; angle is in [0, pi]."""
    return translation_m + 2 * range_m * math.sin(attitude_rad / 2)


@dataclass(frozen=True)
class NavigationUncertainty:
    translation_m: float
    attitude_rad: float
    camera_offset_m: float
    historical_map_m: float
    budget_m: float
    anchor_xy: tuple[float, float]

    def path_error(self, points):
        # Retain the real observation anchor in hypothetical route previews.
        extent = float(np.max(np.linalg.norm(np.asarray(points) - self.anchor_xy, axis=1)))
        return (placement_allowance(self.translation_m, self.attitude_rad,
                                    self.camera_offset_m + extent) + self.historical_map_m)


class PoseMapUncertainty:
    def __init__(self):
        self.frame_id = None
        self.history_m = 0.
        self.frame_lost = False
        self.navigation = None
        self.diagnostics = {}

    def check(self, evidence, *, now, max_age, pose, points, camera_offset, budget, body_xy):
        """Check a prospective insertion. Commit history only after insertion.

        The map bound supplied by the provider also covers pre-existing map
        contents. Our own monotonic maximum prevents later certificates from
        silently discarding allowances for already admitted observations.
        """
        self.navigation = None
        self.diagnostics = dict(version=UNCERTAINTY_VERSION, historical_map_m=self.history_m,
                                status='unavailable')

        def reject(reason):
            self.diagnostics['status'] = reason
            return reason

        if self.frame_lost:
            return reject('pose_uncertainty_frame_changed')
        if not isinstance(evidence, dict) or evidence.get('version') != UNCERTAINTY_VERSION:
            return reject('pose_uncertainty_unavailable')
        self.diagnostics.update(evidence_kind=evidence.get('kind'), evidence_reason=evidence.get('reason'))
        if evidence.get('kind') != 'certified_upper_bound':
            return reject('pose_uncertainty_unavailable')
        stamp = evidence.get('observed_at_s')
        if (not finite_nonnegative(stamp) or not finite_nonnegative(now)
                or not finite_nonnegative(max_age)):
            return reject('pose_uncertainty_invalid')
        # Bounds must apply to this result, not a previous accepted relative pose.
        if not 0 <= now - stamp <= max_age or stamp != now:
            return reject('pose_uncertainty_stale')
        frame = evidence.get('frame_id')
        if (evidence.get('scope') != BOUND_SCOPE or not isinstance(frame, str) or not frame.strip()):
            return reject('pose_uncertainty_invalid')
        if self.frame_id is not None and frame != self.frame_id:
            self.frame_lost = True
            return reject('pose_uncertainty_frame_changed')
        t, a, h, measurement = (evidence.get(key) for key in
                   ('translation_bound_m', 'attitude_bound_rad', 'historical_map_bound_m',
                    'point_measurement_bound_m'))
        if (not all(finite_nonnegative(v) for v in (t, a, h, measurement, camera_offset, budget)) or a > math.pi):
            return reject('pose_uncertainty_invalid')
        pose, points, body_xy = np.asarray(pose), np.asarray(points), np.asarray(body_xy)
        if (pose.shape != (4, 4) or points.ndim != 2 or points.shape[1] != 3 or body_xy.shape != (2,)
                or not all(np.isfinite(v).all() for v in (pose, points, body_xy))
                or not np.allclose(pose[3], [0, 0, 0, 1], atol=1e-8, rtol=0)
                or not np.allclose(pose[:3, :3].T @ pose[:3, :3], np.eye(3), atol=1e-8, rtol=0)
                or not np.isclose(np.linalg.det(pose[:3, :3]), 1., atol=1e-8, rtol=0)):
            return reject('pose_uncertainty_invalid')
        with np.errstate(over='ignore', invalid='ignore'):
            distance = float(np.max(np.linalg.norm(points - pose[:3, 3], axis=1))) if len(points) else 0.
        insertion = placement_allowance(t, a, distance) + measurement if len(points) else 0.
        body = placement_allowance(t, a, camera_offset)
        # Trajectory samples also enter the free-space history at the body origin.
        history = max(self.history_m, h, insertion, body)
        if not all(math.isfinite(v) for v in (distance, insertion, body, history, body + history)):
            return reject('pose_uncertainty_invalid')
        self.diagnostics.update(translation_bound_m=t, attitude_bound_rad=a,
            observation_range_m=distance, point_measurement_bound_m=measurement, insertion_bound_m=insertion,
            prospective_map_bound_m=history, body_bound_m=body,
            combined_bound_m=body + history, budget_m=budget)
        if body + history > budget:
            return reject('pose_uncertainty_budget_exceeded')
        self.navigation = NavigationUncertainty(t, a, camera_offset, history, budget, tuple(body_xy))
        self.diagnostics['status'] = 'within_conditional_budget'
        return None

    def commit(self, evidence):
        """Retain allowances for all admitted observations, including floor."""
        self.frame_id = evidence['frame_id']
        self.history_m = self.navigation.historical_map_m
