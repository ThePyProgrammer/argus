"""E23 source-side mapping preflight, never a map writer or motion permit.

Only unavailable actual-source evidence and explicitly synthetic premises are
representable in v1. E27 adds a separate opt-in consumer in empirical_map_contract.py.
Positive synthetic conformance is not operational trust.
See docs/notes/exploration-source-to-map-contract.md for ownership and units.
"""
from dataclasses import asdict, dataclass
import math

from src.slam.uncertainty import PoseSensorEvidence


VERSION = 'source_to_map_preflight_v1'
ROLES = ('capture_binding', 'absolute_pose', 'surface_proximity',
         'first_visible_surface', 'empty_sensing_volume', 'collision_representation')
OPERATIONS = ('occupied_surface', 'free_sensing_volume', 'free_collision_volume', 'motion_clearance')


def _finite(value, *, positive=False):
    return (type(value) in (int, float) and math.isfinite(value)
            and (value > 0 if positive else value >= 0))


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _digest(value):
    return isinstance(value, str) and len(value) == 64 and all(c in '0123456789abcdef' for c in value)


@dataclass(frozen=True)
class ObservationIdentity:
    source_id: str
    lifecycle_id: str
    localization_lifecycle_id: str
    capture_id: str
    sequence: int
    epoch: int
    robot_id: str
    camera_id: str
    configuration_sha256: str
    rgb_sha256: str
    depth_sha256: str
    clock_id: str
    camera_frame_id: str
    map_frame_id: str
    observed_at_s: float
    writer_trace_sha256: str | None = None

    def __post_init__(self):
        if (any(not _text(getattr(self, k)) for k in (
                'source_id', 'lifecycle_id', 'localization_lifecycle_id', 'capture_id', 'robot_id', 'camera_id',
                'clock_id', 'camera_frame_id', 'map_frame_id'))
                or not all(_digest(v) for v in (self.configuration_sha256, self.rgb_sha256, self.depth_sha256))
                or type(self.sequence) is not int or self.sequence < 1
                or type(self.epoch) is not int or self.epoch < 0
                or not _finite(self.observed_at_s)
                or (self.writer_trace_sha256 is not None and not _digest(self.writer_trace_sha256))):
            raise ValueError('Complete observation identity and finite simulation exposure time required')


@dataclass(frozen=True)
class AdmittedDomain:
    width: int
    height: int
    intrinsics_sha256: str
    configuration_sha256: str
    cloud_config_key: str
    near_clip_m: float
    far_clip_m: float
    max_depth_m: float = 10.

    def __post_init__(self):
        if (any(type(v) is not int or v <= 0 for v in (self.width, self.height))
                or not all(_digest(v) for v in (self.intrinsics_sha256, self.configuration_sha256))
                or self.cloud_config_key != '1'
                or not all(_finite(v, positive=True) for v in (
                    self.near_clip_m, self.far_clip_m, self.max_depth_m))
                or self.max_depth_m > 10.
                or self.near_clip_m >= min(self.max_depth_m, 20., .99*self.far_clip_m)):
            raise ValueError('Explicit configuration-1 camera domain required')

    def admits(self, pixel, depth_m):
        return (isinstance(pixel, (tuple, list)) and len(pixel) == 2
                and all(type(v) is int for v in pixel)
                and 0 <= pixel[0] < self.width and 0 <= pixel[1] < self.height
                and _finite(depth_m, positive=True) and self.near_clip_m <= depth_m
                and depth_m <= min(self.max_depth_m, 20.) and depth_m < .99*self.far_clip_m)


@dataclass(frozen=True)
class EmptyVolume:
    """Closed positive-volume camera-frame box already excluding error/boundaries.

    This is a declared empty region, not an outer box of possible occupancy.
    A whole query box must fit inside ONE region; gaps between regions stay out.
    """
    lower_m: tuple
    upper_m: tuple

    def __post_init__(self):
        lower, upper = tuple(self.lower_m), tuple(self.upper_m)
        if (len(lower) != 3 or len(upper) != 3
                or any(type(v) not in (int, float) or not math.isfinite(v) for v in (*lower, *upper))
                or any(a >= b for a, b in zip(lower, upper))):
            raise ValueError('Finite closed positive-volume box required')
        object.__setattr__(self, 'lower_m', lower)
        object.__setattr__(self, 'upper_m', upper)

    def contains(self, other):
        return isinstance(other, EmptyVolume) and all(
            lo <= a < b <= hi for lo, a, b, hi in
            zip(self.lower_m, other.lower_m, other.upper_m, self.upper_m))


