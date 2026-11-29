"""Offline exact feasible-pair witnesses; optimization never supplies a bound.

Inputs and poses are synthetic conditional hypotheses, not acquired metrology.
No live provider imports this script. A failed candidate is simply discarded.
"""
from fractions import Fraction

import numpy as np
from scipy.optimize import linprog

from src.slam.pose_enclosure import CHARTS


def exact_projection(points, translation, gibbs, intrinsics, chart='identity'):
    """Independent rational vector/quaternion conjugation for binary inputs."""
    f = lambda value: Fraction(float(value))
    g = list(map(f, gibbs))
    squared = sum(value * value for value in g)
    rows = []
    for point in points:
        vector = [(f(point[i]) - f(translation[i])) * int(CHARTS[chart][i]) for i in range(3)]
        dot = sum(g[i] * vector[i] for i in range(3))
        cross = [g[1] * vector[2] - g[2] * vector[1], g[2] * vector[0] - g[0] * vector[2],
                 g[0] * vector[1] - g[1] * vector[0]]
        camera = [((1 - squared) * vector[i] + 2 * g[i] * dot - 2 * cross[i]) / (1 + squared)
                  for i in range(3)]
        camera[1], camera[2] = -camera[1], -camera[2]
        if camera[2] <= 0:
            return None
        rows.append([f(intrinsics[0]) * camera[0] / camera[2] + f(intrinsics[2]),
                     f(intrinsics[1]) * camera[1] / camera[2] + f(intrinsics[3])])
    return rows


def verify_pose(problem, hypothesis, domain, parameters):
    """Exact feasibility of one pose and midpoint nuisance assignment only."""
    parameters = np.asarray(parameters, dtype=float)
    if parameters.shape != (6,) or not np.isfinite(parameters).all():
        raise ValueError('Six finite pose parameters required')
    if ((parameters < domain.parameters.lo) | (parameters > domain.parameters.hi)).any():
        return dict(feasible=False, reason='outside_declared_pose_domain')
    points = hypothesis.points.lo / 2. + hypothesis.points.hi / 2.
    intrinsics = problem.intrinsics.lo / 2. + problem.intrinsics.hi / 2.
    # Explicitly check the chosen nuisance witnesses as well as the pose.
    assert ((hypothesis.points.lo <= points) & (points <= hypothesis.points.hi)).all()
    assert ((problem.intrinsics.lo <= intrinsics) & (intrinsics <= problem.intrinsics.hi)).all()
    projected = exact_projection(points, parameters[:3], parameters[3:], intrinsics, domain.chart)
    if projected is None:
        return dict(feasible=False, reason='nonpositive_depth')
    errors = []
    radial_pass = True
    for index, row in enumerate(projected):
        squared = Fraction(0)
        for axis, value in enumerate(row):
            if not Fraction(float(problem.pixels.lo[index, axis])) <= value <= Fraction(float(problem.pixels.hi[index, axis])):
                return dict(feasible=False, reason='outside_measured_interval')
            center = problem.pixels.lo[index, axis] / 2. + problem.pixels.hi[index, axis] / 2.
            squared += (value - Fraction(float(center))) ** 2
        errors.append(float(squared) ** .5)
        radial_pass &= squared <= Fraction('0.1') ** 2
    return dict(feasible=True, reason='exact_rational_projection_with_admitted_nuisance_witness',
                maximum_radial_error_px=max(errors), exact_radial_point1_screen_pass=bool(radial_pass))


def pair_separation_proof(parameters):
    """Exact lower tests for the symmetric poses +/-parameters, |g| <=1.

    For 0<=s<=1, atan(s)>=s-s^3/3. A rational h<=sqrt(g.g)
    gives the conservative lower bound 4*(h-h^3/3) on separation.
    The translation comparison is exact squared Euclidean distance.
    """
    p = [Fraction(float(value)) for value in parameters]
    translation_squared = 4 * sum(value * value for value in p[:3])
    squared = sum(value * value for value in p[3:])
    if squared > 1:
        raise ValueError('Small symmetric Gibbs witness required')
    lower = float(np.sqrt(float(squared)))
    while Fraction(lower) ** 2 > squared:
        lower = float(np.nextafter(lower, 0.))
    h = Fraction(lower)
    angular_lower = 4 * (h - h ** 3 / 3)
    return dict(translation_separation_m=float(translation_squared) ** .5,
                attitude_separation_rad_diagnostic=4 * float(np.arctan(float(np.sqrt(float(squared))))),
                attitude_separation_lower_rad=float(angular_lower),
                exact_attitude_lower_fraction=str(angular_lower),
                exact_translation_squared_fraction=str(translation_squared),
                disproves_common_2mm_ball=translation_squared > Fraction('0.004') ** 2,
                disproves_common_point5mrad_ball=angular_lower > Fraction('0.001'))


