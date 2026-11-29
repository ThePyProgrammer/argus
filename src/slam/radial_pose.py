"""Conditional joint-disk pose enclosures, disconnected from live navigation.

Independent input/domain/capture evidence and arithmetic review remain missing.
All numerical bounds are conditional; operational metric fields remain null.
"""
from dataclasses import dataclass, replace
import itertools
import time

import numpy as np

from src.slam.enclosure_intervals import Interval, IntervalArithmeticError, down, interval_midpoint, norm_upper
from src.slam.pose_contraction import outward_sum, polynomial_observations, stack
from src.slam.pose_enclosure import (
    CHARTS, EnclosureSettings, PoseDomain, PoseEnclosureProblem, PoseEnclosureResult, solve_pose_enclosure,
)


@dataclass(frozen=True)
class RadialPoseProblem:
    coordinate_problem: PoseEnclosureProblem
    centers: Interval
    radius_px: float

    def __post_init__(self):
        if not isinstance(self.coordinate_problem, PoseEnclosureProblem):
            raise ValueError('Explicit bounded coordinate/domain problem required')
        if (not isinstance(self.centers, Interval)
                or self.centers.lo.shape != self.coordinate_problem.pixels.lo.shape
                or not np.array_equal(self.centers.lo, self.centers.hi)):
            raise ValueError('Exact binary measured centers matching every observation required')
        radius = Interval.point(self.radius_px)
        if radius.lo.shape != () or float(radius.lo) < 0:
            raise ValueError('Finite nonnegative scalar radial radius required')
        object.__setattr__(self, 'radius_px', float(radius.lo))
        rectangle = self.centers + Interval(-self.radius_px, self.radius_px)
        p = self.coordinate_problem.pixels
        if ((p.lo > rectangle.lo) | (p.hi < rectangle.hi)).any():
            raise ValueError('Coordinate intervals must cover the entire radial bounding rectangle')

    @property
    def centered_problem(self):
        return replace(self.coordinate_problem, pixels=self.centers)


def scaled_camera(hypothesis, domain):
    """Quaternion-numerator camera coordinates; positive denominator omitted."""
    p = domain.parameters
    x, y, z = (p[i] for i in (3, 4, 5))
    xx, yy, zz = x.square(), y.square(), z.square()
    a = ((1. + xx - yy - zz, 2. * (x * y - z), 2. * (x * z + y)),
         (2. * (x * y + z), 1. - xx + yy - zz, 2. * (y * z - x)),
         (2. * (x * z - y), 2. * (y * z + x), 1. - xx - yy + zz))
    displacement = (hypothesis.points - p[:3]) * np.asarray(CHARTS[domain.chart])
    return stack([sign * outward_sum(stack([a[row][column] * displacement[:, row]
                                           for row in range(3)]))
                  for column, sign in enumerate((1., -1., -1.))], axis=1)


def disk_support(coefficients, depth, radius):
    """Outward r*sum_i(max|Z_i|*||(C_ui,C_vi)||), no error averaging."""
    coefficients = coefficients if isinstance(coefficients, Interval) else Interval.point(coefficients)
    if coefficients.lo.ndim != 2 or coefficients.lo.shape[1] != 2 * len(depth.lo):
        raise ValueError('Two finite coefficients per corner required')
    paired = Interval._computed(coefficients.lo.reshape(len(coefficients.lo), -1, 2),
                                coefficients.hi.reshape(len(coefficients.hi), -1, 2))
    lengths = norm_upper(paired)
    absolute_depth = np.maximum(np.abs(depth.lo), np.abs(depth.hi))
    support = radius * outward_sum(Interval.point(lengths) * absolute_depth[None], axis=1)
    return support.hi


def combined_rows(coefficients, values, jacobian):
    augmented = Interval._computed(np.concatenate((values.lo[:, None], jacobian.lo), axis=1),
                                   np.concatenate((values.hi[:, None], jacobian.hi), axis=1))
    result = outward_sum(Interval.point(coefficients)[:, :, None] * augmented[None], axis=1)
    return result[:, 0], result[:, 1:]