@dataclass(frozen=True)
class Claim:
    role: str
    level: str = 'unavailable'
    artifact_id: str | None = None

    def __post_init__(self):
        if (self.role not in ROLES or self.level not in (
                'unavailable', 'empirical_fixture', 'synthetic_assumption')
                or (self.level != 'unavailable' and not _text(self.artifact_id))
                or (self.artifact_id is not None and not _text(self.artifact_id))):
            raise ValueError('Known role, distinct evidence class and nonempty supporting artifact required')


@dataclass(frozen=True)
class SourceMapHandoff:
    origin: str
    claims: tuple
    identity: ObservationIdentity | None = None
    domain: AdmittedDomain | None = None
    surface_support_radius_m: float | None = None
    empty_sensing_volumes: tuple = ()
    empty_collision_volumes: tuple = ()
    sensing_geometry_id: str | None = None
    collision_geometry_id: str | None = None
    provider_reason: str = 'no_actual_source_verifier_in_v1'
    provider_observed_at_s: float | None = None
    provider_reference_at_s: float | None = None
    provider_status: str = 'unavailable'
    pose_provider_frame_id: str | None = None
    seed_provenance: str | None = None
    history_lost: bool = False

    def __post_init__(self):
        claims = tuple(self.claims)
        sensing, collision = tuple(self.empty_sensing_volumes), tuple(self.empty_collision_volumes)
        if (self.origin not in ('actual_source_unavailable', 'synthetic_premises')
                or len(claims) != len(ROLES) or any(not isinstance(c, Claim) for c in claims)
                or {c.role for c in claims} != set(ROLES)
                or (self.identity is not None and not isinstance(self.identity, ObservationIdentity))
                or (self.domain is not None and not isinstance(self.domain, AdmittedDomain))
                or (self.surface_support_radius_m is not None and not _finite(self.surface_support_radius_m))
                or any(not isinstance(v, EmptyVolume) for v in (*sensing, *collision))
                or any(v is not None and not _text(v) for v in (
                    self.sensing_geometry_id, self.collision_geometry_id,
                    self.pose_provider_frame_id, self.seed_provenance))
                or not _text(self.provider_reason) or type(self.history_lost) is not bool):
            raise ValueError('Typed source-map handoff required')
        if (self.provider_status not in ('unavailable', 'invalid')
                or any(v is not None and not _finite(v) for v in (
                    self.provider_observed_at_s, self.provider_reference_at_s))):
            raise ValueError('Finite declared provider times and unavailable/invalid status required')
        if self.origin == 'actual_source_unavailable' and (
                any(c.level != 'unavailable' for c in claims)
                or self.surface_support_radius_m is not None or sensing or collision):
            raise ValueError('v1 cannot publish positive actual-source evidence')
        object.__setattr__(self, 'claims', claims)
        object.__setattr__(self, 'empty_sensing_volumes', sensing)
        object.__setattr__(self, 'empty_collision_volumes', collision)

    def snapshot(self):
        return dict(version=VERSION, **asdict(self), operational_updates_allowed=False,
            metric_status='unavailable', translation_bound_m=None, attitude_bound_rad=None,
            point_measurement_bound_m=None, historical_map_owner='issue_13',
            map_update_model_owner='issue_19', future_motion_owner='issue_13')


def current_source_map_handoff(evidence):
    """Adapt the actual typed unavailable provider without inventing capture IDs.

    This is an opt-in consumer API, not a change to the production SLAM result.
    Its provider frame is a localization identity, NOT a verified map transform.
    """
    if not isinstance(evidence, PoseSensorEvidence):
        raise ValueError('Actual typed depth-only evidence required; diagnostics are not source attestations')
    return SourceMapHandoff('actual_source_unavailable', tuple(Claim(r) for r in ROLES),
        provider_reason=evidence.reason, pose_provider_frame_id=evidence.frame_id,
        provider_observed_at_s=evidence.observed_at_s, provider_reference_at_s=evidence.reference_at_s,
        provider_status=evidence.status,
        seed_provenance=evidence.seed_provenance, history_lost=evidence.history_lost)


