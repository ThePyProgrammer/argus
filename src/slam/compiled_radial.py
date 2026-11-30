"""Opt-in optional compiled conditional proof; ordinary defaults stay Python."""
from dataclasses import replace
from functools import lru_cache
import time

import numpy as np

from src.slam.enclosure_intervals import Interval, interval_midpoint, norm_upper
from src.slam.interval_tape import coefficient_tape
from src.slam.pose_enclosure import CHARTS, OuterPoseBox, PoseEnclosureResult
from src.slam.radial_pose import RadialPoseProblem, RadialPoseResult, cube_directions
from src.slam.radial_pose_refinement import FixedRadialWeights


@lru_cache(maxsize=2)
def _cover(resolution):
    value = cube_directions(resolution)
    value.setflags(write=False)
    return value


def solve_compiled_radial_pose(model, weights):
    started = time.perf_counter()
    roots = processed = excluded = passes = 0
    records, outer, remaining = [], [], []
    frame = model.coordinate_problem.world_frame_id if isinstance(model, RadialPoseProblem) else None
    try:
        if not isinstance(model, RadialPoseProblem) or not isinstance(weights, FixedRadialWeights):
            raise ValueError('Validated radial model and finite fixed weights required')
        if weights.resolution != 6:
            raise ValueError('Compiled prototype requires the frozen m6 cover')
        # No optional compiler import on the ordinary application/provider path.
        from src.slam import _compiled_interval_kernels as kernels
        if not kernels.arithmetic_ready(1., 2. ** -53, np.int64(1).view(np.float64)):
            raise ValueError('Compiled proof requires nearest rounding and gradual underflow')
        problem = model.coordinate_problem
        roots = sum(len(h.domains) for h in problem.hypotheses)
        for h in problem.hypotheses:
            for domain in h.domains:
                processed += 1
                possible, low, high, count = kernels.contract(
                    domain.parameters.lo, domain.parameters.hi, h.points.lo, h.points.hi,
                    problem.intrinsics.lo, problem.intrinsics.hi, model.centers.lo,
                    np.asarray(CHARTS[domain.chart]), model.radius_px, 8)
                passes += count
                if not possible:
                    excluded += 1
                    continue
                records.append(dict(hypothesis_id=h.hypothesis_id, chart=domain.chart, lower=low.tolist(), upper=high.tolist()))
                outer.append(OuterPoseBox(h.hypothesis_id, domain.chart, tuple(map(float, low)), tuple(map(float, high)), 'retained'))
                remaining.append((h, domain.chart, low, high))
        proof = dict(applied=False, reason='requires_one_surviving_root')
        if not outer:
            result = PoseEnclosureResult('inconsistent', True, 'compiled_joint_radial_outer_set_empty', frame)
        else:
            low = np.min(np.array([box.lower for box in outer]), axis=0)
            high = np.max(np.array([box.upper for box in outer]), axis=0)
            center = interval_midpoint(Interval(low, high))
            t = float(norm_upper(Interval(low[:3], high[:3]) - Interval.point(center[:3])))
            charts = {box.chart for box in outer}
            a = (float((2. * Interval.point(norm_upper(Interval(low[3:], high[3:]) - Interval.point(center[3:])))).hi)
                 if len(charts) == 1 else 4.)
            if len(remaining) == 1:
                h, chart, root_l, root_h = remaining[0]
                tr, ar, refined = kernels.radii(coefficient_tape(chart), root_l, root_h, h.points.lo, h.points.hi,
                    problem.intrinsics.lo, problem.intrinsics.hi, model.centers.lo, np.asarray(CHARTS[chart]), model.radius_px,
                    _cover(4), _cover(6), weights.coefficients.lo)
                t, a = min(t, tr), min(a, ar)
                if refined >= 0:
                    a = min(a, refined)
                proof = dict(applied=refined >= 0, resolution=6, directions=866, monomials=37,
                             complete_cubic_enclosure=True, angular_radius_rad=refined if refined >= 0 else None,
                             numerical_equality_residuals_assumed_zero=False,
                             proof='strict_compiled_interval_tape_and_analytical_face_cover')
            result = PoseEnclosureResult('bounded' if t <= .002 and a <= .0005 else 'too_wide', True,
                'conditional_compiled_radial_proof_missing_independent_premises', frame,
                t, a, tuple(map(float, center)), sorted(charts)[0], tuple(map(float, low)), tuple(map(float, high)),
                evaluated_boxes=roots, rejected_boxes=excluded, retained_boxes=len(outer), outer_boxes=tuple(outer),
                version='conditional_compiled_radial_pose_outer_enclosure_v1',
                coverage_scope='every_feasible_pose_in_original_supplied_union_and_joint_disk_model')
        elapsed = time.perf_counter() - started
        result = replace(result, elapsed_wall_s=elapsed)
        return RadialPoseResult(result, roots, processed, excluded, passes, tuple(records),
                                dict(compiled=True, fixed_weights=proof), elapsed)
    except Exception as error:
        # Compiler/import/linear algebra/arithmetic failures are unavailable,
        # never empty-set proofs or permission. Do not leak partial outer sets.
        result = PoseEnclosureResult('numerical_failure' if isinstance(model, RadialPoseProblem) else 'invalid',
            False, f'compiled_proof_unavailable:{type(error).__name__}:{error}', frame,
            elapsed_wall_s=time.perf_counter() - started)
        return RadialPoseResult(result, roots, processed, excluded, passes, (),
                                dict(compiled=True, applied=False, reason='proof_failed'), time.perf_counter() - started)
