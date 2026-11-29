"""Independent constructed truths score conditional math; none enters runtime."""
import json
import math

import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from scripts.independent_evidence_analysis import (
    analyze, attitude_enclosure, capture_age_with_clock_error, disjoint_balls,
    feasibility_budget, point_enclosure, translation_enclosure,
)


def test_reference_triangle_encloses_actual_unchanged_estimate_in_3d():
    reference = np.array([1., -2., 3.])
    estimate = reference + [.002, -.003, .004]
    for direction in np.vstack((np.eye(3), -np.eye(3))):
        truth = reference + .002 * direction
        assert np.linalg.norm(estimate - truth) <= translation_enclosure(estimate, reference, .002) + 1e-12
    # The radius cannot disappear when the estimate exactly agrees with a biased reference.
    assert translation_enclosure(reference, reference, .002) == .002
    with pytest.raises(ValueError):
        translation_enclosure([0., 0.], reference, .002)


@pytest.mark.parametrize('angle', [0., .0005, .5, math.pi - 1e-8, math.pi])
def test_attitude_triangle_encloses_truth_with_wrapping_and_noncommuting_axes(angle):
    reference = Rotation.from_rotvec([.2, -.1, .3])
    estimate = reference * Rotation.from_rotvec([0., angle, 0.])
    for axis in np.vstack((np.eye(3), -np.eye(3))):
        truth = reference * Rotation.from_rotvec(.0005 * axis)
        actual = (truth.inv() * estimate).magnitude()
        bound = attitude_enclosure(estimate.as_matrix(), reference.as_matrix(), .0005)
        assert actual <= bound + 1e-12
        assert bound <= math.pi
    with pytest.raises(ValueError):
        attitude_enclosure(np.diag([1., 1., -1.]), np.eye(3), .001)


@pytest.mark.parametrize('z', [.2, 3.5])
def test_point_formula_encloses_bias_and_ray_error_together(z):
    ray = np.array([.6, .8, 1.]) * (1.4 / np.sqrt(2.))
    for sign in (-1., 1.):
        for axis in np.vstack((np.eye(3), -np.eye(3))):
            actual = (z + sign * .001) * (ray + .0002 * axis)
            error = np.linalg.norm(actual - z * ray)
            assert error <= point_enclosure(z, 1.4, .001, .0002) + 1e-12


def test_touching_closed_evidence_sets_cannot_select_a_world():
    assert not disjoint_balls(.004, .002, .002)
    assert not disjoint_balls(.003999999999, .002, .002)
    assert disjoint_balls(.004000000001, .002, .002)


def test_clock_uncertainty_counts_and_boundary_is_inclusive():
    assert capture_age_with_clock_error(.009, 0., .001) == pytest.approx(.010)
    assert capture_age_with_clock_error(.009000001, 0., .001) > .010
    with pytest.raises(ValueError):
        capture_age_with_clock_error(.001, .001, .001)


@pytest.mark.parametrize('bad', [None, True, -.001, float('nan'), float('inf')])
def test_malformed_assumed_bounds_are_rejected(bad):
    operations = [lambda: translation_enclosure(np.zeros(3), np.zeros(3), bad),
                  lambda: attitude_enclosure(np.eye(3), np.eye(3), bad),
                  lambda: point_enclosure(1., 1., bad, 0.),
                  lambda: disjoint_balls(1., bad, 0.),
                  lambda: capture_age_with_clock_error(1., 0., bad)]
    for operation in operations:
        with pytest.raises(ValueError):
            operation()


def test_shared_bias_does_not_shrink_with_repeated_references():
    truth, biased_reference = np.zeros(3), np.array([.1, 0., 0.])
    estimates = np.tile(biased_reference, (100, 1))
    actual = np.linalg.norm(estimates.mean(axis=0) - truth)
    # A source claiming 2 mm while sharing 100 mm bias violates the premise;
    # agreement between the two estimates cannot validate that source.
    claimed = translation_enclosure(estimates.mean(axis=0), biased_reference, .002)
    assert actual > claimed
    # An honest 100 mm source enclosure covers the shared bias without averaging.
    honest = translation_enclosure(estimates.mean(axis=0), biased_reference, .1)
    assert actual <= honest + 1e-12
    assert sum([.001] * 100) == pytest.approx(.1)


def test_budget_has_room_but_is_not_an_operational_certificate():
    result = feasibility_budget()
    assert result['point_measurement_m'] == pytest.approx(.0021002)
    assert result['combined_one_scan_m'] <= .025
    assert result['comparison_slack_m'] >= .025
    assert result['body_heading_rad'] == pytest.approx(.0017)
    assert 'old maps' in result['exclusions']


def test_all_thirteen_mechanisms_have_conditional_witness_but_no_actual_evidence():
    report = analyze()
    assert report['conditional_distinctions'] == 13
    assert report['production_unavailable'] == 13
    assert report['physical_trials'] == 0
    assert report['physical_exceedances'] is report['operational_bounds'] is None
    assert not report['certified_runtime_evidence']
    for row in report['cases']:
        assert row['actual_evidence_source'] == 'not_available'
        assert row['production_bounds'] == [None, None, None]
    wall = next(row for row in report['cases'] if row['name'] == 'weak_wall_geometry')
    assert wall['production_history_lost']
    json.dumps(report, allow_nan=False)
