"""D14-10 frozen synthetic feasibility/mean-value tests; no live rendering."""
from dataclasses import replace
from fractions import Fraction
import json
import os
from pathlib import Path
import platform
import time

import cv2
import numpy as np
import pytest
import scipy

from scripts.pose_input_feasibility import pair_separation_proof, search_feasible_pairs, verify_pose
from src.slam.enclosure_intervals import Interval, IntervalArithmeticError
from src.slam.pose_contraction import contract_domain, outward_sum, polynomial_observations, solve_pose_contraction
from src.slam.pose_enclosure import CHARTS, AssociationHypothesis, PoseDomain, PoseEnclosureProblem
from tests.slam.test_pose_enclosure import around, domains, make_problem, nominal_intrinsics, rational_project, witness_in_outer
from tests.slam.test_landmark_reference import survey


pytestmark = pytest.mark.timeout(180)


def exact_equations(points, pixels, k, parameters, chart):
    """Independent vector-quaternion polynomial, exact for all binary inputs."""
    f = lambda value: value if isinstance(value, Fraction) else Fraction(float(value))
    p = list(map(f, parameters))
    g = p[3:]
    squared = sum(v * v for v in g)
    result = []
    for point, pixel in zip(points, pixels):
        vector = [(f(point[i]) - p[i]) * int(CHARTS[chart][i]) for i in range(3)]
        dot = sum(g[i] * vector[i] for i in range(3))
        cross = [g[1] * vector[2] - g[2] * vector[1], g[2] * vector[0] - g[0] * vector[2],
                 g[0] * vector[1] - g[1] * vector[0]]
        camera = [(1 - squared) * vector[i] + 2 * g[i] * dot - 2 * cross[i] for i in range(3)]
        camera[1], camera[2] = -camera[1], -camera[2]
        result.extend((f(k[0]) * camera[0] + (f(k[2]) - f(pixel[0])) * camera[2],
                       f(k[1]) * camera[1] + (f(k[3]) - f(pixel[1])) * camera[2]))
    return result


@pytest.mark.parametrize('count', [0, 1, 3, 16, 17, 32])
def test_outward_tree_sum_encloses_exact_cancellation_and_odd_tails(count):
    values = np.random.default_rng(42).normal(size=(2, count))
    result = outward_sum(Interval.point(values), axis=1)
    for row in range(2):
        exact = sum((Fraction(float(value)) for value in values[row]), Fraction(0))
        assert Fraction(float(result.lo[row])) <= exact <= Fraction(float(result.hi[row]))


@pytest.mark.parametrize('chart', list(CHARTS))
def test_polynomial_derivatives_enclose_independent_exact_cubic_stencil(chart):
    original = make_problem()
    # Exact central five-point differentiation is an identity for these cubic
    # equations; no floating finite-difference tolerance is used as evidence.
    points = original.hypotheses[0].points.lo / 2 + original.hypotheses[0].points.hi / 2
    pixels = original.pixels.lo / 2 + original.pixels.hi / 2
    k = nominal_intrinsics()
    problem = replace(original, pixels=Interval.point(pixels), intrinsics=Interval.point(k))
    hypothesis = replace(original.hypotheses[0], points=Interval.point(points))
    for g in ((0., 0., 0.), (1., -1., 1.)):
        parameters = [.0003, -.0002, .0001, *g]
        value, jacobian = polynomial_observations(problem, hypothesis, PoseDomain(Interval.point(parameters), chart))
        exact = exact_equations(points, pixels, k, parameters, chart)
        for row, target in enumerate(exact):
            assert Fraction(float(value.lo[row])) <= target <= Fraction(float(value.hi[row]))
        for axis in range(6):
            step = Fraction(1, 1024)
            probes = []
            for scale in (-2, -1, 1, 2):
                p = [Fraction(float(v)) for v in parameters]
                p[axis] += scale * step
                probes.append(exact_equations(points, pixels, k, p, chart))
            for row in range(len(exact)):
                target = (probes[0][row] - 8 * probes[1][row] + 8 * probes[2][row] - probes[3][row]) / (12 * step)
                assert Fraction(float(jacobian.lo[row, axis])) <= target <= Fraction(float(jacobian.hi[row, axis]))


