"""Frozen D14-9 synthetic enclosure/ambiguity tests; no simulator or truth API."""
from dataclasses import replace
from fractions import Fraction
import json
import os
from pathlib import Path

import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from src.bridge.sensor_types import CameraIntrinsics
from src.slam.enclosure_intervals import Interval
from src.slam.pose_enclosure import (
    CHARTS, AssociationHypothesis, EnclosureSettings, PoseDomain, PoseEnclosureProblem,
    possible_pose_boxes, rotation_intervals, solve_pose_enclosure,
)
from tests.slam.test_landmark_reference import survey


# The shared fixture performs nine searches, including a deliberate 200k-box
# weak-geometry case. Keep a bounded test timeout without changing solver work.
pytestmark = pytest.mark.timeout(180)


def around(center, radius):
    return Interval.point(center) + Interval(-radius, radius)


def rational_project(points, translation, gibbs, intrinsics, chart='identity'):
    """Independent exact vector/quaternion conjugation, not interval matrices."""
    f = lambda value: Fraction(float(value))
    g = [f(value) for value in gibbs]
    squared = sum(value * value for value in g)
    denominator = 1 + squared
    rows = []
    for point in points:
        vector = [(f(point[i]) - f(translation[i])) * int(CHARTS[chart][i]) for i in range(3)]
        dot = sum(g[i] * vector[i] for i in range(3))
        cross = [g[1] * vector[2] - g[2] * vector[1],
                 g[2] * vector[0] - g[0] * vector[2],
                 g[0] * vector[1] - g[1] * vector[0]]
        camera = [((1 - squared) * vector[i] + 2 * g[i] * dot - 2 * cross[i]) / denominator
                  for i in range(3)]
        camera[1], camera[2] = -camera[1], -camera[2]
        assert camera[2] > 0
        rows.append([f(intrinsics[0]) * camera[0] / camera[2] + f(intrinsics[2]),
                     f(intrinsics[1]) * camera[1] / camera[2] + f(intrinsics[3])])
    return rows


def nominal_intrinsics():
    intrinsics = CameraIntrinsics.from_fov(1920, 1440, 70.)
    return np.array([intrinsics.fx, intrinsics.fy, intrinsics.cx, intrinsics.cy])


def domains(*, offset=0., all_rotations=False):
    center = np.array([offset, 0., 0., 0., 0., 0.])
    radii = np.array([.010] * 3 + ([1.] * 3 if all_rotations else [.0025] * 3))
    return tuple(PoseDomain(around(center, radii), chart) for chart in CHARTS)


def make_problem(translation=(0., 0., 0.), gibbs=(0., 0., 0.), *, pixel_error=.005):
    points = np.concatenate(list(survey().values()))
    intrinsics = nominal_intrinsics()
    exact_pixels = rational_project(points, translation, gibbs, intrinsics)
    measured = np.array([[float(value) for value in row] for row in exact_pixels])
    pixels = around(measured, pixel_error)
    # Independently check that conversion to binary64 did not exclude the exact
    # generated measurements. The scoring pose is never passed to the solver.
    for index, row in enumerate(exact_pixels):
        for axis, value in enumerate(row):
            assert Fraction(float(pixels.lo[index, axis])) <= value <= Fraction(float(pixels.hi[index, axis]))
    hypothesis = AssociationHypothesis('survey-A', around(points, 1e-6), domains())
    return PoseEnclosureProblem(pixels, around(intrinsics, .0001), (hypothesis,), 'synthetic-world-A')


def witness_in_outer(result, translation, gibbs, *, hypothesis='survey-A', chart='identity'):
    value = np.array([*translation, *gibbs])
    return any(box.hypothesis_id == hypothesis and box.chart == chart
               and (np.asarray(box.lower) <= value).all() and (value <= np.asarray(box.upper)).all()
               for box in result.outer_boxes)


