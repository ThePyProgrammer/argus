"""Offline coefficient proposals; each live-style proof recomputes all errors.

Optimization success/equality tolerances never establish an enclosure. The
returned finite coefficients may be poor; the interval proof must handle that.
"""
import time

import numpy as np
from scipy.optimize import minimize

from src.slam.enclosure_intervals import Interval
from src.slam.pose_contraction import polynomial_observations
from src.slam.pose_enclosure import PoseDomain
from src.slam.radial_pose import cube_directions, scaled_camera, solve_radial_pose
from src.slam.radial_pose_refinement import FixedRadialWeights


def prepare_radial_weights(model, *, progress=None):
    started = time.perf_counter()
    outer = solve_radial_pose(model)
    if not outer.enclosure.search_complete or len(outer.contracted_domains) != 1:
        raise ValueError('A completely processed single root is required for preparation')
    record = outer.contracted_domains[0]
    h = next(h for h in model.coordinate_problem.hypotheses if h.hypothesis_id == record['hypothesis_id'])
    domain = PoseDomain(Interval(record['lower'], record['upper']), record['chart'])
    _, interval_j = polynomial_observations(model.centered_problem, h, domain)
    j = interval_j.lo / 2. + interval_j.hi / 2.
    inverse = np.linalg.pinv(j)
    depth = scaled_camera(h, domain)[:, 2]
    depth_weight = np.maximum(np.abs(depth.lo), np.abs(depth.hi))
    directions = cube_directions(6)
    canonical = [v for v in directions if next(value for value in v if value != 0) > 0]
    coefficients, records = {}, []

    def objective(c):
        paired = c.reshape(-1, 2)
        return float(depth_weight @ np.sqrt(np.sum(paired * paired, axis=1) + 1e-24))

    def gradient(c):
        paired = c.reshape(-1, 2)
        lengths = np.sqrt(np.sum(paired * paired, axis=1) + 1e-24)
        return (depth_weight[:, None] * paired / lengths[:, None]).reshape(-1)

    for vector in canonical:
        target = np.r_[np.zeros(3), vector]
        initial = target @ inverse
        fit = minimize(objective, initial, jac=gradient, method='SLSQP',
                       constraints={'type': 'eq', 'fun': lambda c: c @ j - target, 'jac': lambda c: j.T},
                       options={'maxiter': 200, 'ftol': 1e-12})
        use_fit = np.isfinite(fit.x).all() and objective(fit.x) < objective(initial)
        chosen = fit.x if use_fit else initial
        coefficients[tuple(vector)] = chosen
        coefficients[tuple(-vector)] = -chosen
        records.append(dict(direction=vector.tolist(), optimizer_success=bool(fit.success),
                            optimizer_status=int(fit.status), iterations=int(fit.nit), selected_fit=bool(use_fit),
                            initial_objective=objective(initial), selected_objective=objective(chosen),
                            maximum_numerical_equality_residual=float(np.max(np.abs(chosen @ j - target)))))
        if progress is not None and len(records) % 32 == 0:
            progress(dict(completed_rows=len(records), elapsed_wall_s=time.perf_counter() - started, rows=records))
    packet = FixedRadialWeights(Interval.point(np.stack([coefficients[tuple(v)] for v in directions])), 6)
    return packet, dict(kind='fixed_radial_weight_preparation', elapsed_wall_s=time.perf_counter() - started,
                        optimized_antipodal_rows=len(records), optimizer_success_count=sum(r['optimizer_success'] for r in records),
                        rows=records, coefficients=packet.coefficients.lo.tolist(), source_root=record,
                        coefficients_are_bounds=False, operational_bounds=None)
