"""E22 finite-fixture surface consistency, not a sensor accuracy certificate.

Reference surfaces are authored/scoring inputs, never inferred from readback.
Double-precision closest-surface equations provide an independent computation
from the renderer, not independent physical metrology or selected-face proof.
No renderer, simulator state, pose estimator or navigation policy is invoked.
"""
from dataclasses import asdict, dataclass, field
import math

import numpy as np


SURFACE_LIMIT_M = .0021002
AXIAL_LIMIT_M = .001
MIN_FOREGROUND_POINTS = 64


def _number(value):
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, float, np.integer, np.floating)):
        raise ValueError('Finite nonboolean reference number required')
    result = float(value)
    if not math.isfinite(result):
        raise ValueError('Finite reference number required')
    return result


def _vector(values):
    result = tuple(_number(v) for v in values)
    if len(result) != 3:
        raise ValueError('Three reference coordinates required')
    return result


@dataclass(frozen=True)
class ReferencePlane:
    normal: tuple
    offset_m: float

    def __post_init__(self):
        normal = _vector(self.normal)
        norm = math.sqrt(sum(v*v for v in normal))
        if not math.isfinite(norm) or norm <= 0:
            raise ValueError('Nonzero finite plane normal required')
        object.__setattr__(self, 'normal', tuple(v/norm for v in normal))
        object.__setattr__(self, 'offset_m', _number(self.offset_m)/norm)

    def distances(self, points):
        return np.abs(points @ np.asarray(self.normal) + self.offset_m)


@dataclass(frozen=True)
class ReferenceSphere:
    center: tuple
    radius_m: float

    def __post_init__(self):
        object.__setattr__(self, 'center', _vector(self.center))
        radius = _number(self.radius_m)
        if radius <= 0:
            raise ValueError('Positive sphere radius required')
        object.__setattr__(self, 'radius_m', radius)

    def distances(self, points):
        return np.abs(np.linalg.norm(points-np.asarray(self.center), axis=1)-self.radius_m)


@dataclass(frozen=True)
class ReferenceBox:
    center: tuple
    rotation: tuple
    halfsize: tuple

    def __post_init__(self):
        center, size = _vector(self.center), _vector(self.halfsize)
        matrix = tuple(_vector(row) for row in self.rotation)
        r = np.asarray(matrix)
        if (r.shape != (3, 3) or min(size) <= 0 or
                not np.allclose(r.T @ r, np.eye(3), atol=1e-12, rtol=0) or
                not np.isclose(np.linalg.det(r), 1., atol=1e-12, rtol=0)):
            raise ValueError('Positive box and proper reference rotation required')
        object.__setattr__(self, 'center', center)
        object.__setattr__(self, 'rotation', matrix)
        object.__setattr__(self, 'halfsize', size)

    def distances(self, points):
        local = (points-np.asarray(self.center)) @ np.asarray(self.rotation)
        delta = np.abs(local)-np.asarray(self.halfsize)
        signed = np.linalg.norm(np.maximum(delta, 0), axis=1)+np.minimum(np.max(delta, axis=1), 0)
        return np.abs(signed)


def _segment_distance(points, a, b):
    edge = b-a
    weight = np.clip((points-a) @ edge / (edge @ edge), 0., 1.)
    return np.linalg.norm(points-a-weight[:, None]*edge, axis=1)


@dataclass(frozen=True)
class ReferenceTriangles:
    triangles: tuple

    def __post_init__(self):
        triangles = tuple(tuple(_vector(vertex) for vertex in face) for face in self.triangles)
        if not triangles:
            raise ValueError('Nonempty triangle reference required')
        for face in triangles:
            if len(face) != 3:
                raise ValueError('Three triangle vertices required')
            a, b, c = np.asarray(face)
            n = np.cross(b-a, c-a)
            if not math.isfinite(float(n @ n)) or n @ n <= 0:
                raise ValueError('Nondegenerate finite triangle required')
        object.__setattr__(self, 'triangles', triangles)

    def distances(self, points):
        best = np.full(len(points), np.inf)
        for face in self.triangles:
            a, b, c = np.asarray(face)
            ab, ac = b-a, c-a
            normal = np.cross(ab, ac)
            squared_normal = normal @ normal
            signed_numerator = (points-a) @ normal
            projection = points-signed_numerator[:, None]/squared_normal*normal
            u, v = (projection-a) @ ab, (projection-a) @ ac
            aa, cc, mixed = ab @ ab, ac @ ac, ab @ ac
            denominator = squared_normal
            beta = (cc*u-mixed*v)/denominator
            gamma = (aa*v-mixed*u)/denominator
            inside = (beta >= 0) & (gamma >= 0) & (beta+gamma <= 1)
            edges = np.minimum.reduce([_segment_distance(points, a, b),
                                       _segment_distance(points, b, c), _segment_distance(points, c, a)])
            distances = np.where(inside, np.abs(signed_numerator)/math.sqrt(squared_normal), edges)
            best = np.minimum(best, distances)
        return best