@dataclass(frozen=True)
class MapPreflight:
    status: str
    operation: str
    origin: str | None
    refusal_reasons: tuple
    support_kind: str | None = None

    def __post_init__(self):
        if (self.status not in ('refused', 'conditional_only')
                or (self.status == 'conditional_only' and (
                    self.origin != 'synthetic_premises' or self.refusal_reasons or self.support_kind is None))
                or (self.status == 'refused' and (not self.refusal_reasons or self.support_kind is not None))):
            raise ValueError('Only refusal or explicit synthetic conformance is representable')
        object.__setattr__(self, 'refusal_reasons', tuple(self.refusal_reasons))

    def snapshot(self):
        return dict(version=VERSION, **asdict(self), operational_updates_allowed=False,
            metric_status='unavailable', translation_bound_m=None, attitude_bound_rad=None,
            point_measurement_bound_m=None, physical_motion_clearance=None)


def assess_map_request(handoff, *, expected_identity, now_s, pixel, axial_depth_m,
                       operation, region=None, clock_uncertainty_s=0., max_age_s=.010):
    """Check applicability/claim separation; never apply occupied/free updates.

    All positive v1 results are explicitly conditional on synthetic premises.
    No ray carving, probabilistic inference, history or swept-body computation.
    """
    if not isinstance(handoff, SourceMapHandoff):
        return MapPreflight('refused', str(operation), None, ('source_evidence_missing_or_wrong_type',))
    if not isinstance(operation, str):
        return MapPreflight('refused', str(operation), handoff.origin, ('unsupported_map_operation',))
    reasons = []
    if operation not in OPERATIONS:
        reasons.append('unsupported_map_operation')
    if handoff.origin == 'actual_source_unavailable':
        reasons.append('actual_source_evidence_unavailable')
    identity = handoff.identity
    if identity is None:
        reasons.append('capture_identity_missing')
    elif not isinstance(expected_identity, ObservationIdentity):
        reasons.append('expected_capture_identity_missing')
    else:
        for key, value in asdict(identity).items():
            if value != getattr(expected_identity, key):
                reasons.append(key+'_mismatch')
    if not all(_finite(v) for v in (now_s, clock_uncertainty_s, max_age_s)):
        reasons.append('invalid_decision_clock')
    elif identity is not None:
        age = now_s-identity.observed_at_s
        if age < 0:
            reasons.append('decision_before_capture')
        elif not math.isfinite(age+clock_uncertainty_s) or age+clock_uncertainty_s > max_age_s:
            reasons.append('stale_capture')
    if _finite(max_age_s) and max_age_s > .010:
        reasons.append('age_policy_exceeds_approved_limit')
    domain = handoff.domain
    if domain is None:
        reasons.append('source_domain_missing')
    else:
        if identity is not None and domain.configuration_sha256 != identity.configuration_sha256:
            reasons.append('domain_configuration_mismatch')
        if not domain.admits(pixel, axial_depth_m):
            reasons.append('pixel_or_axial_depth_outside_domain')
    if handoff.history_lost:
        reasons.append('pose_history_unobservable')
    if handoff.provider_status == 'invalid':
        reasons.append('pose_provider_invalid')
    roles = {c.role: c.level for c in handoff.claims}
    required = ['capture_binding', 'absolute_pose', 'surface_proximity']
    if operation in ('free_sensing_volume', 'free_collision_volume'):
        required += ['first_visible_surface', 'empty_sensing_volume']
        if not isinstance(region, EmptyVolume):
            reasons.append('positive_volume_query_required')
        elif not any(v.contains(region) for v in handoff.empty_sensing_volumes):
            reasons.append('query_not_contained_in_empty_sensing_volume')
    if operation == 'free_collision_volume':
        required += ['collision_representation']
        if not _text(handoff.collision_geometry_id):
            reasons.append('collision_geometry_identity_missing')
        if isinstance(region, EmptyVolume) and not any(v.contains(region) for v in handoff.empty_collision_volumes):
            reasons.append('query_not_contained_in_empty_collision_volume')
    if operation == 'motion_clearance':
        reasons.append('body_history_and_future_motion_owned_by_issue_13')
    for role in required:
        if roles[role] != 'synthetic_assumption':
            reasons.append(role+'_premise_unavailable')
    if handoff.surface_support_radius_m is None:
        reasons.append('surface_support_radius_unavailable')
    if not _text(handoff.sensing_geometry_id):
        reasons.append('sensing_geometry_identity_missing')
    support = {'occupied_surface': 'local_surface_support_only',
               'free_sensing_volume': 'local_empty_sensing_support_only',
               'free_collision_volume': 'local_empty_collision_support_only'}.get(operation)
    return MapPreflight('refused' if reasons else 'conditional_only', operation,
                       handoff.origin, tuple(reasons), None if reasons else support)