def test_rotation_and_projection_intervals_never_prune_constructed_feasible_witnesses():
    rng = np.random.default_rng(42)
    nominal_points = np.concatenate(list(survey().values()))
    k = nominal_intrinsics()
    for sample in range(64):
        chart = tuple(CHARTS)[sample % 4]
        nominal = nominal_points * CHARTS[chart]
        actual_points = nominal + rng.uniform(-.8e-6, .8e-6, 3)
        actual_k = k + rng.uniform(-.8e-4, .8e-4, 4)
        translation = rng.uniform(-.005, .005, 3)
        gibbs = rng.uniform(-.001, .001, 3)
        observed = np.array([[float(value) for value in row]
                             for row in rational_project(actual_points, translation, gibbs, actual_k, chart)])
        parameters = around(np.r_[translation, gibbs], np.array([.0001] * 3 + [.00001] * 3))
        hypothesis = AssociationHypothesis('constructed', around(nominal, 1e-6), (PoseDomain(parameters, chart),))
        problem = PoseEnclosureProblem(around(observed, .005), around(k, .0001), (hypothesis,), 'synthetic')
        assert possible_pose_boxes(problem, [0], [chart], parameters.lo[None], parameters.hi[None])[0]
        rotation = rotation_intervals(Interval.point(gibbs))
        actual = Rotation.from_quat([*gibbs, 1.]).as_matrix()
        for i in range(3):
            for j in range(3):
                # SciPy is an independent numerical comparison, not an exact
                # pruning primitive. Fraction tests cover elementary arithmetic.
                assert float(rotation[i][j].lo) - 1e-14 <= actual[i, j] <= float(rotation[i][j].hi) + 1e-14


def test_chart_atlas_covers_unit_quaternions_with_bounded_gibbs_coordinates():
    rng = np.random.default_rng(42)
    for values in [*np.eye(4), *rng.normal(size=(64, 4))]:
        # Quaternion order here is w,x,y,z; select a largest component.
        w, x, y, z = values
        index = int(np.argmax(np.abs(values)))
        relative = [(w, x, y, z), (x, -w, z, -y), (y, -z, -w, x), (z, y, -x, -w)][index]
        g = np.asarray(relative[1:]) / relative[0]
        assert (np.abs(g) <= 1.).all()


def test_rotation_entries_enclose_exact_quaternion_action_at_chart_boundaries():
    # Check the rational matrix against independently written exact vector
    # conjugation at points throughout [-1,1]^3, including chart boundaries.
    rng = np.random.default_rng(42)
    samples = [np.zeros(3), np.ones(3), -np.ones(3), np.array([1., -1., 0.]),
               *rng.uniform(-1., 1., (32, 3))]
    for values in samples:
        g = [Fraction(float(value)) for value in values]
        squared = sum(value * value for value in g)
        rotation = rotation_intervals(Interval.point(values))
        for column, basis in enumerate(np.eye(3, dtype=int)):
            dot = sum(g[i] * int(basis[i]) for i in range(3))
            cross = [g[1] * int(basis[2]) - g[2] * int(basis[1]),
                     g[2] * int(basis[0]) - g[0] * int(basis[2]),
                     g[0] * int(basis[1]) - g[1] * int(basis[0])]
            for row in range(3):
                target = ((1 - squared) * int(basis[row]) + 2 * g[row] * dot + 2 * cross[row]) / (1 + squared)
                assert Fraction(float(rotation[row][column].lo)) <= target <= Fraction(float(rotation[row][column].hi))


def test_positive_depth_crossing_and_closed_contact_do_not_prune_feasible_subsets():
    point = Interval([[-.001, -.001, -.1]], [[.001, .001, .1]])
    parameters = Interval.point(np.zeros(6))
    hypothesis = AssociationHypothesis('crossing', point, (PoseDomain(parameters),))
    k = nominal_intrinsics()
    problem = PoseEnclosureProblem(Interval.point([[k[2], k[3]]]), Interval.point(k), (hypothesis,), 'synthetic')
    assert possible_pose_boxes(problem, [0], ['identity'], parameters.lo[None], parameters.hi[None])[0]
    fixed_point = Interval.point([[0., 0., -2.]])
    hypothesis = AssociationHypothesis('contact', fixed_point, (PoseDomain(parameters),))
    problem = replace(problem, hypotheses=(hypothesis,))
    assert possible_pose_boxes(problem, [0], ['identity'], parameters.lo[None], parameters.hi[None])[0]


@pytest.mark.parametrize('bad', [True, 0, -1, 1.5])
def test_invalid_budgets_are_rejected(bad):
    with pytest.raises(ValueError):
        EnclosureSettings(max_boxes=bad)


