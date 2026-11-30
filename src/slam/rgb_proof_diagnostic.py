"""Unregistered RGB/acquisition-to-conditional-proof experiment.

Numerical premises are caller-supplied hypotheses, never decoded certificates.
The metadata audit checks integrity, not their truth or their binding to this
numerical model. Neither successful timings nor conditional radii permit motion.
"""
from dataclasses import dataclass, field
import math
import time

import numpy as np

from src.bridge.sensor_types import CameraIntrinsics
from src.slam.compiled_radial import solve_compiled_radial_pose
from src.slam.enclosure_intervals import Interval, interval_midpoint
from src.slam.landmark_reference import camera_matrix, estimate_rgb
from src.slam.pose_enclosure import AssociationHypothesis, PoseDomain, PoseEnclosureProblem
from src.slam.radial_pose import RadialPoseProblem
from src.slam.radial_pose_refinement import FixedRadialWeights
from src.slam.reference_evidence import (
    MAX_AGE, ROLES, ReferenceEvidenceAuditor, _document, _time,
)


@dataclass(frozen=True)
class DiagnosticAssociation:
    hypothesis_id: str
    marker_points: dict[int, Interval]
    domains: tuple[PoseDomain, ...]

    def __post_init__(self):
        if (not isinstance(self.marker_points, dict) or len(self.marker_points) < 3
                or any(type(k) is not int for k in self.marker_points)
                or any(not isinstance(p, Interval) or p.lo.shape != (4, 3)
                       for p in self.marker_points.values())):
            raise ValueError('Explicit bounded corners for at least three marker IDs required')
        # Share the solver's identity/domain validation; freeze the mapping order.
        points = dict(sorted(self.marker_points.items()))
        checked = AssociationHypothesis(self.hypothesis_id,
            Interval(np.concatenate([p.lo for p in points.values()]),
                     np.concatenate([p.hi for p in points.values()])), self.domains)
        object.__setattr__(self, 'marker_points', points)
        object.__setattr__(self, 'domains', checked.domains)


@dataclass(frozen=True)
class DiagnosticPremises:
    nominal_intrinsics: CameraIntrinsics
    intrinsic_envelope: Interval
    associations: tuple[DiagnosticAssociation, ...]
    radius_px: float
    world_frame_id: str

    def __post_init__(self):
        camera = self.nominal_intrinsics
        camera_matrix(camera, (camera.height, camera.width, 3))
        k = np.array([camera.fx, camera.fy, camera.cx, camera.cy])
        if (not isinstance(self.intrinsic_envelope, Interval)
                or self.intrinsic_envelope.lo.shape != (4,)
                or (self.intrinsic_envelope.lo[:2] <= 0).any()
                or (k < self.intrinsic_envelope.lo).any() or (k > self.intrinsic_envelope.hi).any()
                or type(self.radius_px) not in (int, float)
                or not math.isfinite(self.radius_px) or self.radius_px < 0):
            raise ValueError('Explicit finite pixel/intrinsic envelopes required')
        associations = tuple(self.associations)
        if (not associations or any(not isinstance(a, DiagnosticAssociation) for a in associations)
                or len({a.hypothesis_id for a in associations}) != len(associations)
                or any(tuple(a.marker_points) != tuple(associations[0].marker_points) for a in associations)
                or not isinstance(self.world_frame_id, str) or not self.world_frame_id.strip()):
            raise ValueError('Every explicit association must explain the same marker set')
        object.__setattr__(self, 'associations', associations)


@dataclass(frozen=True)
class DiagnosticCapture:
    rgb: np.ndarray
    bundle: bytes | None
    payloads: dict[str, bytes]
    acquisition_kind: str  # Descriptive only: simulated/replay/physical are not attestations.


@dataclass(frozen=True)
class SimulationClock:
    """Explicit caller-declared clock; no capture or writer attestation implied."""
    clock_id: str
    read_s: object

    def __post_init__(self):
        if not isinstance(self.clock_id, str) or not self.clock_id.strip() or not callable(self.read_s):
            raise ValueError('Named simulation-clock reader required')


def measured_model(candidate, premises):
    """Transfer measured pixels in numeric ID/encoded-corner order, never PnP pose."""
    if candidate.pose is None:
        raise ValueError('RGB candidate unavailable:' + candidate.reason)
    observations = candidate.diagnostics.get('observed_corners')
    expected = tuple(premises.associations[0].marker_points)
    if (not isinstance(observations, dict)
            or set(observations) != {str(k) for k in expected}):
        raise ValueError('Exact declared marker set required')
    corners = [np.asarray(observations[str(k)], dtype=np.float64) for k in expected]
    if any(p.shape != (4, 2) for p in corners):
        raise ValueError('Four measured corners per marker required')
    centers = np.concatenate(corners)
    camera = premises.nominal_intrinsics
    if (centers.shape != (4 * len(expected), 2) or not np.isfinite(centers).all()
            or (centers < 0).any() or (centers[:, 0] >= camera.width).any()
            or (centers[:, 1] >= camera.height).any()):
        raise ValueError('Invalid measured corners')
    hypotheses = tuple(AssociationHypothesis(a.hypothesis_id,
        Interval(np.concatenate([p.lo for p in a.marker_points.values()]),
                 np.concatenate([p.hi for p in a.marker_points.values()])), a.domains)
        for a in premises.associations)
    pixels = Interval.point(centers) + Interval(-premises.radius_px, premises.radius_px)
    return RadialPoseProblem(PoseEnclosureProblem(pixels, premises.intrinsic_envelope,
        hypotheses, premises.world_frame_id), Interval.point(centers), premises.radius_px)


