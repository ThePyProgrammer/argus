"""Separately frozen D14-11 fixed-coefficient/cover proof refinement."""
from dataclasses import replace
from fractions import Fraction
import json
import os
from pathlib import Path
import time

import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from scripts.prepare_radial_weights import prepare_radial_weights
from src.slam.enclosure_intervals import Interval
from src.slam.pose_enclosure import AssociationHypothesis
from src.slam.pose_contraction import outward_sum
from src.slam.pose_polynomial import centered_projection_polynomial, displacement_monomials
from src.slam.radial_pose import cube_directions, solve_radial_pose
from src.slam.radial_pose_refinement import FixedRadialWeights, solve_refined_radial_pose
from tests.slam.test_pose_enclosure import domains, witness_in_outer
from tests.slam.test_radial_pose import model_for
from tests.slam.test_pose_contraction import exact_equations


pytestmark = pytest.mark.timeout(300)


def test_complete_cubic_coefficients_enclose_independent_exact_quaternion_polynomial():
    model = model_for()
    base = model.centered_problem
    points = (base.hypotheses[0].points.lo / 2. + base.hypotheses[0].points.hi / 2.)
    k = base.intrinsics.lo / 2. + base.intrinsics.hi / 2.
    base = replace(base, intrinsics=Interval.point(k))
    hypothesis = replace(base.hypotheses[0], points=Interval.point(points))
    for chart in ('identity', 'half_turn_x', 'half_turn_y', 'half_turn_z'):
        for center in (np.zeros(6), np.array([.0003, -.0002, .0001, .02, -.03, .01])):
            keys, coefficients = centered_projection_polynomial(base, hypothesis, center, chart)
            assert 1 <= len(keys) <= 40 and max(map(sum, keys)) == 3
            for delta in (np.zeros(6), np.array([.002, -.003, .001, .1, -.2, .3])):
                values = outward_sum(coefficients * displacement_monomials(keys, Interval.point(delta))[None], axis=1)
                parameters = [Fraction(float(c)) + Fraction(float(d)) for c, d in zip(center, delta)]
                exact = exact_equations(points, model.centers.lo, k, parameters, chart)
                for row, target in enumerate(exact):
                    assert Fraction(float(values.lo[row])) <= target <= Fraction(float(values.hi[row]))
            # Also exercise interval coefficients with simultaneous shared
            # survey/intrinsic perturbations, not only point coefficients.
            bounded = model.centered_problem
            keys, coefficients = centered_projection_polynomial(bounded, bounded.hypotheses[0], center, chart)
            delta = np.array([.002, -.003, .001, .1, -.2, .3])
            values = outward_sum(coefficients * displacement_monomials(keys, Interval.point(delta))[None], axis=1)
            parameters = [Fraction(float(c)) + Fraction(float(d)) for c, d in zip(center, delta)]
            for sign in (-1., 1.):
                actual_points = points + sign * .8e-6
                actual_k = k + sign * np.array([.8e-4, -.8e-4, .8e-4, -.8e-4])
                assert ((bounded.hypotheses[0].points.lo <= actual_points) & (actual_points <= bounded.hypotheses[0].points.hi)).all()
                assert ((bounded.intrinsics.lo <= actual_k) & (actual_k <= bounded.intrinsics.hi)).all()
                exact = exact_equations(actual_points, model.centers.lo, actual_k, parameters, chart)
                for row, target in enumerate(exact):
                    assert Fraction(float(values.lo[row])) <= target <= Fraction(float(values.hi[row]))


def test_sharper_cube_face_cover_and_coefficient_packet_validation():
    directions = cube_directions(6)
    assert len(directions) == 866
    vectors = [*np.eye(3), *-np.eye(3), np.array([6., .5, .5]),
               *np.random.default_rng(42).normal(size=(64, 3))]
    for v in vectors:
        d = directions[np.argmax(directions @ v / np.linalg.norm(directions, axis=1))]
        vf, df = [Fraction(float(x)) for x in v], [Fraction(float(x)) for x in d]
        assert sum(a * b for a, b in zip(vf, df)) ** 2 >= Fraction(143, 144) ** 2 * sum(x * x for x in vf) * sum(x * x for x in df)
    with pytest.raises(ValueError):
        FixedRadialWeights(Interval.point(np.zeros((865, 32))))
    with pytest.raises(ValueError):
        FixedRadialWeights(Interval(-np.ones((866, 32)), np.ones((866, 32))))
    with pytest.raises(ValueError):
        FixedRadialWeights(Interval.point(np.zeros((866, 31))))