def test_missing_malformed_domains_calibration_and_unsupported_arithmetic_stay_unavailable():
    problem = make_problem()
    with pytest.raises(ValueError):
        replace(problem, hypotheses=())
    with pytest.raises(ValueError):
        replace(problem, hypotheses=(problem.hypotheses[0], problem.hypotheses[0]))
    with pytest.raises(ValueError):
        replace(problem, intrinsics=Interval([0., 1., 0., 0.], [1., 2., 1., 1.]))
    with pytest.raises(ValueError):
        PoseDomain(Interval.point([0.] * 5))
    invalid = solve_pose_enclosure(None)
    assert invalid.enclosure_status == 'invalid' and invalid.translation_bound_m is None
    huge = AssociationHypothesis('overflow', Interval.point([[1e308, 1e308, 1e308]]),
                                 (PoseDomain(Interval.point([0., 0., 0., 1e308, 1e308, 1e308])),))
    result = solve_pose_enclosure(PoseEnclosureProblem(Interval.point([[0., 0.]]), Interval.point([1., 1., 0., 0.]),
                                                      (huge,), 'synthetic'))
    assert result.enclosure_status == 'numerical_failure'
    assert result.conditional_translation_radius_m is result.translation_bound_m is None
    json.dumps(result.snapshot(), allow_nan=False)


