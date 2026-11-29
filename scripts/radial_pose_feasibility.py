"""Offline nonlinear radial proposals, accepted only by exact rational checks."""
from fractions import Fraction

import numpy as np
from scipy.optimize import minimize

from scripts.pose_input_feasibility import exact_projection, pair_separation_proof
from src.slam.enclosure_intervals import interval_midpoint


def verify_radial_pose(model, hypothesis, domain, parameters):
    p = np.asarray(parameters, dtype=float)
    if p.shape != (6,) or not np.isfinite(p).all():
        raise ValueError('Six finite pose parameters required')
    if ((p < domain.parameters.lo) | (p > domain.parameters.hi)).any():
        return dict(feasible=False, reason='outside_pose_domain')
    points = interval_midpoint(hypothesis.points)
    k = interval_midpoint(model.coordinate_problem.intrinsics)
    projected = exact_projection(points, p[:3], p[3:], k, domain.chart)
    if projected is None:
        return dict(feasible=False, reason='nonpositive_depth')
    radius_squared = Fraction(model.radius_px) ** 2
    maximum = Fraction(0)
    exact_decimal = True
    for index, row in enumerate(projected):
        squared = sum((value - Fraction(float(model.centers.lo[index, axis]))) ** 2
                      for axis, value in enumerate(row))
        if squared > radius_squared:
            return dict(feasible=False, reason='outside_joint_disk')
        exact_decimal &= squared <= Fraction('0.1') ** 2
        maximum = max(maximum, squared)
    return dict(feasible=True, reason='exact_rational_joint_disk_and_nuisance_witness',
                maximum_radial_error_px=float(maximum) ** .5,
                exact_decimal_point1_pass=bool(exact_decimal), maximum_squared_fraction=str(maximum))


def search_radial_pairs(model):
    problem = model.coordinate_problem
    hypothesis = problem.hypotheses[0]
    domain = next(d for d in hypothesis.domains if d.chart == 'identity')
    if np.any(interval_midpoint(domain.parameters) != 0) or model.radius_px <= 0:
        raise ValueError('Frozen positive-radius origin-centered domain required')
    points, k = interval_midpoint(hypothesis.points), interval_midpoint(problem.intrinsics)
    scale = np.array([.001] * 3 + [.00025] * 3)

    def project(p):
        g = p[3:]
        vector = points - p[:3]
        camera = ((1 - g @ g) * vector + 2 * (vector @ g)[:, None] * g
                  - 2 * np.cross(g, vector)) / (1 + g @ g)
        camera[:, 1:] *= -1.
        return camera[:, :2] / camera[:, 2:] * k[:2] + k[2:]

    def constraints(z):
        p = z * scale
        return np.r_[1. - np.sum(((project(p) - model.centers.lo) / model.radius_px) ** 2, axis=1),
                     1. - np.sum(((project(-p) - model.centers.lo) / model.radius_px) ** 2, axis=1)]

    rng = np.random.default_rng(42)
    records = []
    for start in (0, 3):
        for vector in [*np.eye(3), *-np.eye(3), *rng.normal(size=(32, 3))]:
            objective = np.zeros(6)
            objective[start:start + 3] = vector / np.linalg.norm(vector)
            candidate = minimize(lambda z: -objective @ z, np.zeros(6), jac=lambda z: -objective,
                method='SLSQP', bounds=list(zip(domain.parameters.lo / scale, domain.parameters.hi / scale)),
                constraints={'type': 'ineq', 'fun': constraints},
                options={'maxiter': 200, 'ftol': 1e-12, 'eps': 1e-8})
            record = dict(objective=objective.tolist(), optimizer_success=bool(candidate.success),
                          optimizer_status=int(candidate.status), iterations=int(candidate.nit), attempts=[])
            # Even unsuccessful optimization may propose a valid finite witness;
            # success never bypasses the same exact checks for either pose.
            if np.isfinite(candidate.x).all():
                proposed = candidate.x * scale
                record['proposed_parameters'] = proposed.tolist()
                for inward in (1., .9999, .999, .99, .95, .9, .8, .5):
                    p = proposed * inward
                    positive = verify_radial_pose(model, hypothesis, domain, p)
                    negative = verify_radial_pose(model, hypothesis, domain, -p)
                    accepted = positive['feasible'] and negative['feasible']
                    attempt = dict(scale=inward, parameters=p.tolist(), positive=positive, negative=negative,
                                   pair_feasible=accepted)
                    if accepted:
                        attempt['separation'] = pair_separation_proof(p)
                    record['attempts'].append(attempt)
            records.append(record)
    accepted = [a for r in records for a in r['attempts'] if a['pair_feasible']]
    violating = [a for a in accepted if a['separation']['disproves_common_2mm_ball']
                 or a['separation']['disproves_common_point5mrad_ball']]
    decimal_violating = [a for a in violating if a['positive']['exact_decimal_point1_pass']
                         and a['negative']['exact_decimal_point1_pass']]
    return dict(kind='exact_checked_radial_pair_proposals', objectives=records, objective_count=len(records),
                proposed_pair_count=sum(len(r['attempts']) for r in records), feasible_pair_count=len(accepted),
                optimizer_success_count=sum(r['optimizer_success'] for r in records),
                violating_pair_count=len(violating), exact_decimal_violating_pair_count=len(decimal_violating),
                maximum_translation_separation_m=max((a['separation']['translation_separation_m'] for a in accepted), default=None),
                maximum_attitude_separation_rad=max((a['separation']['attitude_separation_rad_diagnostic'] for a in accepted), default=None),
                conclusion='verified_radial_counterexample' if decimal_violating else 'no_counterexample_found_inconclusive',
                operational_bounds=None, global_optimum_proved=False)
