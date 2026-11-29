"""Experimental RGB/survey pose candidates, never navigation certificates.

This module is deliberately not registered as a SLAM backend or connected to
the production evidence provider. Nominal survey/intrinsics and a PnP solution
cannot establish survey accuracy, capture freshness or global uniqueness.
"""
from dataclasses import dataclass, field
import math

import cv2
import numpy as np

from src.bridge.sensor_types import CameraIntrinsics


MISSING_REFERENCE_EVIDENCE = (
    'bounded_survey_and_unique_world_frame_identity',
    'bounded_intrinsic_distortion_and_corner_measurement_error',
    'independently_verified_capture_identity_and_time',
    'global_pose_feasible_set_enclosure',
)
CV_FROM_MUJOCO = np.diag([1., -1., -1.])


@dataclass(frozen=True)
class LandmarkCandidate:
    """A diagnostic estimate; status/bounds remain unavailable even on success."""
    pose: np.ndarray | None
    reason: str
    diagnostics: dict = field(default_factory=dict)

    def snapshot(self):
        return dict(version='rgb_survey_candidate_v1', kind='empirical_candidate',
                    metric_status='unavailable', reason=self.reason,
                    candidate_world_from_camera=None if self.pose is None else self.pose.tolist(),
                    translation_bound_m=None, attitude_bound_rad=None,
                    point_measurement_bound_m=None,
                    missing_evidence=list(MISSING_REFERENCE_EVIDENCE),
                    diagnostics=self.diagnostics)


def camera_matrix(intrinsics: CameraIntrinsics, image_shape):
    if (not isinstance(intrinsics, CameraIntrinsics)
            or type(intrinsics.width) is not int or type(intrinsics.height) is not int
            or min(intrinsics.width, intrinsics.height) <= 0
            or tuple(image_shape[:2]) != (intrinsics.height, intrinsics.width)):
        raise ValueError('Inconsistent camera/image dimensions')
    values = (intrinsics.fx, intrinsics.fy, intrinsics.cx, intrinsics.cy)
    if (any(isinstance(v, (bool, np.bool_)) or not isinstance(v, (int, float))
            or not math.isfinite(v) for v in values)
            or min(intrinsics.fx, intrinsics.fy) <= 0):
        raise ValueError('Invalid nominal intrinsics')
    return np.array([[intrinsics.fx, 0., intrinsics.cx],
                     [0., intrinsics.fy, intrinsics.cy], [0., 0., 1.]])


