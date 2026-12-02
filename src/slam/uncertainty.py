"""Depth-only evidence availability, distinct from numerical ICP support.

This provider cannot infer absolute accuracy from uncalibrated depth. It tracks
the accepted reference and explains missing evidence without reading a pose,
diagnostic truth, residual, fitness, or a map. See the derivation and paired-world
counterexamples in docs/notes/exploration-pose-evidence-validation.md.
"""
from dataclasses import asdict, dataclass
import math
from typing import Literal
from uuid import uuid4


POSE_SENSOR_VERSION = 'absolute_pose_sensor_evidence_v1'
SIMULATOR_SEED = 'simulator_assisted_initial_pose_without_error_certificate'
AUTHORED_SEED = 'authored_nominal_initial_pose_without_error_certificate'
MISSING_EVIDENCE = (
    'initial_reference_translation_and_attitude_envelope',
    'depth_scale_offset_noise_and_intrinsic_calibration_envelope',
    'body_camera_mount_calibration_envelope',
    'capture_freshness_and_static_scene_evidence',
    'globally_valid_correspondence_and_nonlinear_error_envelope',
    'accumulated_chain_error_including_correlated_bias',
)


@dataclass(frozen=True)
class PoseSensorEvidence:
    """Availability record; it deliberately cannot represent an accuracy bound.

    Future empirical/probabilistic/certified providers need distinct records
    with their derivation, operating domain and checked assumptions. This v1
    output owns no historical map bound, including for an empty observation.
    """
    frame_id: str
    observed_at_s: float | None
    reference_at_s: float | None
    accepted_increments: int
    seed_provenance: str
    history_lost: bool
    status: Literal['unavailable', 'invalid']
    reason: str
    version: str = POSE_SENSOR_VERSION
    kind: Literal['unavailable'] = 'unavailable'
    scope: str = 'absolute_camera_pose_chain_and_sensor'
    translation_bound_m: None = None
    attitude_bound_rad: None = None
    point_measurement_bound_m: None = None
    missing_evidence: tuple[str, ...] = MISSING_EVIDENCE

    def snapshot(self):
        return asdict(self)

    def unavailable_map_contract(self):
        """Compatibility with #13's consumer, without inventing map history.

        This is only an unavailable adapter. A future certified pose/sensor
        record must be combined with a real map ledger, never passed here as a
        certificate for prior map contents.
        """
        return dict(version='absolute_pose_map_upper_bound_v1', kind='unavailable',
                    scope='absolute_camera_pose_chain_and_map', frame_id=self.frame_id,
                    observed_at_s=self.observed_at_s, translation_bound_m=None,
                    attitude_bound_rad=None, historical_map_bound_m=None,
                    point_measurement_bound_m=None, reason=self.reason,
                    provider_version=self.version, provider_status=self.status)


class DepthOnlyEvidenceProvider:
    """Production provider for the current inputs: justified unavailability.

    Accepted increments are counted, not treated as independent samples. A
    rejected observation retains the accepted reference's timestamp. An invalid
    timestamp permanently invalidates this provider lifecycle because the live
    estimator may already have accepted a transform at that timestamp. Reset
    requires a new instance; it does not reset the consumer's map ledger.
    """
    def __init__(self, *, seed_provenance=SIMULATOR_SEED):
        if seed_provenance not in (SIMULATOR_SEED, AUTHORED_SEED):
            raise ValueError('Known uncertified initial-reference provenance required')
        self._declared_seed_provenance = seed_provenance
        self.frame_id = 'icp:' + uuid4().hex
        self._last_time = None
        self._reference_time = None
        self._seed_provenance = 'no_initial_reference'
        self._increments = 0
        self._history_lost = False
        self._invalid = False

    def observe(self, observed_at_s, *, accepted: bool, seeded: bool,
                support_state: str) -> PoseSensorEvidence:
        self._history_lost |= support_state in {'unobservable_motion', 'unobservable_history'}
        valid_time = (type(observed_at_s) in (int, float)
                      and math.isfinite(observed_at_s) and observed_at_s >= 0)
        stamp = float(observed_at_s) if valid_time else None
        if (not valid_time or (self._last_time is not None and stamp <= self._last_time)
                or support_state == 'invalid'):
            self._invalid = True
        if valid_time:
            self._last_time = max(stamp, self._last_time) if self._last_time is not None else stamp
        if not self._invalid and accepted:
            if seeded and self._reference_time is None:
                self._seed_provenance = self._declared_seed_provenance
                self._reference_time = stamp
            elif self._reference_time is not None and not seeded:
                self._reference_time = stamp
                self._increments += 1
            else:
                self._invalid = True  # Accepted chain without a valid seed, or reseeding.
        reason = ('invalid_evidence_lifecycle' if self._invalid else
                  'pose_history_unobservable' if self._history_lost else
                  'registration_rejected_reference_retained' if not accepted else
                  'no_certified_sensor_calibration_or_accumulated_pose_error_model')
        return PoseSensorEvidence(self.frame_id, stamp, self._reference_time,
                                  self._increments, self._seed_provenance,
                                  self._history_lost,
                                  'invalid' if self._invalid else 'unavailable', reason)