@pytest.fixture(scope='module')
def enclosure_cases():
    report = dict(kind='synthetic_conditional_global_pose_enclosure', criteria_revision='c57edc2',
                  physical_trials=0, new_renders=0, artifact_complete=False, cases={})
    path = os.environ.get('ARGUS_POSE_ENCLOSURE_ARTIFACTS')
    folder = Path(path) if path else None
    if folder:
        folder.mkdir(parents=True, exist_ok=False)
    results = {}

    def record(name, problem, settings=EnclosureSettings(), translation=None, gibbs=None):
        result = solve_pose_enclosure(problem, settings)
        results[name] = (problem, result, translation, gibbs)
        report['cases'][name] = dict(result=result.snapshot(), settings=dict(
            max_boxes=settings.max_boxes, batch_size=settings.batch_size, terminal_widths=settings.terminal_widths),
            scoring_translation_m=translation, scoring_gibbs=gibbs,
            scoring_witness_enclosed=None if translation is None else witness_in_outer(result, translation, gibbs),
            inputs=dict(world_frame_id=problem.world_frame_id, pixel_lower=problem.pixels.lo.tolist(),
                        pixel_upper=problem.pixels.hi.tolist(), intrinsic_lower=problem.intrinsics.lo.tolist(),
                        intrinsic_upper=problem.intrinsics.hi.tolist(),
                        hypotheses=[dict(hypothesis_id=h.hypothesis_id, point_lower=h.points.lo.tolist(), point_upper=h.points.hi.tolist(),
                                         domains=[dict(chart=d.chart, lower=d.parameters.lo.tolist(), upper=d.parameters.hi.tolist())
                                                  for d in h.domains]) for h in problem.hypotheses]))
        if folder:
            (folder/'pose-enclosure-report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
            print(f'{name}: {result.enclosure_status}; {result.evaluated_boxes} boxes; {result.elapsed_wall_s:.3f} s', flush=True)

    scoring = [
        ('positive-origin', (0., 0., 0.), (0., 0., 0.)),
        ('reserved-a', (.0003, -.0002, .0001), (.00003, -.00002, .00001)),
        ('reserved-b', (-.0004, .00015, -.0001), (-.00004, .000025, -.000015)),
    ]
    for name, translation, gibbs in scoring:
        problem = make_problem(translation, gibbs)
        record(name, problem, translation=translation, gibbs=gibbs)
    origin_problem = results['positive-origin'][0]
    nominal = make_problem(pixel_error=.10)
    record('nominal-point1-pixels', nominal)
    shifted_points = origin_problem.hypotheses[0].points + np.array([6., 0., 0.])
    shifted = AssociationHypothesis('other-room', shifted_points, domains(offset=6.))
    repeated_rooms = replace(origin_problem, hypotheses=(*origin_problem.hypotheses, shifted))
    record('repeated-rooms', repeated_rooms)
    # Separately frozen after recording the initial 200k-box completion failure.
    # Preserve that default case above; this is a supplemental diagnostic only.
    record('repeated-rooms-extended-budget', repeated_rooms, EnclosureSettings(max_boxes=400_000))
    k = nominal_intrinsics()
    weak_domain = PoseDomain(Interval([0., 0., -.01, 0., 0., -.0025], [0., 0., .01, 0., 0., .0025]))
    weak_hypothesis = AssociationHypothesis('weak', Interval.point([[0., 0., -2.]] * 4), (weak_domain,))
    weak = PoseEnclosureProblem(around([[k[2], k[3]]] * 4, .005), around(k, .0001), (weak_hypothesis,), 'synthetic')
    record('weak-repeated-points', weak)
    broad = replace(origin_problem, hypotheses=(replace(origin_problem.hypotheses[0], domains=domains(all_rotations=True)),))
    record('all-rotation-budget', broad, EnclosureSettings(max_boxes=16))
    impossible = replace(origin_problem, pixels=around(origin_problem.pixels.lo + 10000., .005))
    record('impossible-pixels', impossible)
    behind = replace(origin_problem, hypotheses=(AssociationHypothesis('behind', Interval.point([[0., 0., 2.]] * 16),
                    (PoseDomain(around(np.zeros(6), np.array([.01] * 3 + [.0025] * 3))),)),))
    record('behind-camera', behind)
    report['artifact_complete'] = True
    if folder:
        (folder/'pose-enclosure-report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
    return results


def test_frozen_positive_and_reserved_cases_finish_with_useful_conditional_enclosures(enclosure_cases):
    for name in ('positive-origin', 'reserved-a', 'reserved-b'):
        problem, result, translation, gibbs = enclosure_cases[name]
        assert result.enclosure_status == 'bounded', result.snapshot()
        assert result.search_complete
        assert witness_in_outer(result, translation, gibbs)
        assert result.conditional_translation_radius_m <= .002
        assert result.conditional_attitude_radius_rad <= .0005
        assert result.metric_status == 'unavailable' and result.translation_bound_m is None
        assert result.snapshot()['remaining_charts'] == ['identity']


def test_ambiguity_budget_inconsistency_and_counts_never_hide_remaining_poses(enclosure_cases):
    rooms = enclosure_cases['repeated-rooms'][1]
    assert rooms.enclosure_status == 'budget_exhausted' and rooms.frontier_boxes > 0
    assert not rooms.search_complete
    extended = enclosure_cases['repeated-rooms-extended-budget'][1]
    assert extended.enclosure_status == 'too_wide' and extended.search_complete, extended.snapshot()
    for result in (rooms, extended):
        assert result.snapshot()['remaining_hypotheses'] == ['other-room', 'survey-A']
        assert result.conditional_translation_radius_m >= 3.
        assert witness_in_outer(result, (0., 0., 0.), (0., 0., 0.))
        assert witness_in_outer(result, (6., 0., 0.), (0., 0., 0.), hypothesis='other-room')
    weak = enclosure_cases['weak-repeated-points'][1]
    assert weak.enclosure_status in ('too_wide', 'budget_exhausted')
    for sign in (-1., 1.):
        assert witness_in_outer(weak, (0., 0., sign * .01), (0., 0., sign * .0025), hypothesis='weak')
    broad = enclosure_cases['all-rotation-budget'][1]
    assert broad.enclosure_status == 'budget_exhausted' and broad.frontier_boxes > 0
    assert not broad.search_complete and broad.translation_bound_m is None
    assert witness_in_outer(broad, (0., 0., 0.), (0., 0., 0.))
    for name in ('impossible-pixels', 'behind-camera'):
        result = enclosure_cases[name][1]
        assert result.enclosure_status == 'inconsistent'
        assert result.conditional_translation_radius_m is result.conditional_attitude_radius_rad is None
    for problem, result, _, _ in enclosure_cases.values():
        roots = sum(len(h.domains) for h in problem.hypotheses)
        assert roots + 2 * result.split_boxes == result.evaluated_boxes + result.frontier_boxes
        assert result.evaluated_boxes == result.rejected_boxes + result.split_boxes + result.retained_boxes
        assert len(result.outer_boxes) == result.retained_boxes + result.frontier_boxes
        json.dumps(result.snapshot(), allow_nan=False)


def test_conditional_success_cannot_authorize_map_or_erase_rank_history(enclosure_cases):
    from src.exploration.pose_uncertainty import PoseMapUncertainty
    from src.slam.pose_support import PoseChainSupport
    result = enclosure_cases['positive-origin'][1]
    with pytest.raises(ValueError):
        replace(result, translation_bound_m=0.)
    gate = PoseMapUncertainty()
    assert gate.check(result.snapshot(), now=0., max_age=.15, pose=np.eye(4), points=np.zeros((1, 3)),
                      camera_offset=.4, budget=.05, body_xy=np.zeros(2)) == 'pose_uncertainty_unavailable'
    support = PoseChainSupport()
    support.update(0., accepted=True, rank=0, seeded=True)
    support.update(.1, accepted=True, rank=5)
    support.update(.2, accepted=True, rank=6)
    assert not support.supported and gate.navigation is None
