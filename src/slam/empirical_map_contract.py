"""E27 experimental sensing-surface consumer; no production map writes."""
from dataclasses import asdict, dataclass

from src.slam.empirical_rgbd_provider import EmpiricalRGBDEvidence
# Preserve the former module's static metadata aliases; results carry actual IDs.
from src.slam.empirical_rgbd_provider import POLICY_ID, REPORT_SHA256
from src.slam.source_map_contract import ObservationIdentity, _finite


@dataclass(frozen=True)
class EmpiricalMapPreflight:
    """Experimental surface samples only; no production map or solid-volume claim."""
    status: str
    operation: str
    refusal_reasons: tuple
    identity: ObservationIdentity | None = None
    provider_lifecycle_id: str | None = None
    policy_id: str | None = None
    qualification_report_sha256: str | None = None
    qualification_stage: int | None = None

    def __post_init__(self):
        positive = self.status == 'experimental_surface_support'
        if (self.status not in ('refused', 'experimental_surface_support')
                or (positive and (self.operation != 'occupied_surface' or self.refusal_reasons
                    or not isinstance(self.identity, ObservationIdentity) or not self.provider_lifecycle_id
                    or not self.policy_id or not self.qualification_report_sha256))
                or (not positive and not self.refusal_reasons)):
            raise ValueError('Scoped experimental sample support or explicit refusal required')
        object.__setattr__(self, 'refusal_reasons', tuple(self.refusal_reasons))

    def snapshot(self):
        return dict(version='experimental_source_to_map_preflight_v1', **asdict(self),
            kind='experimental_empirical_allowance',
            support_kind='sensing_surface_sample_neighbourhood' if self.status == 'experimental_surface_support' else None,
            operational_updates_allowed=False, occupied_volume_verified=False,
            first_visible_surface_verified=False, empty_space_verified=False,
            collision_clearance_verified=False, translation_bound_m=None,
            attitude_bound_rad=None, point_measurement_bound_m=None,
            historical_map_bound_m=None, historical_map_owner='issue_13',
            future_motion_owner='issue_13', map_update_model_owner='issue_19')


def assess_empirical_map_request(evidence, *, expected_identity, now_s, operation,
                                 clock_uncertainty_s=0., representation='sensing'):
    """Consume E27 typed packets with exact identity and fixed 10 ms expiry.

    Positive output supports sample neighbourhoods in an experimental sensing
    map. It does not fill those balls/voxels, carve rays, clear a floor/trajectory
    or validate collision geometry. The caller owns current expected identity;
    a snapshot or matching SHA alone cannot redeem an owned capture capability.
    """
    reasons = []
    if not isinstance(evidence, EmpiricalRGBDEvidence):
        reasons.append('missing_typed_empirical_evidence')
    else:
        if evidence.status != 'experimental_support':
            reasons.append('empirical_support_unavailable:' + evidence.reason)
        if not isinstance(expected_identity, ObservationIdentity) or evidence.identity != expected_identity:
            reasons.append('capture_frame_clock_or_lifecycle_mismatch')
        stamp = None if evidence.identity is None else evidence.identity.observed_at_s
        if not all(_finite(v) for v in (stamp, now_s, clock_uncertainty_s)):
            reasons.append('invalid_age_or_clock_uncertainty')
        elif now_s < stamp or now_s - stamp + clock_uncertainty_s > .010:
            reasons.append('stale_or_future_empirical_evidence')
    if operation != 'occupied_surface':
        reasons.append('no_first_visible_empty_collision_or_motion_evidence')
    if representation != 'sensing':
        reasons.append('sensing_surface_is_not_collision_geometry')
    return EmpiricalMapPreflight('refused' if reasons else 'experimental_surface_support',
        str(operation), tuple(reasons),
        evidence.identity if isinstance(evidence, EmpiricalRGBDEvidence) else None,
        evidence.provider_lifecycle_id if isinstance(evidence, EmpiricalRGBDEvidence) else None,
        evidence.policy_id if isinstance(evidence, EmpiricalRGBDEvidence) else None,
        evidence.qualification_report_sha256 if isinstance(evidence, EmpiricalRGBDEvidence) else None,
        evidence.qualification_stage if isinstance(evidence, EmpiricalRGBDEvidence) else None)


