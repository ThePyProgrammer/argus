"""Actual depth ICP and independent RGB-D candidates in one owned decision.

Stepped qualification intake with an explicit opt-in empirical publication policy.
The explicit nominal seed is uncertified. Simulator truth is never supplied.
"""
from dataclasses import dataclass, field
import json
import math
from threading import RLock
import time

import numpy as np

from src.bridge.capture_session import CaptureBindingError
from src.bridge.sensor_types import CameraIntrinsics, SensorFrame
from src.slam.empirical_rgbd_provider import EmpiricalRGBDEvidence, TrackedCameraPose, capture_identity
from src.slam.owned_rgb_reference import OwnedReferenceResult
from src.slam.scene_rgbd_reference import SceneRGBDReference, SceneRGBDResult
from src.slam.slam_pipeline import SLAMPipeline
from src.slam.uncertainty import AUTHORED_SEED


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def nominal_camera_mount():
    """Nominal E26 checked root-camera recipe, not bounded physical calibration."""
    mount = np.eye(4)
    mount[:3, :3] = [[0., 0., -1.], [-1., 0., 0.], [0., 1., 0.]]
    mount[:3, 3] = [.4, 0., .05]
    return mount


@dataclass(frozen=True)
class OwnedSLAMObservation:
    status: str
    reason: str
    tracked: TrackedCameraPose | None = None
    independent: SceneRGBDResult | None = None
    _registration_json: bytes = field(default=b'{}', repr=False)
    adapter_fault: str | None = None
    elapsed_wall_s: float = 0.
    empirical: EmpiricalRGBDEvidence | None = None

    def __post_init__(self):
        if (self.status not in ('processed', 'invalid') or not isinstance(self.reason, str)
                or not self.reason or type(self.elapsed_wall_s) not in (int, float)
                or not math.isfinite(self.elapsed_wall_s) or self.elapsed_wall_s < 0
                or not isinstance(self._registration_json, bytes)):
            raise ValueError('Current owned processing result or explicit refusal required')
        if self.empirical is not None and not isinstance(self.empirical, EmpiricalRGBDEvidence):
            raise ValueError('Typed empirical packet required')
        if self.status == 'processed':
            if not isinstance(self.tracked, TrackedCameraPose) or not isinstance(self.independent, SceneRGBDResult):
                raise ValueError('Matched actual tracker/reference result required')
            binding = self.independent.reference.binding
            if (binding is None or self.tracked.identity != capture_identity(binding.capture,
                    localization_lifecycle_id=self.tracked.identity.localization_lifecycle_id,
                    map_frame_id=self.tracked.identity.map_frame_id)):
                raise ValueError('Tracker and independent reference must share exact owned capture')
            if self.empirical is not None and (self.empirical.identity != self.tracked.identity
                    or self.empirical.binding is not binding):
                raise ValueError('Empirical result must retain the same observation and postcheck binding')
        elif self.tracked is not None or self.independent is not None or self._registration_json != b'{}':
            raise ValueError('Invalid integration must not retain old or partially updated candidates')
        if self.empirical is not None and (not isinstance(self.empirical, EmpiricalRGBDEvidence)
                or (self.status == 'invalid' and self.empirical.status == 'experimental_support')):
            raise ValueError('Invalid integration cannot publish positive experimental evidence')

    def registration_snapshot(self):
        return json.loads(self._registration_json)

    def snapshot(self):
        from dataclasses import asdict

        return dict(version='owned_slam_rgbd_observation_v1', kind='capture_bound_tracked_rgbd_candidate',
            status=self.status, reason=self.reason, elapsed_wall_s=self.elapsed_wall_s,
            adapter_fault=self.adapter_fault,
            tracked=None if self.tracked is None else asdict(self.tracked),
            independent=None if self.independent is None else self.independent.snapshot(),
            registration=self.registration_snapshot(),
            actual_slam_pipeline_used=self.status == 'processed', simulator_truth_input_used=False,
            seed_certified=False, empirical_policy_extended=self.empirical is not None,
            empirical_pose_surface=None if self.empirical is None else self.empirical.snapshot(), metric_status='unavailable',
            translation_bound_m=None, attitude_bound_rad=None, point_measurement_bound_m=None,
            historical_map_bound_m=None, operational_updates_allowed=False,
            first_visible_surface_verified=False, empty_space_verified=False,
            collision_clearance_verified=False, production_exploration_backend_registered=False,
            historical_map_owner='issue_13', future_motion_owner='issue_13', map_update_model_owner='issue_19')


