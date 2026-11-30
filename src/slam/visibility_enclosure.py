"""Conditional joint ray/occupancy outer sets, never runtime sensor evidence.

Premises: rays are (qx*z, qy*z, z) from a fixed origin; every occupied set
is closed, lies in its outer box, and contains its optional inner box. A
complete cover includes ALL potentially nearer objects, not just detections.

For z>0, possible x occupancy is equivalent to qlo*z <= xmax and
qhi*z >= xmin. Guaranteed x occupancy at a common depth requires
qlo*z >= xmin and qhi*z <= xmax. The y inequalities are analogous.
Intersecting these linear constraints with each box's z slab is exact.

Every actual first point lies in an outer box. If all rays intersect an inner
box at depth c, every first depth is <=c. Thus retaining all outer-hit depth
intervals up to c encloses every first depth. Q times this union is a joint
outer set; correlations are relaxed, never used to discard branches. Below
its minimum depth the OPEN axial prefix is clear under the complete-cover
premise. Lacking a common inner witness does not prove a miss is possible.

No actual renderer ray/geometry/return relationship or complete cover is
established here. Caller declarations cannot grant operational permission.
"""
from dataclasses import dataclass
from fractions import Fraction

from src.slam.simulator_sensor_bounds import _q, _upper


def _interval(values):
    lo, hi = map(_q, values)
    if lo > hi:
        raise ValueError('Ordered closed interval required')
    return lo, hi


def _box(values):
    result = tuple(_interval(axis) for axis in values)
    if len(result) != 3 or result[2][0] <= 0:
        raise ValueError('Three-axis box strictly ahead of the origin required')
    return result


@dataclass(frozen=True)
class OccupancyEnvelope:
    """Hypothetical bounds on a closed occupied set in the optical frame.

    Outer contains all possible occupancy; inner is occupied in every world.
    An omitted inner box can represent an optional/unseen foreground object.
    Degenerate boxes include closed surface/contact fixtures, not GL coverage.
    """
    outer: tuple
    inner: tuple | None = None

    def __post_init__(self):
        outer = _box(self.outer)
        inner = None if self.inner is None else _box(self.inner)
        if inner is not None and any(not a <= c <= d <= b for (a, b), (c, d) in zip(outer, inner)):
            raise ValueError('Inner occupancy must be contained in outer occupancy')
        object.__setattr__(self, 'outer', outer)
        object.__setattr__(self, 'inner', inner)


def _leq(domain, coefficient, bound):
    """Intersect a closed z interval with coefficient*z <= bound, exactly."""
    lo, hi = domain
    if coefficient > 0:
        hi = min(hi, bound / coefficient)
    elif coefficient < 0:
        lo = max(lo, bound / coefficient)
    elif bound < 0:
        return None
    return (lo, hi) if lo <= hi else None


def _hit_depth(slopes, box, limit, *, every_ray):
    domain = max(Fraction(0), box[2][0]), min(limit, box[2][1])
    if domain[0] > domain[1]:
        return None
    for (ql, qh), (lo, hi) in zip(slopes, box[:2]):
        inequalities = ((-ql, -lo), (qh, hi)) if every_ray else ((ql, hi), (-qh, -lo))
        for coefficient, bound in inequalities:
            domain = _leq(domain, coefficient, bound)
            if domain is None:
                return None
    return domain


def _union(intervals):
    result = []
    for lo, hi in sorted(intervals):
        if result and lo <= result[-1][1]:
            result[-1] = result[-1][0], max(hi, result[-1][1])
        else:
            result.append((lo, hi))
    return tuple(result)


@dataclass(frozen=True)
class VisibilityEnclosure:
    analysis_status: str
    reason: str
    first_depth_outer_union: tuple | None = None
    open_free_prefix: Fraction | None = None
    guaranteed_hit_by: Fraction | None = None
    no_hit_not_excluded: bool | None = None
    complete_cover_assumed: bool = False
    metric_status: str = 'unavailable'
    point_measurement_bound_m: None = None

    def __post_init__(self):
        if (self.analysis_status not in ('conditional', 'unavailable', 'invalid')
                or self.metric_status != 'unavailable' or self.point_measurement_bound_m is not None):
            raise ValueError('Conditional visibility cannot certify sensor accuracy')

    def snapshot(self):
        intervals = self.first_depth_outer_union
        return dict(version='conditional_joint_visibility_v1', kind='conditional_ray_occupancy_outer_set',
            analysis_status=self.analysis_status, reason=self.reason,
            metric_status=self.metric_status, point_measurement_bound_m=None,
            translation_bound_m=None, attitude_bound_rad=None,
            complete_cover_assumed=self.complete_cover_assumed, complete_cover_verified=False,
            conditional_first_depth_outer_union_m=None if intervals is None else [
                [-_upper(-lo), _upper(hi)] for lo, hi in intervals],
            exact_first_depth_outer_union_m=None if intervals is None else [
                [str(lo), str(hi)] for lo, hi in intervals],
            conditional_open_free_prefix_m=None if self.open_free_prefix is None else -_upper(-self.open_free_prefix),
            exact_open_free_prefix_m=None if self.open_free_prefix is None else str(self.open_free_prefix),
            conditional_guaranteed_hit_by_m=None if self.guaranteed_hit_by is None else _upper(self.guaranteed_hit_by),
            no_hit_not_excluded=self.no_hit_not_excluded,
            missing_evidence=['independent_complete_nearer_occupancy_cover',
                              'reviewed_source_ray_frame_and_geometry_error_envelopes',
                              'source_return_first_hit_raster_resolve_readback_relationship',
                              'trusted_capture_configuration_domain_binding'])


def joint_visibility_enclosure(ray_slopes, occupied_envelopes, *, max_depth_m,
                               complete_cover_assumed=False):
    """Conditional possible-first-depth union and open clear axial prefix.

    This is restricted optical-frame mathematics, not a production support
    witness, Euclidean clearance, point error bound, or map certificate.
    Neither reported depth nor simulator truth is accepted by this function.
    """
    try:
        slopes = tuple(_interval(axis) for axis in ray_slopes)
        limit = _q(max_depth_m)
        _upper(limit)  # Snapshot endpoints must have finite outward binary64 representations.
        objects = tuple(occupied_envelopes)
        if len(slopes) != 2 or limit <= 0 or type(complete_cover_assumed) is not bool:
            raise ValueError('Two slope intervals, positive limit and explicit boolean premise required')
        if any(not isinstance(obj, OccupancyEnvelope) for obj in objects):
            raise ValueError('Validated occupancy envelopes required')
        if not complete_cover_assumed:
            return VisibilityEnclosure('unavailable', 'complete_nearer_occupancy_cover_missing')
        possible, caps = [], []
        for obj in objects:
            hit = _hit_depth(slopes, obj.outer, limit, every_ray=False)
            if hit is not None:
                possible.append(hit)
            if obj.inner is not None:
                guaranteed = _hit_depth(slopes, obj.inner, limit, every_ray=True)
                if guaranteed is not None:
                    caps.append(guaranteed[0])
        cap = min(caps) if caps else None
        intervals = _union((lo, min(hi, cap if cap is not None else limit))
                           for lo, hi in possible if cap is None or lo <= cap)
        prefix = intervals[0][0] if intervals else limit
        return VisibilityEnclosure('conditional', 'hypothetical_complete_cover_not_source_attestation',
            intervals, prefix, cap, cap is None, True)
    except (ValueError, TypeError, OverflowError, ZeroDivisionError) as error:
        return VisibilityEnclosure('invalid', str(error))
