"""Frozen D14-11 joint-disk evidence experiments; no live simulation/rendering."""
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
from scipy.spatial.transform import Rotation

from scripts.radial_pose_feasibility import search_radial_pairs, verify_radial_pose
from src.slam.enclosure_intervals import Interval, IntervalArithmeticError, interval_midpoint
from src.slam.pose_enclosure import CHARTS, AssociationHypothesis, PoseDomain, PoseEnclosureProblem
from src.slam.radial_pose import RadialPoseProblem, contract_radial_domain, cube_directions, disk_support, solve_radial_pose
from tests.slam.test_landmark_reference import survey
from tests.slam.test_pose_enclosure import around, domains, make_problem, nominal_intrinsics, rational_project, witness_in_outer


pytestmark = pytest.mark.timeout(180)


def model_for(translation=(0., 0., 0.), gibbs=(0., 0., 0.), radius=.1):
    base = make_problem(translation, gibbs, pixel_error=radius)
    centers = interval_midpoint(base.pixels)
    # Bind the explicit measured center to a rectangle guaranteed to cover its
    # disk, rather than relying on reconstruction of an implicit box center.
    base = replace(base, pixels=around(centers, radius))
    return RadialPoseProblem(base, Interval.point(centers), radius)


def test_joint_support_encloses_exact_disk_assignments_without_averaging():
    rng = np.random.default_rng(42)
    coefficients = rng.normal(size=(6, 32))
    depth = Interval(np.linspace(-3., 1., 16), np.linspace(-2., 2., 16))
    radius = .1
    bound = disk_support(coefficients, depth, radius)
    for sample in range(64):
        z = depth.lo if sample % 2 else depth.hi
        error = [(Fraction(3, 5), Fraction(4, 5)), (Fraction(-4, 5), Fraction(3, 5)),
                 (Fraction(0), Fraction(-1)), (Fraction(1), Fraction(0))]
        for row in range(6):
            total = Fraction(0)
            for index in range(16):
                e = error[(sample + index) % 4]
                dot = sum(Fraction(float(coefficients[row, 2 * index + axis])) * e[axis] for axis in range(2))
                total += Fraction(radius) * Fraction(float(z[index])) * dot
            assert abs(total) <= Fraction(float(bound[row]))
    one = disk_support(np.array([[3., 4.]]), Interval.point([3.]), 2.)
    repeated = disk_support(np.array([[3., 4., 3., 4.]]), Interval.point([3., 3.]), 2.)
    assert float(one[0]) >= 30. and float(repeated[0]) >= 60.


def test_cube_cover_has_analytical_cosine_margin_for_exact_test_vectors():
    directions = cube_directions()
    assert len(directions) == 386
    assert len(set(map(tuple, directions))) == 386
    vectors = [*np.eye(3), *-np.eye(3), np.ones(3), -np.ones(3),
               *np.random.default_rng(42).normal(size=(64, 3))]
    for v in vectors:
        d = directions[np.argmax(directions @ v / np.linalg.norm(directions, axis=1))]
        vf, df = list(map(lambda x: Fraction(float(x)), v)), list(map(lambda x: Fraction(float(x)), d))
        dot = sum(a * b for a, b in zip(vf, df))
        assert dot >= 0
        assert dot ** 2 >= Fraction(15, 16) ** 2 * sum(x * x for x in vf) * sum(x * x for x in df)


def test_malformed_missing_radius_center_and_rectangle_bindings_refuse():
    model = model_for()
    for radius in (True, -.1, np.nan, np.inf, [.1]):
        with pytest.raises(ValueError):
            replace(model, radius_px=radius)
    with pytest.raises(ValueError):
        replace(model, centers=around(model.centers.lo, .001))
    with pytest.raises(ValueError):
        replace(model, centers=Interval.point(model.centers.lo[:-1]))
    with pytest.raises(ValueError):
        replace(model, coordinate_problem=make_problem(pixel_error=.005))
    assert solve_radial_pose(None).enclosure.enclosure_status == 'invalid'
    for budget in (True, 0, -1, 1.5):
        result = solve_radial_pose(model, max_passes=budget)
        assert not result.enclosure.search_complete and result.enclosure.translation_bound_m is None


def fixed_point_model(point, radius=.1):
    centers = Interval.point([[0., 0.]])
    root = PoseDomain(Interval.point(np.zeros(6)))
    h = AssociationHypothesis('fixed', Interval.point([point]), (root,))
    base = PoseEnclosureProblem(centers + Interval(-radius, radius), Interval.point([1., 1., 0., 0.]), (h,), 'synthetic')
    return RadialPoseProblem(base, centers, radius)