def test_contraction_retains_64_feasible_poses_with_simultaneous_common_nuisance_perturbations():
    rng = np.random.default_rng(42)
    points = np.concatenate(list(survey().values()))
    k = nominal_intrinsics()
    for index in range(64):
        chart = tuple(CHARTS)[index % 4]
        nominal = points * CHARTS[chart]
        actual = nominal + rng.uniform(-.8e-6, .8e-6, 3)
        actual_k = k + rng.uniform(-.8e-4, .8e-4, 4)
        translation, gibbs = rng.uniform(-.005, .005, 3), rng.uniform(-.001, .001, 3)
        observed = np.array([[float(value) for value in row] for row in rational_project(actual, translation, gibbs, actual_k, chart)])
        root = next(d for d in domains() if d.chart == chart)
        h = AssociationHypothesis('perturbed', around(nominal, 1e-6), (root,))
        problem = PoseEnclosureProblem(around(observed, .1), around(k, .0001), (h,), 'synthetic')
        result = solve_pose_contraction(problem)
        assert result.enclosure.search_complete, result.snapshot()
        assert witness_in_outer(result.enclosure, translation, gibbs, hypothesis='perturbed', chart=chart)
        assert result.enclosure.metric_status == 'unavailable'


def test_arbitrary_preconditioner_cannot_manufacture_information_or_unsafe_arithmetic():
    problem = make_problem(pixel_error=.1)
    h = problem.hypotheses[0]
    root = h.domains[0]
    unchanged, _ = contract_domain(problem, h, root, preconditioner=np.zeros((6, 32)))
    assert np.array_equal(unchanged.parameters.lo, root.parameters.lo)
    assert np.array_equal(unchanged.parameters.hi, root.parameters.hi)
    rng = np.random.default_rng(42)
    arbitrary, _ = contract_domain(problem, h, root, preconditioner=rng.normal(size=(6, 32)))
    assert arbitrary is not None
    assert ((arbitrary.parameters.lo <= 0) & (arbitrary.parameters.hi >= 0)).all()
    with pytest.raises(ValueError):
        contract_domain(problem, h, root, preconditioner=np.zeros((6, 31)))
    with pytest.raises(ValueError):
        contract_domain(problem, h, root, preconditioner=np.full((6, 32), np.nan))
    with pytest.raises(IntervalArithmeticError):
        contract_domain(problem, h, root, preconditioner=np.full((6, 32), np.finfo(float).max))
    for bad in (True, 0, -1, 1.5):
        result = solve_pose_contraction(problem, max_passes=bad)
        assert not result.enclosure.search_complete and result.enclosure.translation_bound_m is None
    assert solve_pose_contraction(None).enclosure.enclosure_status == 'invalid'


def test_exact_feasibility_and_separation_checks_refuse_spurious_numerical_witnesses():
    problem = make_problem(pixel_error=.1)
    h, d = problem.hypotheses[0], problem.hypotheses[0].domains[0]
    assert verify_pose(problem, h, d, np.zeros(6))['feasible']
    assert not verify_pose(problem, h, d, np.array([.01, 0, 0, 0, 0, 0]))['feasible']
    assert not verify_pose(problem, h, d, np.array([.02, 0, 0, 0, 0, 0]))['feasible']
    # Binary64 .002 is slightly above the exact decimal 2 mm contract. Check
    # adjacent values on either side, without assuming decimal equality.
    assert not pair_separation_proof([np.nextafter(.002, 0.), 0, 0, 0, 0, 0])['disproves_common_2mm_ball']
    assert pair_separation_proof([.002, 0, 0, 0, 0, 0])['disproves_common_2mm_ball']
    assert pair_separation_proof([.0021, 0, 0, 0, 0, 0])['disproves_common_2mm_ball']
    assert not pair_separation_proof([0, 0, 0, .00025, 0, 0])['disproves_common_point5mrad_ball']
    assert pair_separation_proof([0, 0, 0, .00026, 0, 0])['disproves_common_point5mrad_ball']


