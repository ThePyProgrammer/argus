"""Complete interval-coefficient cubic reprojection, centered at a fixed pose.

No Taylor remainder is truncated: the rational quaternion denominator has
already been cleared, making the equations exactly cubic in pose displacement.
"""
import numpy as np

from src.slam.enclosure_intervals import Interval
from src.slam.pose_contraction import stack
from src.slam.pose_enclosure import CHARTS


ZERO = (0,) * 6


class _Polynomial:
    def __init__(self, terms):
        self.terms = terms

    def __add__(self, other):
        other = _poly(other)
        result = dict(self.terms)
        for exponent, value in other.terms.items():
            result[exponent] = result[exponent] + value if exponent in result else value
        return _Polynomial(result)

    __radd__ = __add__

    def __neg__(self):
        return _Polynomial({e: -v for e, v in self.terms.items()})

    def __sub__(self, other):
        return self + -_poly(other)

    def __rsub__(self, other):
        return _poly(other) - self

    def __mul__(self, other):
        other = _poly(other)
        result = {}
        for e, v in self.terms.items():
            for f, w in other.terms.items():
                exponent = tuple(a + b for a, b in zip(e, f))
                value = v * w
                result[exponent] = result[exponent] + value if exponent in result else value
        return _Polynomial(result)

    __rmul__ = __mul__


def _poly(value):
    if isinstance(value, _Polynomial):
        return value
    return _Polynomial({ZERO: value if isinstance(value, Interval) else Interval.point(value)})


def _projection_polynomials(problem, hypothesis, center, chart):
    variables = [_Polynomial({tuple(int(i == axis) for i in range(6)): Interval.point(1.)}) for axis in range(6)]
    x, y, z = [variables[i] + center[i] for i in (3, 4, 5)]
    xx, yy, zz = x * x, y * y, z * z
    a = ((1. + xx - yy - zz, 2. * (x * y - z), 2. * (x * z + y)),
         (2. * (x * y + z), 1. - xx + yy - zz, 2. * (y * z - x)),
         (2. * (x * z - y), 2. * (y * z + x), 1. - xx - yy + zz))
    displacement = [(_poly(hypothesis.points[:, i] - center[i]) - variables[i]) * CHARTS[chart][i]
                    for i in range(3)]
    camera = [sum((a[row][column] * displacement[row] for row in range(3))) * sign
              for column, sign in enumerate((1., -1., -1.))]
    fx, fy, cx, cy = (problem.intrinsics[i] for i in range(4))
    horizontal = camera[0] * fx + camera[2] * (cx - problem.pixels[:, 0])
    vertical = camera[1] * fy + camera[2] * (cy - problem.pixels[:, 1])
    return horizontal, vertical, camera[2]


def centered_projection_polynomial(problem, hypothesis, center, chart):
    horizontal, vertical, _ = _projection_polynomials(problem, hypothesis, center, chart)
    keys = sorted(set(horizontal.terms) | set(vertical.terms))
    columns = []
    n = len(problem.pixels.lo)
    for key in keys:
        pair = []
        for p in (horizontal, vertical):
            value = p.terms.get(key, Interval.point(np.zeros(n)))
            pair.append(Interval._computed(np.broadcast_to(value.lo, (n,)), np.broadcast_to(value.hi, (n,))))
        value = stack(pair, axis=1)
        columns.append(Interval._computed(value.lo.reshape(-1), value.hi.reshape(-1)))
    return keys, stack(columns, axis=1)


def displacement_monomials(keys, delta):
    result = []
    for key in keys:
        value = Interval.point(1.)
        for axis, exponent in enumerate(key):
            if exponent == 2:
                value = value * delta[axis].square()
            else:
                for _ in range(exponent):
                    value = value * delta[axis]
        result.append(value)
    return stack(result)