def test_diagonal_disk_exclusion_closed_contact_zero_radius_and_depth_crossing():
    diagonal = fixed_point_model([.09, .09, -1.])
    assert solve_radial_pose(diagonal).enclosure.enclosure_status == 'inconsistent'
    assert not verify_radial_pose(diagonal, diagonal.coordinate_problem.hypotheses[0],
                                  diagonal.coordinate_problem.hypotheses[0].domains[0], np.zeros(6))['feasible']
    for model in (fixed_point_model([.1, 0., -1.]), fixed_point_model([0., 0., -1.], radius=0.)):
        result = solve_radial_pose(model)
        assert witness_in_outer(result.enclosure, (0., 0., 0.), (0., 0., 0.), hypothesis='fixed')
        h = model.coordinate_problem.hypotheses[0]
        assert verify_radial_pose(model, h, h.domains[0], np.zeros(6))['feasible']
    contact = fixed_point_model([0., 0., -1.])
    h = contact.coordinate_problem.hypotheses[0]
    crossing = replace(h, points=Interval([[-.001, -.001, -.1]], [[.001, .001, .1]]))
    result = solve_radial_pose(replace(contact, coordinate_problem=replace(contact.coordinate_problem, hypotheses=(crossing,))))
    assert result.enclosure.enclosure_status != 'inconsistent' and result.enclosure.search_complete


def test_failed_arithmetic_and_preconditioner_cannot_authorize_or_erase_feasible_points():
    model = model_for()
    h = model.coordinate_problem.hypotheses[0]
    root = h.domains[0]
    unchanged, _ = contract_radial_domain(model, h, root, preconditioner=np.zeros((6, 32)))
    assert np.array_equal(unchanged.parameters.lo, root.parameters.lo)
    assert np.array_equal(unchanged.parameters.hi, root.parameters.hi)
    for coefficients in (np.full((6, 32), np.nan), np.zeros((6, 31))):
        with pytest.raises(ValueError):
            contract_radial_domain(model, h, root, preconditioner=coefficients)
    with pytest.raises(IntervalArithmeticError):
        contract_radial_domain(model, h, root, preconditioner=np.full((6, 32), np.finfo(float).max))
    huge = replace(h, domains=(PoseDomain(Interval.point([0., 0., 0., 1e308, 1e308, 1e308])),))
    result = solve_radial_pose(replace(model, coordinate_problem=replace(model.coordinate_problem, hypotheses=(huge,))))
    assert result.enclosure.enclosure_status == 'numerical_failure'
    assert result.enclosure.conditional_translation_radius_m is result.enclosure.translation_bound_m is None
    assert result.contracted_domains == ()


def test_old_coordinate_box_counterexample_is_not_a_radial_witness():
    model = model_for()
    h = model.coordinate_problem.hypotheses[0]
    p = np.array([.001369014284122849, -.0003436565267349692, .0004379846734035711,
                  .00006760161702140975, .0002524593157186448, .0001357856293719552])
    for sign in (-1., 1.):
        assert not verify_radial_pose(model, h, h.domains[0], sign * p)['feasible']


def test_joint_contraction_and_directional_radii_retain_64_perturbed_feasible_poses():
    rng = np.random.default_rng(42)
    points, k = np.concatenate(list(survey().values())), nominal_intrinsics()
    for index in range(64):
        chart = tuple(CHARTS)[index % 4]
        nominal = points * CHARTS[chart]
        actual = nominal + rng.uniform(-.8e-6, .8e-6, 3)
        actual_k = k + rng.uniform(-.8e-4, .8e-4, 4)
        t, g = rng.uniform(-.005, .005, 3), rng.uniform(-.001, .001, 3)
        exact = rational_project(actual, t, g, actual_k, chart)
        pixels = np.array([[float(value) for value in row] for row in exact])
        errors = rng.normal(size=(16, 2))
        errors *= rng.uniform(0., .08, (16, 1)) / np.linalg.norm(errors, axis=1)[:, None]
        centers = pixels + errors
        for row, observed in zip(exact, centers):
            assert sum((value - Fraction(float(observed[axis]))) ** 2 for axis, value in enumerate(row)) < Fraction('.1') ** 2
        root = next(d for d in domains() if d.chart == chart)
        h = AssociationHypothesis('perturbed', around(nominal, 1e-6), (root,))
        base = PoseEnclosureProblem(around(centers, .1), around(k, .0001), (h,), 'synthetic')
        result = solve_radial_pose(RadialPoseProblem(base, Interval.point(centers), .1))
        enclosure = result.enclosure
        assert enclosure.search_complete, result.snapshot()
        assert witness_in_outer(enclosure, t, g, hypothesis='perturbed', chart=chart)
        center = np.asarray(enclosure.conditional_center_parameters)
        assert np.linalg.norm(t - center[:3]) <= enclosure.conditional_translation_radius_m + 1e-14
        angle = (Rotation.from_quat([*center[3:], 1.]).inv() * Rotation.from_quat([*g, 1.])).magnitude()
        assert angle <= enclosure.conditional_attitude_radius_rad + 1e-14
        assert enclosure.metric_status == 'unavailable'


