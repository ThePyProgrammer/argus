"""Exact sampling-support witnesses, never calibrated renderer error bounds."""
from fractions import Fraction

from src.slam.simulator_sensor_bounds import _norm_upper, _q, _upper


def pixel_footprint_budget(fx, fy, *, sample_positions=None):
    """Ideal axial-ray displacement for a full pixel cell or supplied pattern.

    Queried hardware positions may not apply at every pixel. This function does
    not establish sample/center surface agreement or a total camera error bound.
    """
    fx, fy = _q(fx), _q(fy)
    if min(fx, fy) <= 0:
        raise ValueError('Positive finite focal lengths required')
    points = ((0, 0), (0, 1), (1, 0), (1, 1)) if sample_positions is None else tuple(sample_positions)
    if not points:
        raise ValueError('Nonempty explicit sample support required')
    squared = []
    for point in points:
        x, y = map(_q, point)
        if not 0 <= x <= 1 or not 0 <= y <= 1:
            raise ValueError('Sample outside pixel cell')
        squared.append(((x-Fraction(1, 2))/fx)**2 + ((y-Fraction(1, 2))/fy)**2)
    radius = _norm_upper(max(squared))
    return dict(kind='conditional_ideal_pixel_footprint', metric_status='unavailable',
        point_measurement_bound_m=None, ray_radius_upper=radius,
        support='entire_pixel_cell' if sample_positions is None else 'supplied_pattern_only',
        conditional_ideal_displacement_allowance_m={str(z): _upper(Fraction(radius)*Fraction(z)) for z in (3.5,10)},
        satisfies_0p0002_ray_screen=max(squared) <= Fraction(1, 5000)**2,
        total_gpu_error_bound_available=False, sample_center_visibility_verified=False)


def hidden_center_strip_witness(samples):
    """Two ideal worlds with the frozen width/depths and identical sample data."""
    points = tuple(tuple(map(_q, p)) for p in samples)
    if not points or any(len(p) != 2 or any(v < 0 or v > 1 for v in p) for p in points):
        raise ValueError('Finite explicit pixel sample positions required')
    depths_a = [Fraction(4) for _ in points]
    depths_b = [Fraction(2) if abs(x-Fraction(1, 2)) <= Fraction(1, 32) else Fraction(4) for x, y in points]
    same = depths_a == depths_b
    return dict(kind='conditional_exact_sampling_alias_witness', metric_status='unavailable',
        point_measurement_bound_m=None, all_sample_depths_identical=same,
        world_a_sample_depths_m=list(map(float, depths_a)), world_b_sample_depths_m=list(map(float, depths_b)),
        center_depths_m=[4., 2.], center_separation_m=2.,
        strip_halfwidth_px=float(Fraction(1, 32)),
        refutes_uniform_center_first_surface_1mm_from_these_samples=same,
        scope='ideal_frozen_sample_pattern_and_authored_strip_only_not_all_drivers')