@dataclass(frozen=True)
class RGBProofDiagnostic:
    reason: str
    issues: tuple[str, ...]
    acquisition_kind: str | None
    elapsed_wall_s: float | None
    wall_started_at_s: float | None = None
    wall_finished_at_s: float | None = None
    simulation_started_at_s: float | None = None
    simulation_decision_at_s: float | None = None
    simulation_clock_id: str | None = None
    stage_wall_s: dict = field(default_factory=dict)
    candidate: dict | None = None
    proof: dict | None = None
    audit: dict | None = None
    declared_simulation_age_upper_s: float | None = None
    declared_simulation_freshness: str = 'unavailable'
    clock_policy: str = 'simulation_age_wall_cost_v1'
    kind: str = 'conditional_rgb_proof_diagnostic'
    metric_status: str = 'unavailable'
    translation_bound_m: None = None
    attitude_bound_rad: None = None
    point_measurement_bound_m: None = None

    def __post_init__(self):
        if (self.metric_status != 'unavailable' or self.kind != 'conditional_rgb_proof_diagnostic'
                or self.clock_policy != 'simulation_age_wall_cost_v1'
                or any(v is not None for v in (self.translation_bound_m, self.attitude_bound_rad,
                                               self.point_measurement_bound_m))):
            raise ValueError('Diagnostic cannot authorize metric permission')

    def snapshot(self):
        from dataclasses import asdict
        return dict(version='rgb_proof_diagnostic_v2', **asdict(self),
            numerical_premises_bound_to_artifacts=False, exposure_clock_trusted=False,
            capture_epoch_verified=False, wall_deadline_s=None,
            wall_elapsed_over_10ms=None if self.elapsed_wall_s is None else self.elapsed_wall_s > .010,
            simulation_age_limit_s=.010,
            missing_evidence=['independently_justified_numerical_inputs_and_complete_domain',
                              'trusted_exposure_clock_and_acquisition',
                              'reviewed_arithmetic_and_operational_provider_delivery'])


