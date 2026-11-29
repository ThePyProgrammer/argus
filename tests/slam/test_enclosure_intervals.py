"""Exact rational references for outward elementary binary64 intervals."""
from fractions import Fraction
import itertools

import numpy as np
import pytest

from src.slam.enclosure_intervals import Interval, IntervalArithmeticError, norm_upper


def exact(value):
    return Fraction(float(value))


@pytest.mark.parametrize('bounds_a,bounds_b', [
    ((-3., 2.), (-.7, 4.)), ((.1, .3), (.2, .4)), ((-4., -2.), (-3., -1.)),
    ((1e-300, 2e-300), (.25, .75)), ((1e100, 2e100), (-1e-100, 1e-100)),
])
def test_elementary_results_enclose_exact_fraction_extremes(bounds_a, bounds_b):
    a, b = Interval(*bounds_a), Interval(*bounds_b)
    for result, operation in ((a + b, lambda x, y: x + y), (a - b, lambda x, y: x - y),
                              (a * b, lambda x, y: x * y)):
        for x, y in itertools.product(bounds_a, bounds_b):
            target = operation(exact(x), exact(y))
            assert exact(result.lo) <= target <= exact(result.hi)
    if not bounds_b[0] <= 0 <= bounds_b[1]:
        result = a / b
        for x, y in itertools.product(bounds_a, bounds_b):
            assert exact(result.lo) <= exact(x) / exact(y) <= exact(result.hi)


def test_square_cancellation_subnormal_and_contact_are_outward():
    squared = Interval(-.2, .1).square()
    assert float(squared.lo) == 0.
    assert exact(squared.hi) >= exact(-.2) ** 2
    cancelled = Interval.point(.3) - Interval.point(.3)
    assert float(cancelled.lo) <= 0 <= float(cancelled.hi)
    smallest = np.nextafter(0., 1.)
    product = Interval.point(smallest) * .5
    assert exact(product.lo) <= exact(smallest) / 2 <= exact(product.hi)
    result = Interval.point([3., 4.])
    assert float(norm_upper(result)) >= 5.
    # Identical closed endpoints are never made disjoint by an arbitrary epsilon.
    first, second = Interval(0., 1.), Interval(1., 2.)
    assert not (first.hi < second.lo or first.lo > second.hi)


@pytest.mark.parametrize('lo,hi', [(True, 1.), ([True, 0.], [1., 1.]),
    (float('nan'), 1.), (0., float('inf')), (2., 1.), (2**53 + 1, 2**53 + 2)])
def test_invalid_or_inexact_integer_inputs_are_rejected(lo, hi):
    with pytest.raises(ValueError):
        Interval(lo, hi)


def test_unsupported_arithmetic_refuses_instead_of_returning_unsafe_bounds():
    with pytest.raises(IntervalArithmeticError):
        Interval(1., 2.) / Interval(-1., 1.)
    with pytest.raises(IntervalArithmeticError):
        Interval.point(np.finfo(float).max) * 2.
    original = np.array([0., 1.])
    interval = Interval(original, original)
    original[0] = 9.
    assert interval.lo[0] == 0.
    assert not interval.lo.flags.writeable and not interval.hi.flags.writeable