def estimate_observations(observations, survey, intrinsics, image_shape,
                          *, max_reprojection_px=2.):
    """Fit all known observed marker corners without a pose/depth/truth input.

    observations: sequence of (integer ID, (4,2) ordered image corners).
    survey: mapping ID -> (4,3) world corners in the same encoded corner order.
    Requires >=3 unique markers with noncoplanar surveyed corners. This is a
    prototype domain restriction, not a proof that remaining PnP is unique.
    """
    def unavailable(reason, **diagnostics):
        return LandmarkCandidate(None, reason, diagnostics)

    try:
        matrix = camera_matrix(intrinsics, image_shape)
        if (type(max_reprojection_px) not in (int, float)
                or not math.isfinite(max_reprojection_px) or max_reprojection_px <= 0):
            raise ValueError('Invalid pixel threshold')
        if not isinstance(survey, dict) or any(type(key) is not int for key in survey):
            raise ValueError('Malformed survey IDs')
        world_corners = {key: np.asarray(value, dtype=np.float64) for key, value in survey.items()}
        if any(value.shape != (4, 3) or not np.isfinite(value).all() for value in world_corners.values()):
            raise ValueError('Malformed surveyed corners')
        ids, image, world = [], [], []
        for identity, corners in observations:
            if type(identity) is not int:
                raise ValueError('Malformed observed ID')
            if identity in ids:
                return unavailable('duplicate_landmark_id', marker_id=identity)
            if identity not in world_corners:
                return unavailable('unknown_landmark_id', marker_id=identity)
            corners = np.asarray(corners, dtype=np.float64)
            if (corners.shape != (4, 2) or not np.isfinite(corners).all()
                    or (corners < 0).any()
                    or (corners[:, 0] >= intrinsics.width).any()
                    or (corners[:, 1] >= intrinsics.height).any()):
                raise ValueError('Malformed/out-of-image observed corners')
            ids.append(identity)
            image.append(corners)
            world.append(world_corners[identity])
        if len(ids) < 3:
            return unavailable('insufficient_distinct_landmarks', detected_ids=ids)
        image, world = np.concatenate(image), np.concatenate(world)
        singular = np.linalg.svd(world - world.mean(axis=0), compute_uv=False)
        if singular[0] <= 0 or singular[-1] <= 1e-6 * singular[0]:
            return unavailable('degenerate_survey_geometry', detected_ids=ids)
        count, rotations, translations, _ = cv2.solvePnPGeneric(
            world, image, matrix, np.zeros(5), flags=cv2.SOLVEPNP_SQPNP)
        if not count:
            return unavailable('pnp_failed', detected_ids=ids)
        candidates = []
        behind = False
        for vector, translation in zip(rotations, translations):
            vector, translation = np.asarray(vector).reshape(3), np.asarray(translation).reshape(3)
            if not np.isfinite(vector).all() or not np.isfinite(translation).all():
                continue
            rotation, _ = cv2.Rodrigues(vector)
            camera_points = world @ rotation.T + translation
            if (camera_points[:, 2] <= 0).any():
                behind = True
                continue
            projected, _ = cv2.projectPoints(world, vector, translation, matrix, np.zeros(5))
            errors = np.linalg.norm(projected.reshape(-1, 2) - image, axis=1)
            if not np.isfinite(errors).all():
                continue
            pose = np.eye(4)
            pose[:3, :3] = rotation.T @ CV_FROM_MUJOCO
            pose[:3, 3] = -rotation.T @ translation
            if not np.isfinite(pose).all():
                continue
            candidates.append((float(errors.max()), float(np.sqrt(np.mean(errors ** 2))), pose))
        diagnostics = dict(detected_ids=ids, corner_count=len(image),
                           pnp_returned_candidates=int(count),
                           globally_exhaustive=False, max_allowed_reprojection_px=max_reprojection_px)
        if not candidates:
            return unavailable('behind_camera_candidate' if behind else 'pnp_failed', **diagnostics)
        candidates.sort(key=lambda item: item[0])
        diagnostics.update(max_reprojection_px=candidates[0][0], rmse_px=candidates[0][1])
        feasible = [candidate for candidate in candidates if candidate[0] <= max_reprojection_px]
        if not feasible:
            return unavailable('excess_reprojection_error', **diagnostics)
        if len(feasible) > 1:
            return unavailable('multiple_pnp_candidates', **diagnostics)
        return LandmarkCandidate(feasible[0][2],
                                 'candidate_only_missing_independent_error_envelopes', diagnostics)
    except (ValueError, TypeError, AttributeError, cv2.error, np.linalg.LinAlgError):
        return unavailable('invalid_observation_or_nominal_calibration')


def estimate_rgb(rgb, survey, intrinsics):
    """Decode DICT_4X4_50 IDs from rendered RGB, then estimate a candidate."""
    if (not isinstance(rgb, np.ndarray) or rgb.dtype != np.uint8
            or rgb.ndim != 3 or rgb.shape[2] != 3):
        return LandmarkCandidate(None, 'invalid_rgb_image')
    try:
        camera_matrix(intrinsics, rgb.shape)
        parameters = cv2.aruco.DetectorParameters()
        parameters.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
        detector = cv2.aruco.ArucoDetector(
            cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50), parameters)
        corners, identities, _ = detector.detectMarkers(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY))
        observations = [] if identities is None else [
            (int(identity), np.asarray(points).reshape(4, 2))
            for identity, points in zip(identities.flatten(), corners)]
        result = estimate_observations(observations, survey, intrinsics, rgb.shape)
        # Pixel observations are diagnostics, not corners projected from truth.
        diagnostics = {**result.diagnostics,
                       'observed_corners': {str(identity): points.tolist() for identity, points in observations}}
        return LandmarkCandidate(result.pose, result.reason, diagnostics)
    except (ValueError, TypeError, AttributeError, cv2.error):
        return LandmarkCandidate(None, 'invalid_observation_or_nominal_calibration')