def search_feasible_pairs(problem):
    """Frozen 76 LP objectives; verify both actual nonlinear poses at six scales."""
    hypothesis = problem.hypotheses[0]
    domain = next(value for value in hypothesis.domains if value.chart == 'identity')
    center = domain.parameters.lo / 2. + domain.parameters.hi / 2.
    if np.any(center != 0):
        raise ValueError('This diagnostic requires the frozen origin-centered domain')
    points = hypothesis.points.lo / 2. + hypothesis.points.hi / 2.
    k = problem.intrinsics.lo / 2. + problem.intrinsics.hi / 2.

    def project(p):
        g = p[3:]
        vector = points - p[:3]
        camera = ((1 - g @ g) * vector + 2 * (vector @ g)[:, None] * g
                  - 2 * np.cross(g, vector)) / (1 + g @ g)
        camera[:, 1:] *= -1.
        return (camera[:, :2] / camera[:, 2:] * k[:2] + k[2:]).reshape(-1)

    nominal = project(center)
    jacobian = np.column_stack([(project(center + np.eye(6)[axis] * 1e-7)
                                 - project(center - np.eye(6)[axis] * 1e-7)) / 2e-7 for axis in range(6)])
    constraints = np.concatenate((jacobian, -jacobian))
    allowance = np.r_[problem.pixels.hi.reshape(-1) - nominal, nominal - problem.pixels.lo.reshape(-1)]
    rng = np.random.default_rng(42)
    objectives = []
    for start in (0, 3):
        vectors = [*np.eye(3), *-np.eye(3), *rng.normal(size=(32, 3))]
        for vector in vectors:
            objective = np.zeros(6)
            objective[start:start + 3] = vector / np.linalg.norm(vector)
            objectives.append(objective)
    records = []
    for index, objective in enumerate(objectives):
        candidate = linprog(-objective, A_ub=constraints, b_ub=allowance,
                            bounds=list(zip(domain.parameters.lo, domain.parameters.hi)), method='highs')
        record = dict(objective_index=index, objective=objective.tolist(), lp_success=bool(candidate.success), attempts=[])
        if candidate.success:
            record['lp_parameters'] = candidate.x.tolist()
            for scale in (1., .99, .95, .9, .8, .5):
                p = scale * candidate.x
                positive = verify_pose(problem, hypothesis, domain, p)
                negative = verify_pose(problem, hypothesis, domain, -p)
                accepted = positive['feasible'] and negative['feasible']
                attempt = dict(scale=scale, parameters=p.tolist(), positive=positive, negative=negative,
                               pair_feasible=accepted)
                if accepted:
                    attempt['separation'] = pair_separation_proof(p)
                record['attempts'].append(attempt)
        records.append(record)
    feasible = [a for r in records for a in r['attempts'] if a['pair_feasible']]
    violating = [a for a in feasible if a['separation']['disproves_common_2mm_ball']
                 or a['separation']['disproves_common_point5mrad_ball']]
    radial = [a for a in feasible if a['positive']['exact_radial_point1_screen_pass']
              and a['negative']['exact_radial_point1_screen_pass']]
    radial_violating = [a for a in radial if a['separation']['disproves_common_2mm_ball']
                       or a['separation']['disproves_common_point5mrad_ball']]
    return dict(kind='synthetic_exact_feasible_pair_search', certified_bounds=None, objectives=records,
                objective_count=len(records), proposed_pair_count=sum(len(r['attempts']) for r in records),
                feasible_pair_count=len(feasible), violating_pair_count=len(violating),
                exact_radial_point1_feasible_pair_count=len(radial),
                exact_radial_point1_violating_pair_count=len(radial_violating),
                maximum_feasible_translation_separation_m=max((a['separation']['translation_separation_m'] for a in feasible), default=None),
                maximum_feasible_attitude_separation_rad=max((a['separation']['attitude_separation_rad_diagnostic'] for a in feasible), default=None),
                conclusion='verified_counterexample' if violating else 'no_counterexample_found_inconclusive',
                scope='original_per_coordinate_pixel_boxes_and_supplied_domain_only')