def contract_radial_domain(model, hypothesis, domain, *, max_passes=8, preconditioner=None):
    if type(max_passes) is not int or max_passes < 1:
        raise ValueError('Positive integer pass budget required')
    problem = model.centered_problem
    _, initial_jacobian = polynomial_observations(problem, hypothesis, domain)
    coefficients = (np.linalg.pinv(initial_jacobian.lo / 2. + initial_jacobian.hi / 2.)
                    if preconditioner is None else preconditioner)
    validated = Interval.point(coefficients)
    if validated.lo.shape != (6, 2 * len(problem.pixels.lo)):
        raise ValueError('Finite six-by-observation preconditioner required')
    coefficients = validated.lo
    for count in range(1, max_passes + 1):
        p = domain.parameters
        full_values, jacobian = polynomial_observations(problem, hypothesis, domain)
        depth = scaled_camera(hypothesis, domain)[:, 2]
        squared = Interval._computed(full_values.lo.reshape(-1, 2), full_values.hi.reshape(-1, 2)).square()
        error_squared = outward_sum(squared, axis=1)
        allowed_squared = Interval.point(model.radius_px).square() * depth.square()
        if ((depth.hi <= 0) | (error_squared.lo > allowed_squared.hi)).any():
            return None, count
        center = interval_midpoint(p)
        values, _ = polynomial_observations(problem, hypothesis, PoseDomain(Interval.point(center), domain.chart))
        residual, slopes = combined_rows(coefficients, values, jacobian)
        noise = disk_support(coefficients, depth, model.radius_px)
        error = Interval(-noise, noise)
        delta = p - Interval.point(center)
        ranges = residual + outward_sum(slopes * delta[None], axis=1) + error
        if ((ranges.lo > 0) | (ranges.hi < 0)).any():
            return None, count
        diagonal = Interval._computed(np.diag(slopes.lo), np.diag(slopes.hi))
        usable = (diagonal.lo > 0) | (diagonal.hi < 0)
        off = slopes * delta[None]
        off = Interval._computed(np.where(np.eye(6, dtype=bool), 0., off.lo),
                                  np.where(np.eye(6, dtype=bool), 0., off.hi))
        divisor = Interval(np.where(usable, diagonal.lo, 1.), np.where(usable, diagonal.hi, 1.))
        candidate = Interval.point(center) + (-residual + error - outward_sum(off, axis=1)) / divisor
        low = np.maximum(p.lo, np.where(usable, candidate.lo, p.lo))
        high = np.minimum(p.hi, np.where(usable, candidate.hi, p.hi))
        if (low > high).any():
            return None, count
        if np.array_equal(low, p.lo) and np.array_equal(high, p.hi):
            return domain, count
        domain = PoseDomain(Interval(low, high), domain.chart)
    return domain, max_passes


def cube_directions(resolution=4):
    if type(resolution) is not int or resolution < 2:
        raise ValueError('Integer cover resolution >=2 required')
    return np.array([v for v in itertools.product(range(-resolution, resolution + 1), repeat=3)
                     if max(map(abs, v)) == resolution], dtype=float)


def directional_radii(model, hypothesis, domain):
    """Bounds apply to the joint feasible subset, not every coarse box corner."""
    directions = cube_directions(4)
    rows = np.zeros((2 * len(directions), 6))
    rows[:len(directions), :3] = rows[len(directions):, 3:] = directions
    p = domain.parameters
    center = interval_midpoint(p)
    problem = model.centered_problem
    values, _ = polynomial_observations(problem, hypothesis, PoseDomain(Interval.point(center), domain.chart))
    _, jacobian = polynomial_observations(problem, hypothesis, domain)
    coefficients = rows @ np.linalg.pinv(jacobian.lo / 2. + jacobian.hi / 2.)
    residual, slopes = combined_rows(coefficients, values, jacobian)
    noise = disk_support(coefficients, scaled_camera(hypothesis, domain)[:, 2], model.radius_px)
    remainder = outward_sum((slopes - rows) * (p - Interval.point(center))[None], axis=1)
    supports = -residual + Interval(-noise, noise) - remainder
    norm_squared = outward_sum(Interval.point(directions).square(), axis=1)
    lower_norm = down(np.sqrt(norm_squared.lo))
    if (lower_norm <= 0).any():
        raise IntervalArithmeticError('Positive outward direction norm required')
    normalized = Interval.point(supports.hi) / np.tile(lower_norm, 2) / (15. / 16.)
    t = max(0., float(np.max(normalized.hi[:len(directions)])))
    a = float((2. * Interval.point(max(0., float(np.max(normalized.hi[len(directions):]))))).hi)
    return t, a, dict(grid_resolution=4, directions_per_subspace=len(directions), cosine_lower=15. / 16.,
                      translation_radius_m=t, attitude_radius_rad=a,
                      center_parameters=center.tolist(),
                      proof='analytical_cube_face_cover_and_interval_directional_support',
                      feasible_subset_only=True)