def test_zero_weights_and_invalid_arithmetic_cannot_manufacture_tight_bounds():
    model = model_for()
    base = solve_radial_pose(model)
    zero = FixedRadialWeights(Interval.point(np.zeros((866, 32))))
    result = solve_refined_radial_pose(model, zero)
    assert result.enclosure.conditional_attitude_radius_rad == base.enclosure.conditional_attitude_radius_rad
    assert result.enclosure.enclosure_status == 'too_wide'
    assert result.directional_refinement['fixed_weights']['numerical_equality_residuals_assumed_zero'] is False
    huge = FixedRadialWeights(Interval.point(np.full((866, 32), np.finfo(float).max)))
    result = solve_refined_radial_pose(model, huge)
    assert result.enclosure.enclosure_status == 'numerical_failure'
    assert result.enclosure.conditional_attitude_radius_rad is None
    assert result.contracted_domains == ()


@pytest.fixture(scope='module')
def refined_cases():
    path = os.environ.get('ARGUS_REFINED_RADIAL_ARTIFACTS')
    folder = Path(path) if path else None
    if folder:
        folder.mkdir(parents=True, exist_ok=False)

    def checkpoint(value):
        if folder:
            (folder/'preparation-progress.json').write_text(json.dumps(value, indent=2, allow_nan=False), encoding='utf-8')
        print('prepared',value['completed_rows'],'/',433,'coefficient rows',flush=True)

    packet, preparation = prepare_radial_weights(model_for(), progress=checkpoint)
    report = dict(kind='D14-11_fixed_weight_proof_refinement', criteria_revision='ff386d3', artifact_complete=False,
                  cache_preparation=preparation, physical_trials=0, new_renders=0, operational_bounds=None, cases={})
    results = {}
    scoring = [
        ('origin', (0., 0., 0.), (0., 0., 0.)),
        ('reserved-a', (.0003, -.0002, .0001), (.00003, -.00002, .00001)),
        ('reserved-b', (-.0004, .00015, -.0001), (-.00004, .000025, -.000015)),
        ('reserved-c', (.0007, .00025, -.0003), (.00006, -.000035, .000025)),
        ('reserved-d', (-.0006, -.00035, .0002), (-.00005, .00004, -.00003)),
        ('reserved-e', (.0002, .0006, -.00025), (-.000025, .000055, .00004)),
        ('reserved-f', (-.0008, .0001, .00035), (.000045, -.00005, -.00002)),
        ('new-reserved-g', (.00045, -.00055, -.00015), (.000035, .00002, -.000055)),
        ('new-reserved-h', (-.00025, .00045, .0005), (-.00006, -.00003, .000035)),
    ]
    for name, t, g in scoring:
        model = model_for(t, g)
        result = solve_refined_radial_pose(model, packet)
        results[name] = (model, result)
        calls, timings = [], []
        for _ in range(3):
            started = time.perf_counter()
            calls.append(solve_refined_radial_pose(model, packet))
            timings.append(time.perf_counter() - started)
        for call in calls:
            assert call.enclosure.conditional_attitude_radius_rad == result.enclosure.conditional_attitude_radius_rad
        report['cases'][name] = dict(result=result.snapshot(), scoring_translation=t, scoring_gibbs=g,
            scoring_witness_enclosed=witness_in_outer(result.enclosure, t, g), full_call_timings_s=timings,
            calls_over_10ms=sum(value > .01 for value in timings),
            inputs=dict(centers=model.centers.lo.tolist(), radius_px=model.radius_px,
                        intrinsic_lower=model.coordinate_problem.intrinsics.lo.tolist(),
                        intrinsic_upper=model.coordinate_problem.intrinsics.hi.tolist()))
        polynomial_result = solve_refined_radial_pose(model, packet, polynomial=True)
        polynomial_timings = []
        for _ in range(3):
            started = time.perf_counter()
            call = solve_refined_radial_pose(model, packet, polynomial=True)
            polynomial_timings.append(time.perf_counter() - started)
            assert call.enclosure.conditional_attitude_radius_rad == polynomial_result.enclosure.conditional_attitude_radius_rad
        report['cases'][name]['polynomial'] = dict(result=polynomial_result.snapshot(),
            scoring_witness_enclosed=witness_in_outer(polynomial_result.enclosure, t, g),
            full_call_timings_s=polynomial_timings, calls_over_10ms=sum(value > .01 for value in polynomial_timings))
        if folder:
            (folder/'refinement-report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
        print(name,result.enclosure.enclosure_status,result.enclosure.conditional_attitude_radius_rad,flush=True)
        print(name,'polynomial',polynomial_result.enclosure.enclosure_status,
              polynomial_result.enclosure.conditional_attitude_radius_rad,flush=True)
    # Coefficients never bypass ambiguity or consumer evidence requirements.
    model = model_for()
    base = model.coordinate_problem
    other = AssociationHypothesis('other-room', base.hypotheses[0].points + [6., 0., 0.], domains(offset=6.))
    rooms = solve_refined_radial_pose(replace(model, coordinate_problem=replace(base, hypotheses=(*base.hypotheses, other))), packet)
    report['rooms_result'] = rooms.snapshot()
    report['artifact_complete'] = True
    if folder:
        (folder/'refinement-report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
    return results, report


def test_fixed_cache_rechecks_every_case_and_preserves_every_scoring_pose(refined_cases):
    results, report = refined_cases
    for name, (_, result) in results.items():
        assert report['cases'][name]['scoring_witness_enclosed'], result.snapshot()
        assert result.enclosure.search_complete
        assert result.enclosure.metric_status == 'unavailable' and result.enclosure.attitude_bound_rad is None
        json.dumps(result.snapshot(), allow_nan=False)
        polynomial = report['cases'][name]['polynomial']
        assert polynomial['scoring_witness_enclosed'], polynomial
        assert polynomial['result']['enclosure_status'] == 'bounded', polynomial
        assert polynomial['result']['conditional_translation_radius_m'] <= .002
        assert polynomial['result']['conditional_attitude_radius_rad'] <= .0005
        assert polynomial['result']['metric_status'] == 'unavailable'
        assert polynomial['result']['radial']['directional_refinement']['fixed_weights']['complete_cubic_enclosure']
        center = np.asarray(polynomial['result']['conditional_center_parameters'])
        t = np.asarray(report['cases'][name]['scoring_translation'])
        g = np.asarray(report['cases'][name]['scoring_gibbs'])
        assert np.linalg.norm(t - center[:3]) <= polynomial['result']['conditional_translation_radius_m'] + 1e-14
        angle = (Rotation.from_quat([*center[3:], 1.]).inv() * Rotation.from_quat([*g, 1.])).magnitude()
        assert angle <= polynomial['result']['conditional_attitude_radius_rad'] + 1e-14
    assert report['rooms_result']['enclosure_status'] == 'too_wide'
    assert report['rooms_result']['remaining_hypotheses'] == ['other-room', 'survey-A']
    assert report['cache_preparation']['optimized_antipodal_rows'] == 433


def test_refined_pose_proof_is_still_not_navigation_evidence(refined_cases):
    from src.exploration.pose_uncertainty import PoseMapUncertainty
    snapshot = refined_cases[1]['cases']['origin']['polynomial']['result']
    assert snapshot['enclosure_status'] == 'bounded' and snapshot['metric_status'] == 'unavailable'
    gate = PoseMapUncertainty()
    assert gate.check(snapshot, now=0., max_age=.15, pose=np.eye(4), points=np.zeros((1, 3)),
                      camera_offset=.4, budget=.05, body_xy=np.zeros(2)) == 'pose_uncertainty_unavailable'
