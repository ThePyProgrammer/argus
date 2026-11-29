"""Conditional angular proof using arbitrary fixed weights and a cube cover.

Weights need not be exact inverses or optimal. Every equation residual, nuisance
term and nonlinear remainder is enclosed again for the actual supplied model.
"""
from dataclasses import dataclass, replace
import time

import numpy as np

from src.slam.enclosure_intervals import Interval, IntervalArithmeticError, down, interval_midpoint
from src.slam.pose_contraction import outward_sum, polynomial_observations
from src.slam.pose_enclosure import PoseDomain, PoseEnclosureResult
from src.slam.pose_polynomial import centered_projection_polynomial, displacement_monomials
from src.slam.radial_pose import (
    RadialPoseProblem, RadialPoseResult, combined_rows, cube_directions, disk_support, scaled_camera, solve_radial_pose,
)


@dataclass(frozen=True)
class FixedRadialWeights:
    coefficients: Interval
    resolution: int = 6

    def __post_init__(self):
        directions = cube_directions(self.resolution)
        if (not isinstance(self.coefficients, Interval) or self.coefficients.lo.ndim != 2
                or self.coefficients.lo.shape[0] != len(directions)
                or self.coefficients.lo.shape[1] == 0 or self.coefficients.lo.shape[1] % 2
                or not np.array_equal(self.coefficients.lo, self.coefficients.hi)):
            raise ValueError('Exact finite coefficient rows for every cube direction required')


def fixed_angular_radius(model, hypothesis, domain, weights):
    directions = cube_directions(weights.resolution)
    target = np.zeros((len(directions), 6))
    target[:, 3:] = directions
    center = interval_midpoint(domain.parameters)
    problem = model.centered_problem
    values, _ = polynomial_observations(problem, hypothesis, PoseDomain(Interval.point(center), domain.chart))
    _, jacobian = polynomial_observations(problem, hypothesis, domain)
    residual, slopes = combined_rows(weights.coefficients.lo, values, jacobian)
    noise = disk_support(weights.coefficients, scaled_camera(hypothesis, domain)[:, 2], model.radius_px)
    remainder = outward_sum((slopes - target) * (domain.parameters - Interval.point(center))[None], axis=1)
    support = -residual + Interval(-noise, noise) - remainder
    squared = outward_sum(Interval.point(directions).square(), axis=1)
    denominator = down(np.sqrt(squared.lo))
    cosine = float((Interval.point(1.) - Interval.point(1.) / (4. * weights.resolution ** 2)).lo)
    normalized = Interval.point(support.hi) / denominator / cosine
    radius = float((2. * Interval.point(max(0., float(np.max(normalized.hi))))).hi)
    return radius, dict(applied=True, resolution=weights.resolution, directions=len(directions),
                        cosine_lower=cosine, angular_radius_rad=radius,
                        numerical_equality_residuals_assumed_zero=False,
                        proof='face_normalization_derivative_cover_and_recomputed_interval_support')


def polynomial_angular_radius(model, hypothesis, domain, weights):
    directions = cube_directions(weights.resolution)
    target = np.zeros((len(directions), 6))
    target[:, 3:] = directions
    center = interval_midpoint(domain.parameters)
    keys, coefficients = centered_projection_polynomial(model.centered_problem, hypothesis, center, domain.chart)
    combined = outward_sum(weights.coefficients[:, :, None] * coefficients[None], axis=1)
    linear = np.zeros(combined.lo.shape)
    for column, exponent in enumerate(keys):
        if sum(exponent) == 1:
            linear[:, column] = target[:, exponent.index(1)]
    monomials = displacement_monomials(keys, domain.parameters - Interval.point(center))
    residual = outward_sum((combined - linear) * monomials[None], axis=1)
    noise = disk_support(weights.coefficients, scaled_camera(hypothesis, domain)[:, 2], model.radius_px)
    supports = -residual + Interval(-noise, noise)
    squared = outward_sum(Interval.point(directions).square(), axis=1)
    denominator = down(np.sqrt(squared.lo))
    cosine = float((Interval.point(1.) - Interval.point(1.) / (4. * weights.resolution ** 2)).lo)
    normalized = Interval.point(supports.hi) / denominator / cosine
    radius = float((2. * Interval.point(max(0., float(np.max(normalized.hi))))).hi)
    return radius, dict(applied=True, resolution=weights.resolution, directions=len(directions),
                        cosine_lower=cosine, angular_radius_rad=radius, monomials=len(keys),
                        maximum_degree=max(map(sum, keys)), complete_cubic_enclosure=True,
                        numerical_equality_residuals_assumed_zero=False,
                        proof='complete_precombined_interval_polynomial_and_analytical_face_cover')


def solve_refined_radial_pose(model, weights, *, polynomial=False):
    """Always recompute the domain contraction; no caller-provided narrow box."""
    started = time.perf_counter()
    base = solve_radial_pose(model)
    try:
        if not isinstance(weights, FixedRadialWeights):
            raise ValueError('Validated finite fixed coefficient packet required')
        if not base.enclosure.search_complete or len(base.contracted_domains) != 1:
            return replace(base, elapsed_wall_s=time.perf_counter() - started)
        if weights.coefficients.lo.shape[1] != 2 * len(model.centers.lo):
            return replace(base, directional_refinement={**base.directional_refinement,
                           'fixed_weights': dict(applied=False, reason='observation_count_mismatch')},
                           elapsed_wall_s=time.perf_counter() - started)
        record = base.contracted_domains[0]
        hypothesis = next(h for h in model.coordinate_problem.hypotheses if h.hypothesis_id == record['hypothesis_id'])
        domain = PoseDomain(Interval(record['lower'], record['upper']), record['chart'])
        bound = polynomial_angular_radius if polynomial else fixed_angular_radius
        radius, proof = bound(model, hypothesis, domain, weights)
        radius = min(radius, base.enclosure.conditional_attitude_radius_rad)
        result = replace(base.enclosure, conditional_attitude_radius_rad=radius,
                         enclosure_status='bounded' if base.enclosure.conditional_translation_radius_m <= .002
                         and radius <= .0005 else 'too_wide',
                         version=('conditional_polynomial_radial_pose_outer_enclosure_v1' if polynomial
                                  else 'conditional_refined_radial_pose_outer_enclosure_v1'),
                         elapsed_wall_s=time.perf_counter() - started)
        return replace(base, enclosure=result, directional_refinement={**base.directional_refinement, 'fixed_weights': proof},
                       elapsed_wall_s=time.perf_counter() - started)
    except (ValueError, IntervalArithmeticError, FloatingPointError, OverflowError) as error:
        frame = model.coordinate_problem.world_frame_id if isinstance(model, RadialPoseProblem) else None
        result = PoseEnclosureResult('numerical_failure', False, str(error), frame,
                                    elapsed_wall_s=time.perf_counter() - started)
        return RadialPoseResult(result, base.input_roots, base.processed_roots, base.excluded_roots, base.passes,
                                (), dict(applied=False, reason='fixed_weight_proof_failed'), time.perf_counter() - started)