@dataclass(frozen=True)
class RadialPoseResult:
    enclosure: PoseEnclosureResult
    input_roots: int
    processed_roots: int
    excluded_roots: int
    passes: int
    contracted_domains: tuple
    directional_refinement: dict
    elapsed_wall_s: float

    def snapshot(self):
        result = self.enclosure.snapshot()
        result['radial'] = dict(input_roots=self.input_roots, processed_roots=self.processed_roots,
            excluded_roots=self.excluded_roots, passes=self.passes, contracted_domains=self.contracted_domains,
            directional_refinement=self.directional_refinement, elapsed_wall_s=self.elapsed_wall_s,
            outer_set_representation='coarse_boxes_intersect_joint_translation_and_attitude_balls',
            feasible_pose_existence_or_uniqueness_proved=False)
        return result


def solve_radial_pose(model, *, max_passes=8):
    started = time.perf_counter()
    roots = processed = excluded = passes = 0
    records, remaining = [], []
    refinement = dict(applied=False, reason='requires_one_surviving_root')
    frame = model.coordinate_problem.world_frame_id if isinstance(model, RadialPoseProblem) else None
    try:
        if not isinstance(model, RadialPoseProblem) or type(max_passes) is not int or max_passes < 1:
            raise ValueError('Validated radial model and positive integer pass budget required')
        problem = model.coordinate_problem
        roots = sum(len(h.domains) for h in problem.hypotheses)
        hypotheses = []
        for hypothesis in problem.hypotheses:
            domains = []
            for domain in hypothesis.domains:
                processed += 1
                contracted, count = contract_radial_domain(model, hypothesis, domain, max_passes=max_passes)
                passes += count
                if contracted is None:
                    excluded += 1
                    continue
                remaining.append((hypothesis, contracted))
                domains.append(contracted)
                records.append(dict(hypothesis_id=hypothesis.hypothesis_id, chart=domain.chart,
                                    lower=contracted.parameters.lo.tolist(), upper=contracted.parameters.hi.tolist()))
            if domains:
                hypotheses.append(replace(hypothesis, domains=tuple(domains)))
        if not hypotheses:
            result = PoseEnclosureResult('inconsistent', True, 'joint_radial_outer_set_empty', frame)
        else:
            settings = EnclosureSettings(max_boxes=roots, terminal_widths=(np.finfo(float).max / 4.,) * 6)
            result = solve_pose_enclosure(replace(problem, hypotheses=tuple(hypotheses)), settings)
            if len(remaining) == 1 and result.conditional_translation_radius_m is not None:
                t, a, refinement = directional_radii(model, *remaining[0])
                p = remaining[0][1].parameters
                center = interval_midpoint(p)
                t = min(t, float(norm_upper(p[:3] - Interval.point(center[:3]))))
                a = min(a, float((2. * Interval.point(norm_upper(p[3:] - Interval.point(center[3:])))).hi))
                refinement['applied'] = True
                result = replace(result, conditional_translation_radius_m=t, conditional_attitude_radius_rad=a,
                                 conditional_center_parameters=tuple(map(float, center)),
                                 enclosure_status='bounded' if t <= .002 and a <= .0005 else 'too_wide')
        result = replace(result, version='conditional_radial_pose_outer_enclosure_v1',
            coverage_scope='every_feasible_pose_in_original_supplied_union_and_joint_disk_model',
            reason='conditional_joint_radial_bounds_only_missing_independent_premises',
            elapsed_wall_s=time.perf_counter() - started)
    except (IntervalArithmeticError, ValueError, OverflowError, FloatingPointError, np.linalg.LinAlgError) as error:
        result = PoseEnclosureResult('numerical_failure' if isinstance(model, RadialPoseProblem) else 'invalid',
                                    False, str(error), frame, elapsed_wall_s=time.perf_counter() - started)
        records, refinement = [], dict(applied=False, reason='proof_failed')
    return RadialPoseResult(result, roots, processed, excluded, passes, tuple(records), refinement,
                            time.perf_counter() - started)
