"""Standalone conditional outer contraction; never an operational certificate.

Any fixed finite preconditioner is valid: it combines necessary equations, not
probabilities or independent observations. Every pruning sum/product is outward.
The numerical pseudoinverse only selects coefficients and supplies no bound.
"""
from dataclasses import dataclass, replace
import time

import numpy as np

from src.slam.enclosure_intervals import Interval, IntervalArithmeticError, interval_midpoint
from src.slam.pose_enclosure import (
    CHARTS, EnclosureSettings, PoseDomain, PoseEnclosureProblem, PoseEnclosureResult,
    possible_pose_boxes, solve_pose_enclosure,
)


def stack(values, axis=0):
    return Interval._computed(np.stack([v.lo for v in values], axis=axis),
                              np.stack([v.hi for v in values], axis=axis))


def outward_sum(value, axis=0):
    """Pairwise elementary accumulation, including odd tails; no BLAS/reduce."""
    value = Interval._computed(np.moveaxis(value.lo, axis, 0), np.moveaxis(value.hi, axis, 0))
    if not len(value.lo):
        return Interval.point(np.zeros(value.lo.shape[1:]))
    while len(value.lo) > 1:
        count = len(value.lo) // 2
        paired = value[:2 * count:2] + value[1:2 * count:2]
        if len(value.lo) % 2:
            paired = Interval._computed(np.concatenate((paired.lo, value.lo[-1:])),
                                        np.concatenate((paired.hi, value.hi[-1:])))
        value = paired
    return value[0]


def polynomial_observations(problem, hypothesis, domain):
    """Cleared reprojection equations and analytic pose Jacobian intervals.

    The quaternion denominator is strictly positive for finite Gibbs values.
    Equality is necessary even for boxes crossing the positive-depth boundary.
    Separate projection checks reject wholly behind-camera/incompatible boxes.
    """
    p = domain.parameters
    x, y, z = (p[axis] for axis in (3, 4, 5))
    xx, yy, zz = x.square(), y.square(), z.square()
    a = ((1. + xx - yy - zz, 2. * (x * y - z), 2. * (x * z + y)),
         (2. * (x * y + z), 1. - xx + yy - zz, 2. * (y * z - x)),
         (2. * (x * z - y), 2. * (y * z + x), 1. - xx - yy + zz))
    one = Interval.point(1.)
    derivatives = (
        ((x, y, z), (y, -x, -one), (z, one, -x)),
        ((-y, x, one), (x, y, z), (-one, z, -y)),
        ((-z, -one, x), (one, -z, y), (x, y, z)),
    )
    base = CHARTS[domain.chart]
    displacement = (hypothesis.points - p[:3]) * np.asarray(base)
    camera, jacobians = [], []
    for column, sign in enumerate((1., -1., -1.)):
        camera.append(sign * outward_sum(stack([a[row][column] * displacement[:, row]
                                                for row in range(3)])))
        gradient = [-sign * base[row] * a[row][column] * np.ones(len(hypothesis.points.lo))
                    for row in range(3)]
        gradient.extend(sign * 2. * outward_sum(stack([
            derivatives[axis][row][column] * displacement[:, row] for row in range(3)]))
                        for axis in range(3))
        jacobians.append(stack(gradient, axis=1))
    fx, fy, cx, cy = (problem.intrinsics[axis] for axis in range(4))
    u, v = problem.pixels[:, 0], problem.pixels[:, 1]
    horizontal = fx * camera[0] + (cx - u) * camera[2]
    vertical = fy * camera[1] + (cy - v) * camera[2]
    hj = fx * jacobians[0] + (cx - u)[:, None] * jacobians[2]
    vj = fy * jacobians[1] + (cy - v)[:, None] * jacobians[2]
    values = stack((horizontal, vertical), axis=1)
    jacobian = stack((hj, vj), axis=1)
    return (Interval._computed(values.lo.reshape(-1), values.hi.reshape(-1)),
            Interval._computed(jacobian.lo.reshape(-1, 6), jacobian.hi.reshape(-1, 6)))