class OwnedSLAMReference:
    """Own one actual SLAM lifecycle tied to one acquisition lifecycle.

    A public observation contains no live pipeline/model handles. Internal SLAM
    clouds are diagnostic; this adapter inserts no independent map/free space.
    New source/backend lifecycle requires a fresh coordinated adapter, not an
    automatic reset that could erase history. Partial-processing faults latch.
    """
    def __init__(self, reference, *, initial_pose, empirical_policy=None):
        if not isinstance(reference, SceneRGBDReference):
            raise ValueError('Scene-checked owned reference required')
        self._reference = reference
        self._source = reference._source
        self._policy = None
        if empirical_policy is not None:
            from src.slam.stepped_empirical_policy import POLICY_ID, SteppedEmpiricalPolicy
            if empirical_policy != POLICY_ID:
                raise ValueError('Known explicitly selected stepped empirical policy required')
            self._policy = SteppedEmpiricalPolicy(reference)
        audit = reference.audit_snapshot()
        self._world_frame = audit['world_frame_id']
        self._pipeline = SLAMPipeline(CameraIntrinsics(**audit['intrinsics']), cloud_config_key='1',
            initial_pose=initial_pose, initial_pose_provenance=AUTHORED_SEED)
        self._acquisition_id = self._source.lifecycle_id
        self._localization_id = self._pipeline.evidence_provider.frame_id
        self._last_stamp = None
        self._fault = None
        self._lock = RLock()

    def process_capture(self, capture):
        started = time.perf_counter()
        with self._lock:
            tracker_entered = False

            def compute(exposure):
                nonlocal tracker_entered
                if self._fault is not None:
                    raise CaptureBindingError('integration_fault_latched:' + self._fault)
                if exposure.lifecycle_id != self._acquisition_id:
                    self._fault = 'acquisition_lifecycle_changed'
                    raise CaptureBindingError(self._fault)
                if self._pipeline.evidence_provider.frame_id != self._localization_id:
                    self._fault = 'localization_lifecycle_changed'
                    raise CaptureBindingError(self._fault)
                if self._last_stamp is not None and exposure.simulation_time_s <= self._last_stamp:
                    raise CaptureBindingError('duplicate_or_backward_capture_time')
                frame = SensorFrame(exposure.rgb, exposure.depth, None, exposure.simulation_time_s,
                                    body_from_camera=nominal_camera_mount())
                tracker_entered = True
                pose = self._pipeline.process_frame(frame)
                self._last_stamp = exposure.simulation_time_s
                tracked = TrackedCameraPose(capture_identity(exposure,
                    localization_lifecycle_id=self._localization_id, map_frame_id=self._world_frame),
                    pose, AUTHORED_SEED)
                registration = _json(self._pipeline.registration_metrics)
                candidate = self._reference._compute_capture(exposure)
                prepared = None if self._policy is None else self._policy._prepare(
                    exposure, tracked, self._pipeline.pose_support, candidate)
                return tracked, registration, candidate, prepared

            try:
                bound = self._source.decide(capture, robot_id='robot_a', camera_id='A', consumer=compute)
                tracked, registration, candidate, prepared = bound.value
                status, reason, pose, diagnostics, points = candidate
                reference = OwnedReferenceResult(status, reason, self._reference._nominal._context_json,
                    diagnostics, pose, bound.binding, time.perf_counter()-started)
                independent = SceneRGBDResult(reference, self._reference._audit, points)
                empirical = None
                if prepared is not None:
                    empirical = EmpiricalRGBDEvidence(binding=bound.binding, **prepared)
                    metrics = json.loads(registration)
                    metrics['pose_sensor_empirical'] = empirical.snapshot()
                    self._pipeline.registration_metrics['pose_sensor_empirical'] = metrics['pose_sensor_empirical']
                    registration = _json(metrics)
                return OwnedSLAMObservation('processed', 'actual_tracker_and_independent_candidate',
                    tracked, independent, registration, elapsed_wall_s=time.perf_counter()-started, empirical=empirical)
            except Exception as error:
                if tracker_entered:
                    self._fault = 'partial_processing_failed:' + type(error).__name__
                empirical = None
                if self._policy is not None:
                    empirical = EmpiricalRGBDEvidence(**self._policy.refusal(
                        'owned_processing_refused:' + type(error).__name__ + ':' + str(error), status='invalid',
                        latch=self._fault is not None, support=self._pipeline.pose_support))
                    self._pipeline.registration_metrics['pose_sensor_empirical'] = empirical.snapshot()
                return OwnedSLAMObservation('invalid', type(error).__name__ + ':' + str(error),
                    adapter_fault=self._fault, elapsed_wall_s=time.perf_counter()-started, empirical=empirical)