def run_rgb_proof_diagnostic(acquire, premises, weights, auditor, *, simulation_clock=None, clock=time.perf_counter):
    """Measure a synchronous acquisition through proof and final declared-age check.

    Bundle/validity times use the explicit simulation clock matching the audit
    context. ``clock`` measures wall cost only, without a wall deadline. Both
    readers must be nonnegative and monotonic during this call. The caller's
    acquisition/clock declarations remain untrusted, including for fresh renders.
    No reference result, bound, PnP pose or truth centers the supplied domains.
    """
    stages, issues = {}, []
    started = last = finished = None
    sim_started = sim_last = sim_finished = None
    capture = candidate = proof = audit = None
    age = None
    freshness = 'unavailable'

    def stamp():
        nonlocal last
        now = clock()
        if (type(now) not in (int, float) or not math.isfinite(now) or now < 0
                or (last is not None and now < last)):
            raise ValueError('Invalid or backward diagnostic clock')
        last = now
        return now

    def stage(name, operation):
        before = stamp()
        try:
            return operation()
        finally:
            stages[name] = stamp() - before

    def simulation_stamp():
        nonlocal sim_last
        now = simulation_clock.read_s()
        if (type(now) not in (int, float) or not math.isfinite(now) or now < 0
                or (sim_last is not None and now < sim_last)):
            raise ValueError('Invalid or backward simulation clock')
        sim_last = now
        return now

    try:
        started = stamp()
        if (not isinstance(premises, DiagnosticPremises) or not isinstance(weights, FixedRadialWeights)
                or not isinstance(auditor, ReferenceEvidenceAuditor)):
            raise ValueError('Explicit hypothetical premises, weights and audit context required')
        if (not isinstance(simulation_clock, SimulationClock)
                or simulation_clock.clock_id != auditor.context.clock_id):
            raise ValueError('Explicit matching simulation clock required; no wall-clock fallback')
        sim_started = simulation_stamp()
        camera = premises.nominal_intrinsics
        if (premises.world_frame_id != auditor.context.world_frame_id
                or (camera.width, camera.height) != (auditor.context.width, auditor.context.height)):
            raise ValueError('Numerical context differs from audit context')
        capture = stage('acquisition', acquire)
        if not isinstance(capture, DiagnosticCapture) or capture.acquisition_kind != 'simulated':
            raise ValueError('Simulation clock policy requires a simulated acquisition')

        def snapshot():
            if (not isinstance(capture.rgb, np.ndarray) or capture.rgb.dtype != np.uint8
                    or capture.rgb.shape != (camera.height, camera.width, 3)):
                raise ValueError('RGB shape/type differs from numerical context')
            rgb = capture.rgb.copy()
            rgb.setflags(write=False)
            return DiagnosticCapture(rgb, capture.bundle, dict(capture.payloads), capture.acquisition_kind)

        capture = stage('snapshot', snapshot)
        nominal = {k: interval_midpoint(v) for k, v in premises.associations[0].marker_points.items()}
        candidate = stage('extraction', lambda: estimate_rgb(capture.rgb, nominal, camera,
                                                          corner_method='edge_lines_half_tls'))
        model = stage('model', lambda: measured_model(candidate, premises))
        proof = stage('proof', lambda: solve_compiled_radial_pose(model, weights))
        if not proof.enclosure.search_complete:
            issues.append('conditional_proof_unavailable')
    except Exception as error:
        issues.append('diagnostic_failed:' + type(error).__name__ + ':' + str(error))

    # Audit even an algorithm failure; a failure must not hide stale/missing input.
    deadlines = None
    if isinstance(capture, DiagnosticCapture) and isinstance(auditor, ReferenceEvidenceAuditor):
        try:
            audit = stage('audit', lambda: auditor.inspect(capture.bundle, capture.payloads,
                capture.rgb, decision_time_s=simulation_stamp()))
            if audit.consistency != 'consistent':
                issues.extend(audit.issues)
            if audit.consistency == 'consistent' or 'capture_age_exceeded' in audit.issues:
                # Reuse the audited exact-decimal parser, not a float tolerance.
                # All payloads are immutable bytes in our private map snapshot.
                def final_deadlines():
                    bundle = _document(capture.bundle)
                    c = bundle['capture']
                    exposure, error = _time(c['exposure_at_s']), _time(c['clock_error_s'])
                    expiry = min(_time(_document(capture.payloads[bundle['artifacts'][role]])['valid_until_s'])
                                 for role in ROLES)
                    return exposure, error, expiry
                deadlines = stage('deadline_inputs', final_deadlines)
        except Exception as error:
            issues.append('audit_failed:' + type(error).__name__ + ':' + str(error))
    candidate_snapshot = proof_snapshot = audit_snapshot = None
    try:
        def result_snapshots():
            return (None if candidate is None else candidate.snapshot(),
                    None if proof is None else proof.snapshot(),
                    None if audit is None else audit.snapshot())
        candidate_snapshot, proof_snapshot, audit_snapshot = stage('result_snapshot', result_snapshots)
    except Exception as error:
        issues.append('result_snapshot_failed:' + type(error).__name__ + ':' + str(error))
    try:
        if sim_started is not None:
            sim_finished = simulation_stamp()
    except Exception as error:
        issues.append('simulation_decision_clock_failed:' + type(error).__name__ + ':' + str(error))
    try:
        # This boundary includes acquisition, metadata generation, extraction,
        # all proof work, audit hashing/parsing and final deadline parsing.
        finished = stamp()
        elapsed = None if started is None else finished - started
    except Exception as error:
        elapsed = None
        issues.append('wall_decision_clock_failed:' + type(error).__name__ + ':' + str(error))
    try:
        if deadlines is not None and sim_finished is not None:
            exposure, error, expiry = deadlines
            exact_age = _time(sim_finished) - exposure + error
            age = float(exact_age)
            if not 0 <= exact_age <= MAX_AGE:
                issues.append('capture_age_exceeded_after_audit')
                freshness = 'expired'
            elif _time(sim_finished) > expiry:
                issues.append('artifact_expired_after_audit')
                freshness = 'expired'
            elif elapsed is not None and capture.acquisition_kind == 'simulated':
                freshness = 'declared_only_within_10ms'
    except Exception as error:
        issues.append('simulation_deadline_failed:' + type(error).__name__ + ':' + str(error))
    return RGBProofDiagnostic(
        reason='diagnostic_complete_missing_independent_evidence' if not issues else 'diagnostic_unavailable',
        issues=tuple(issues), acquisition_kind=capture.acquisition_kind if isinstance(capture, DiagnosticCapture) else None,
        elapsed_wall_s=elapsed, wall_started_at_s=started,
        wall_finished_at_s=finished if elapsed is not None else None, stage_wall_s=stages,
        simulation_started_at_s=sim_started, simulation_decision_at_s=sim_finished,
        simulation_clock_id=simulation_clock.clock_id if isinstance(simulation_clock, SimulationClock) else None,
        candidate=candidate_snapshot, proof=proof_snapshot, audit=audit_snapshot,
        declared_simulation_age_upper_s=age, declared_simulation_freshness=freshness)