def contract_domain(problem, hypothesis, domain, *, max_passes=8, preconditioner=None):
    """Return a containing domain (or proven empty) and performed pass count.

    Mean-value rows may use different intermediate Jacobians. Each interval
    component covers them all; multiplying by any fixed C preserves necessity.
    Simultaneous coordinate isolation uses the old box for every other axis.
    """
    if type(max_passes) is not int or max_passes < 1:
        raise ValueError('Positive integer contraction pass budget required')
    _, initial_jacobian = polynomial_observations(problem, hypothesis, domain)
    midpoint_jacobian = initial_jacobian.lo / 2. + initial_jacobian.hi / 2.
    coefficients = (np.linalg.pinv(midpoint_jacobian) if preconditioner is None
                    else preconditioner)
    coefficients = Interval.point(coefficients)
    if coefficients.lo.shape != (6, len(problem.pixels.lo) * 2):
        raise ValueError('Finite six-by-observation preconditioner required')
    for passes in range(1, max_passes + 1):
        p = domain.parameters
        center = interval_midpoint(p)
        values, _ = polynomial_observations(problem, hypothesis, PoseDomain(Interval.point(center), domain.chart))
        _, jacobian = polynomial_observations(problem, hypothesis, domain)
        augmented = Interval._computed(np.concatenate((values.lo[:, None], jacobian.lo), axis=1),
                                       np.concatenate((values.hi[:, None], jacobian.hi), axis=1))
        combined = outward_sum(coefficients[:, :, None] * augmented[None], axis=1)
        residual, slopes = combined[:, 0], combined[:, 1:]
        delta = p - Interval.point(center)
        ranges = residual + outward_sum(slopes * delta[None], axis=1)
        if ((ranges.lo > 0) | (ranges.hi < 0)).any():
            return None, passes
        diagonal = Interval._computed(np.diag(slopes.lo), np.diag(slopes.hi))
        usable = (diagonal.lo > 0) | (diagonal.hi < 0)
        # Skip diagonal terms exactly; an uninformative/zero C cannot localize.
        off = slopes * delta[None]
        off = Interval._computed(np.where(np.eye(6, dtype=bool), 0., off.lo),
                                  np.where(np.eye(6, dtype=bool), 0., off.hi))
        divisor = Interval(np.where(usable, diagonal.lo, 1.), np.where(usable, diagonal.hi, 1.))
        candidate = Interval.point(center) + (-residual - outward_sum(off, axis=1)) / divisor
        low = np.maximum(p.lo, np.where(usable, candidate.lo, p.lo))
        high = np.minimum(p.hi, np.where(usable, candidate.hi, p.hi))
        if (low > high).any():
            return None, passes
        if np.array_equal(low, p.lo) and np.array_equal(high, p.hi):
            return domain, passes
        domain = PoseDomain(Interval(low, high), domain.chart)
    return domain, max_passes


@dataclass(frozen=True)
class PoseContractionResult:
    enclosure: PoseEnclosureResult
    input_roots: int
    processed_roots: int
    excluded_roots: int
    contraction_passes: int
    contracted_domains: tuple
    elapsed_wall_s: float

    def snapshot(self):
        result = self.enclosure.snapshot()
        result['contraction'] = dict(version='conditional_polynomial_contraction_v1',
            input_roots=self.input_roots, processed_roots=self.processed_roots,
            excluded_roots=self.excluded_roots, passes=self.contraction_passes,
            elapsed_wall_s=self.elapsed_wall_s, contracted_domains=self.contracted_domains,
            proof_scope='outer_set_of_every_feasible_pose_in_original_supplied_union',
            existence_or_uniqueness_proved=False)
        return result


def solve_pose_contraction(problem, *, max_passes=8):
    """Process every supplied root without splitting; preserve metric refusal."""
    started = time.perf_counter()
    frame = problem.world_frame_id if isinstance(problem, PoseEnclosureProblem) else None
    roots = processed = excluded = passes = 0
    records = []
    try:
        if not isinstance(problem, PoseEnclosureProblem) or type(max_passes) is not int or max_passes < 1:
            raise ValueError('Explicit validated problem and positive integer pass budget required')
        roots = sum(len(h.domains) for h in problem.hypotheses)
        hypotheses = []
        for index, hypothesis in enumerate(problem.hypotheses):
            domains = []
            for domain in hypothesis.domains:
                processed += 1
                if not possible_pose_boxes(problem, [index], [domain.chart],
                                           domain.parameters.lo[None], domain.parameters.hi[None])[0]:
                    excluded += 1
                    continue
                contracted, count = contract_domain(problem, hypothesis, domain, max_passes=max_passes)
                passes += count
                if contracted is None:
                    excluded += 1
                    continue
                domains.append(contracted)
                records.append(dict(hypothesis_id=hypothesis.hypothesis_id, chart=contracted.chart,
                                    lower=contracted.parameters.lo.tolist(), upper=contracted.parameters.hi.tolist()))
            if domains:
                hypotheses.append(replace(hypothesis, domains=tuple(domains)))
        if not hypotheses:
            result = PoseEnclosureResult('inconsistent', True, 'polynomial_outer_set_empty', frame)
        else:
            # One leaf per contracted root. No default exhaustive-search control
            # changes; the outer set is already valid without further splitting.
            settings = EnclosureSettings(max_boxes=roots, terminal_widths=(np.finfo(float).max / 4.,) * 6)
            result = solve_pose_enclosure(replace(problem, hypotheses=tuple(hypotheses)), settings)
        elapsed = time.perf_counter() - started
        result = replace(result, elapsed_wall_s=elapsed)
    except (IntervalArithmeticError, ValueError, FloatingPointError, OverflowError, np.linalg.LinAlgError) as error:
        elapsed = time.perf_counter() - started
        result = PoseEnclosureResult('numerical_failure' if isinstance(problem, PoseEnclosureProblem) else 'invalid',
                                     False, str(error), frame, elapsed_wall_s=elapsed)
        records = []  # An interrupted proof must not advertise an affirmative outer set.
    return PoseContractionResult(result, roots, processed, excluded, passes, tuple(records), elapsed)