REFERENCE_TYPES = (ReferencePlane, ReferenceSphere, ReferenceBox, ReferenceTriangles)


@dataclass(frozen=True)
class EmpiricalCaseAssessment:
    status: str
    reason: str
    metrics: dict = field(default_factory=dict)
    kind: str = 'empirical_validation'
    metric_status: str = 'unavailable'
    point_measurement_bound_m: None = None

    def __post_init__(self):
        if (self.status not in ('passed', 'failed', 'invalid') or self.kind != 'empirical_validation'
                or self.metric_status != 'unavailable' or self.point_measurement_bound_m is not None):
            raise ValueError('Fixture performance cannot become a certified metric bound')

    def snapshot(self):
        return dict(version='empirical_surface_fixture_v1', **asdict(self),
            translation_bound_m=None, attitude_bound_rad=None,
            selected_surface_association_verified=False, population_confidence_claim=None,
            independent_trial_count=None, operational_evidence_ready=False,
            scope='finite_fixture_surface_consistency_not_selected_face_or_empty_space')


def assess_surface_case(points, references, *, expected_points, foreground_references=0,
                        axial_reference_m=None):
    """Apply frozen E22 limits to ALL supplied points, without tail filtering.

    A nearest reference point is an existential consistency witness, not proof
    of the renderer's selected face. Case/pixel counts are not independent
    trial counts and these descriptive quantiles carry no confidence claim.
    """
    try:
        p = np.asarray(points)
        refs = tuple(references)
        if (p.ndim != 2 or p.shape[1] != 3 or p.dtype.kind != 'f' or not np.isfinite(p).all()
                or type(expected_points) is not int or expected_points <= 0
                or not refs or any(not isinstance(r, REFERENCE_TYPES) for r in refs)
                or type(foreground_references) is not int or foreground_references < 0
                or (foreground_references and foreground_references >= len(refs))):
            raise ValueError('Finite floating points, references and explicit fixture counts required')
        axial = None if axial_reference_m is None else _number(axial_reference_m)
        if axial is not None and axial <= 0:
            raise ValueError('Positive axial reference required')
        if not len(p):
            return EmpiricalCaseAssessment('failed', 'no_admitted_points',
                dict(expected_points=expected_points, observed_points=0, max_surface_distance_m=None))
        distances = np.stack([r.distances(p) for r in refs])
        if not np.isfinite(distances).all() or (distances < 0).any():
            raise ValueError('Reference distance computation invalid')
        closest = np.min(distances, axis=0)
        foreground = (int(np.count_nonzero(np.min(distances[:foreground_references], axis=0) <
                         np.min(distances[foreground_references:], axis=0))) if foreground_references else None)
        maximum = float(np.max(closest))
        axial_error = None if axial is None else float(np.max(np.abs(-p[:, 2]-axial)))
        failures = []
        if len(p) != expected_points:
            failures.append('incomplete_fixture')
        if maximum > SURFACE_LIMIT_M:
            failures.append('surface_limit_exceeded')
        if axial_error is not None and axial_error > AXIAL_LIMIT_M:
            failures.append('axial_limit_exceeded')
        if foreground is not None and foreground < MIN_FOREGROUND_POINTS:
            failures.append('foreground_not_exercised')
        metrics = dict(expected_points=expected_points, observed_points=len(p),
            surface_limit_m=SURFACE_LIMIT_M, axial_limit_m=AXIAL_LIMIT_M,
            max_surface_distance_m=maximum,
            p95_surface_distance_m=float(np.quantile(closest, .95, method='linear')),
            p99_surface_distance_m=float(np.quantile(closest, .99, method='linear')),
            n_surface_exceedances=int(np.count_nonzero(closest > SURFACE_LIMIT_M)),
            n_multiple_reference_surfaces_within_limit=int(np.count_nonzero(np.sum(distances <= SURFACE_LIMIT_M, axis=0) > 1)),
            foreground_points=foreground, min_foreground_points=MIN_FOREGROUND_POINTS,
            max_axial_error_m=axial_error, failure_reasons=failures)
        return EmpiricalCaseAssessment('failed' if failures else 'passed',
            ','.join(failures) if failures else 'within_frozen_fixture_limits', metrics)
    except (ValueError, TypeError, OverflowError, FloatingPointError) as error:
        return EmpiricalCaseAssessment('invalid', str(error))