def test_closed_contact_zero_crossing_and_failed_proof_remain_conservative():
    k = nominal_intrinsics()
    root = PoseDomain(Interval.point(np.zeros(6)))
    point = AssociationHypothesis('contact', Interval.point([[0., 0., -2.]]), (root,))
    problem = PoseEnclosureProblem(Interval.point([[k[2], k[3]]]), Interval.point(k), (point,), 'synthetic')
    result = solve_pose_contraction(problem)
    assert witness_in_outer(result.enclosure, (0., 0., 0.), (0., 0., 0.), hypothesis='contact')
    crossing = replace(point, points=Interval([[-.001, -.001, -.1]], [[.001, .001, .1]]))
    result = solve_pose_contraction(replace(problem, hypotheses=(crossing,)))
    assert result.enclosure.search_complete and result.enclosure.enclosure_status != 'inconsistent'
    huge = replace(point, domains=(PoseDomain(Interval.point([0., 0., 0., 1e308, 1e308, 1e308])),))
    result = solve_pose_contraction(replace(problem, hypotheses=(huge,)))
    assert result.enclosure.enclosure_status == 'numerical_failure'
    assert result.enclosure.translation_bound_m is result.enclosure.conditional_translation_radius_m is None
    assert result.contracted_domains == ()
    json.dumps(result.snapshot(), allow_nan=False)