@pytest.fixture(scope='module')
def radial_cases():
    path = os.environ.get('ARGUS_RADIAL_POSE_ARTIFACTS')
    folder = Path(path) if path else None
    if folder:
        folder.mkdir(parents=True, exist_ok=False)
    report = dict(kind='D14-11_joint_radial_feasibility', criteria_revision='98b4f6b', artifact_complete=False,
                  physical_trials=0, new_renders=0, operational_bounds=None, cases={},
                  runtime=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
                               platform=platform.platform(), opencv_workers=cv2.getNumThreads(),
                               OMP_NUM_THREADS=os.environ.get('OMP_NUM_THREADS'),
                               OPENBLAS_NUM_THREADS=os.environ.get('OPENBLAS_NUM_THREADS'),
                               MKL_NUM_THREADS=os.environ.get('MKL_NUM_THREADS'), blas_worker_count_measured=False))
    results = {}

    def record(name, model, *, t=None, g=None, benchmark=False):
        result = solve_radial_pose(model)
        results[name] = (model, result)
        problem = model.coordinate_problem
        r = dict(result=result.snapshot(), scoring_translation=t, scoring_gibbs=g,
                 scoring_witness_enclosed=None if t is None else witness_in_outer(result.enclosure, t, g),
                 inputs=dict(centers=model.centers.lo.tolist(), radius_px=model.radius_px,
                    intrinsic_lower=problem.intrinsics.lo.tolist(), intrinsic_upper=problem.intrinsics.hi.tolist(),
                    hypotheses=[dict(id=h.hypothesis_id, point_lower=h.points.lo.tolist(), point_upper=h.points.hi.tolist(),
                        domains=[dict(chart=d.chart, lower=d.parameters.lo.tolist(), upper=d.parameters.hi.tolist()) for d in h.domains])
                                for h in problem.hypotheses]))
        if benchmark:
            calls, timings = [], []
            for _ in range(10):
                started = time.perf_counter()
                calls.append(solve_radial_pose(model))
                timings.append(time.perf_counter() - started)
            for call in calls:
                assert call.enclosure.parameter_hull_lower == result.enclosure.parameter_hull_lower
                assert call.enclosure.parameter_hull_upper == result.enclosure.parameter_hull_upper
                assert call.enclosure.conditional_translation_radius_m == result.enclosure.conditional_translation_radius_m
                assert call.enclosure.conditional_attitude_radius_rad == result.enclosure.conditional_attitude_radius_rad
            r['complete_call_timings_s'] = timings
            r['calls_over_10ms'] = sum(value > .01 for value in timings)
        report['cases'][name] = r
        if folder:
            (folder/'radial-report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
            print(name, result.enclosure.enclosure_status, result.enclosure.conditional_translation_radius_m,
                  result.enclosure.conditional_attitude_radius_rad, result.elapsed_wall_s, flush=True)

    scoring = [
        ('origin', (0., 0., 0.), (0., 0., 0.)),
        ('reserved-a', (.0003, -.0002, .0001), (.00003, -.00002, .00001)),
        ('reserved-b', (-.0004, .00015, -.0001), (-.00004, .000025, -.000015)),
        ('reserved-c', (.0007, .00025, -.0003), (.00006, -.000035, .000025)),
        ('reserved-d', (-.0006, -.00035, .0002), (-.00005, .00004, -.00003)),
        ('new-reserved-e', (.0002, .0006, -.00025), (-.000025, .000055, .00004)),
        ('new-reserved-f', (-.0008, .0001, .00035), (.000045, -.00005, -.00002)),
    ]
    for name, t, g in scoring:
        record(name, model_for(t, g), t=t, g=g, benchmark=True)
    record('tight-origin', model_for(radius=.005), t=(0., 0., 0.), g=(0., 0., 0.))
    origin = results['origin'][0]
    base = origin.coordinate_problem
    other = AssociationHypothesis('other-room', base.hypotheses[0].points + [6., 0., 0.], domains(offset=6.))
    record('two-rooms', replace(origin, coordinate_problem=replace(base, hypotheses=(*base.hypotheses, other))))
    k = nominal_intrinsics()
    weak_root = PoseDomain(Interval([0., 0., -.01, 0., 0., -.0025], [0., 0., .01, 0., 0., .0025]))
    h = AssociationHypothesis('weak', Interval.point([[0., 0., -2.]] * 4), (weak_root,))
    centers = Interval.point([[k[2], k[3]]] * 4)
    weak_base = PoseEnclosureProblem(centers + Interval(-.1, .1), around(k, .0001), (h,), 'synthetic')
    record('weak', RadialPoseProblem(weak_base, centers, .1))
    record('all-rotations', replace(origin, coordinate_problem=replace(base,
           hypotheses=(replace(base.hypotheses[0], domains=domains(all_rotations=True)),))))
    impossible_centers = origin.centers + 10000.
    # Use exact centers from a point addition's actual binary value explicitly.
    impossible_centers = Interval.point(interval_midpoint(impossible_centers))
    record('impossible', RadialPoseProblem(replace(base, pixels=impossible_centers + Interval(-.1, .1)), impossible_centers, .1))
    behind = AssociationHypothesis('behind', Interval.point([[0., 0., 2.]] * 16), (base.hypotheses[0].domains[0],))
    record('behind', replace(origin, coordinate_problem=replace(base, hypotheses=(behind,))))
    report['witness_search'] = search_radial_pairs(origin)
    report['artifact_complete'] = True
    if folder:
        (folder/'radial-report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
    return results, report


def test_frozen_cases_preserve_all_known_feasible_poses_and_refuse_operational_bounds(radial_cases):
    results, report = radial_cases
    for name in ('origin', 'reserved-a', 'reserved-b', 'reserved-c', 'reserved-d', 'new-reserved-e', 'new-reserved-f', 'tight-origin'):
        assert report['cases'][name]['scoring_witness_enclosed'], report['cases'][name]
        assert results[name][1].enclosure.search_complete
    rooms = results['two-rooms'][1]
    assert rooms.enclosure.enclosure_status == 'too_wide'
    assert not rooms.directional_refinement['applied']
    assert witness_in_outer(rooms.enclosure, (0., 0., 0.), (0., 0., 0.))
    assert witness_in_outer(rooms.enclosure, (6., 0., 0.), (0., 0., 0.), hypothesis='other-room')
    weak = results['weak'][1].enclosure
    assert weak.enclosure_status == 'too_wide'
    for sign in (-1., 1.):
        assert witness_in_outer(weak, (0., 0., sign * .01), (0., 0., sign * .0025), hypothesis='weak')
    broad = results['all-rotations'][1]
    assert broad.enclosure.enclosure_status == 'too_wide' and not broad.directional_refinement['applied']
    assert witness_in_outer(broad.enclosure, (0., 0., 0.), (0., 0., 0.))
    for name in ('impossible', 'behind'):
        assert results[name][1].enclosure.enclosure_status == 'inconsistent'
        assert results[name][1].enclosure.conditional_translation_radius_m is None
    for _, result in results.values():
        assert result.processed_roots == result.input_roots
        assert result.enclosure.metric_status == 'unavailable' and result.enclosure.translation_bound_m is None
        json.dumps(result.snapshot(), allow_nan=False)
    search = report['witness_search']
    assert search['objective_count'] == 76 and search['proposed_pair_count'] == 608
    assert search['feasible_pair_count'] > 0 and search['operational_bounds'] is None


def test_joint_result_still_cannot_authorize_motion_or_clear_rank_loss(radial_cases):
    from src.exploration.pose_uncertainty import PoseMapUncertainty
    from src.slam.pose_support import PoseChainSupport
    result = radial_cases[0]['tight-origin'][1]
    gate = PoseMapUncertainty()
    assert gate.check(result.snapshot(), now=0., max_age=.15, pose=np.eye(4), points=np.zeros((1, 3)),
                      camera_offset=.4, budget=.05, body_xy=np.zeros(2)) == 'pose_uncertainty_unavailable'
    support = PoseChainSupport()
    support.update(0., accepted=True, rank=0, seeded=True)
    support.update(.1, accepted=True, rank=5)
    support.update(.2, accepted=True, rank=6)
    assert not support.supported and gate.navigation is None