@pytest.fixture(scope='module')
def feasibility_cases():
    path = os.environ.get('ARGUS_POSE_FEASIBILITY_ARTIFACTS')
    folder = Path(path) if path else None
    if folder:
        folder.mkdir(parents=True, exist_ok=False)
    report = dict(kind='D14-10_original_input_feasibility', criteria_revision='8e06ba8', artifact_complete=False,
                  physical_trials=0, new_renders=0, operational_bounds=None, cases={},
                  runtime=dict(python=platform.python_version(), platform=platform.platform(), numpy=np.__version__,
                               scipy=scipy.__version__, opencv_workers=cv2.getNumThreads(),
                               OMP_NUM_THREADS=os.environ.get('OMP_NUM_THREADS'),
                               OPENBLAS_NUM_THREADS=os.environ.get('OPENBLAS_NUM_THREADS'),
                               MKL_NUM_THREADS=os.environ.get('MKL_NUM_THREADS'), blas_worker_count_measured=False))
    results = {}

    def record(name, problem, *, translation=None, gibbs=None, benchmark=False):
        result = solve_pose_contraction(problem)
        results[name] = (problem, result)
        r = dict(result=result.snapshot(), scoring_translation=translation, scoring_gibbs=gibbs,
                 scoring_witness_enclosed=None if translation is None else witness_in_outer(result.enclosure, translation, gibbs),
                 inputs=dict(pixel_lower=problem.pixels.lo.tolist(), pixel_upper=problem.pixels.hi.tolist(),
                    intrinsic_lower=problem.intrinsics.lo.tolist(), intrinsic_upper=problem.intrinsics.hi.tolist(),
                    hypotheses=[dict(id=h.hypothesis_id, point_lower=h.points.lo.tolist(), point_upper=h.points.hi.tolist(),
                        domains=[dict(chart=d.chart, lower=d.parameters.lo.tolist(), upper=d.parameters.hi.tolist()) for d in h.domains])
                                for h in problem.hypotheses]))
        if benchmark:
            # The first call above is warm-up; all ten full subsequent calls
            # include projection, preconditioner, every pass and summary cost.
            repeated, timings = [], []
            for _ in range(10):
                started = time.perf_counter()
                repeated.append(solve_pose_contraction(problem))
                timings.append(time.perf_counter() - started)
            for candidate in repeated:
                assert candidate.enclosure.enclosure_status == result.enclosure.enclosure_status
                assert candidate.enclosure.parameter_hull_lower == result.enclosure.parameter_hull_lower
                assert candidate.enclosure.parameter_hull_upper == result.enclosure.parameter_hull_upper
            r['complete_call_timings_s'] = timings
            r['calls_over_10ms'] = sum(t > .01 for t in r['complete_call_timings_s'])
        report['cases'][name] = r
        if folder:
            (folder/'feasibility-report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
            print(name, result.enclosure.enclosure_status, result.enclosure.conditional_translation_radius_m,
                  result.enclosure.conditional_attitude_radius_rad, result.elapsed_wall_s, flush=True)

    scoring = [
        ('origin', (0., 0., 0.), (0., 0., 0.)),
        ('reserved-a', (.0003, -.0002, .0001), (.00003, -.00002, .00001)),
        ('reserved-b', (-.0004, .00015, -.0001), (-.00004, .000025, -.000015)),
        ('new-reserved-c', (.0007, .00025, -.0003), (.00006, -.000035, .000025)),
        ('new-reserved-d', (-.0006, -.00035, .0002), (-.00005, .00004, -.00003)),
    ]
    for name, translation, gibbs in scoring:
        record(name, make_problem(translation, gibbs, pixel_error=.1), translation=translation, gibbs=gibbs, benchmark=True)
    record('tight-origin', make_problem(), translation=(0., 0., 0.), gibbs=(0., 0., 0.))
    origin = results['origin'][0]
    other = AssociationHypothesis('other-room', origin.hypotheses[0].points + [6., 0., 0.], domains(offset=6.))
    record('two-rooms', replace(origin, hypotheses=(*origin.hypotheses, other)))
    k = nominal_intrinsics()
    weak_root = PoseDomain(Interval([0., 0., -.01, 0., 0., -.0025], [0., 0., .01, 0., 0., .0025]))
    weak = AssociationHypothesis('weak', Interval.point([[0., 0., -2.]] * 4), (weak_root,))
    record('weak', PoseEnclosureProblem(around([[k[2], k[3]]] * 4, .1), around(k, .0001), (weak,), 'synthetic'))
    record('all-rotations', replace(origin, hypotheses=(replace(origin.hypotheses[0], domains=domains(all_rotations=True)),)))
    record('impossible', replace(origin, pixels=around(origin.pixels.lo + 10000., .1)))
    record('behind', replace(origin, hypotheses=(AssociationHypothesis('behind', Interval.point([[0., 0., 2.]] * 16),
                                              (origin.hypotheses[0].domains[0],)),)))
    report['witness_search'] = search_feasible_pairs(origin)
    report['artifact_complete'] = True
    if folder:
        (folder/'feasibility-report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
    return results, report


def test_frozen_feasibility_cases_keep_all_known_poses_and_operational_refusal(feasibility_cases):
    results, report = feasibility_cases
    for name in ('origin', 'reserved-a', 'reserved-b', 'new-reserved-c', 'new-reserved-d', 'tight-origin'):
        assert report['cases'][name]['scoring_witness_enclosed'], report['cases'][name]
        assert results[name][1].enclosure.search_complete
    rooms = results['two-rooms'][1].enclosure
    assert rooms.enclosure_status == 'too_wide'
    assert witness_in_outer(rooms, (0., 0., 0.), (0., 0., 0.))
    assert witness_in_outer(rooms, (6., 0., 0.), (0., 0., 0.), hypothesis='other-room')
    weak = results['weak'][1].enclosure
    assert weak.enclosure_status == 'too_wide'
    for sign in (-1., 1.):
        assert witness_in_outer(weak, (0., 0., sign * .01), (0., 0., sign * .0025), hypothesis='weak')
    broad = results['all-rotations'][1].enclosure
    assert broad.enclosure_status == 'too_wide'
    assert witness_in_outer(broad, (0., 0., 0.), (0., 0., 0.))
    for name in ('impossible', 'behind'):
        assert results[name][1].enclosure.enclosure_status == 'inconsistent'
    for _, result in results.values():
        assert result.processed_roots == result.input_roots
        assert result.enclosure.metric_status == 'unavailable'
        assert result.enclosure.translation_bound_m is result.enclosure.attitude_bound_rad is None
        json.dumps(result.snapshot(), allow_nan=False)
    search = report['witness_search']
    assert search['objective_count'] == 76
    assert search['proposed_pair_count'] == 456
    assert search['feasible_pair_count'] > 0
    assert search['certified_bounds'] is None


def test_contracted_conditional_result_still_cannot_authorize_navigation(feasibility_cases):
    from src.exploration.pose_uncertainty import PoseMapUncertainty
    result = feasibility_cases[0]['tight-origin'][1]
    gate = PoseMapUncertainty()
    assert gate.check(result.snapshot(), now=0., max_age=.15, pose=np.eye(4), points=np.zeros((1, 3)),
                      camera_offset=.4, budget=.05, body_xy=np.zeros(2)) == 'pose_uncertainty_unavailable'
