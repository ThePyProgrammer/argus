"""Outward binary64 elementary intervals for conditional enclosure experiments.

No BLAS or transcendental function supplies a pruning bound. Soundness assumes
the platform's elementary binary64 operations and nextafter behave as specified;
tests are not independent formal verification of that arithmetic/platform.
"""
from dataclasses import dataclass

import numpy as np


class IntervalArithmeticError(ArithmeticError):
    pass


def _input(value):
    if not isinstance(value, np.ndarray) and any(isinstance(item, (bool, np.bool_))
                                               for item in np.asarray(value, dtype=object).flat):
        raise ValueError('Boolean interval endpoint')
    raw = np.asarray(value)
    if raw.dtype.kind not in 'fiu':
        raise ValueError('Interval endpoints must be real binary numeric values, not booleans')
    if raw.dtype.kind == 'f' and raw.dtype.itemsize > 8:
        raise ValueError('Endpoint conversion must not narrow a wider float')
    converted = np.array(raw, dtype=np.float64, copy=True)
    if raw.dtype.kind in 'iu' and not np.array_equal(raw.astype(object), converted.astype(object)):
        raise ValueError('Integer endpoint is not exactly representable in binary64')
    if not np.isfinite(converted).all():
        raise ValueError('Interval endpoints must be finite')
    return converted


def down(value):
    with np.errstate(under='ignore', over='ignore', invalid='ignore'):
        return np.nextafter(value, -np.inf)


def up(value):
    with np.errstate(under='ignore', over='ignore', invalid='ignore'):
        return np.nextafter(value, np.inf)


@dataclass(frozen=True, eq=False)
class Interval:
    lo: np.ndarray
    hi: np.ndarray

    def __post_init__(self):
        lo, hi = np.broadcast_arrays(_input(self.lo), _input(self.hi))
        if (lo > hi).any():
            raise ValueError('Reversed interval')
        lo, hi = lo.copy(), hi.copy()
        lo.setflags(write=False)
        hi.setflags(write=False)
        object.__setattr__(self, 'lo', lo)
        object.__setattr__(self, 'hi', hi)

    @classmethod
    def _computed(cls, lo, hi):
        lo, hi = np.broadcast_arrays(np.asarray(lo, dtype=np.float64), np.asarray(hi, dtype=np.float64))
        if not np.isfinite(lo).all() or not np.isfinite(hi).all() or (lo > hi).any():
            raise IntervalArithmeticError('Nonfinite or invalid interval arithmetic')
        result = object.__new__(cls)
        lo.setflags(write=False)
        hi.setflags(write=False)
        object.__setattr__(result, 'lo', lo)
        object.__setattr__(result, 'hi', hi)
        return result

    @classmethod
    def point(cls, value):
        return cls(value, value)

    def __getitem__(self, index):
        return self._computed(self.lo[index], self.hi[index])

    def __neg__(self):
        return self._computed(-self.hi, -self.lo)

    def __add__(self, other):
        other = other if isinstance(other, Interval) else Interval.point(other)
        with np.errstate(over='ignore', invalid='ignore'):
            return self._computed(down(self.lo + other.lo), up(self.hi + other.hi))

    __radd__ = __add__

    def __sub__(self, other):
        return self + (-other if isinstance(other, Interval) else -Interval.point(other))

    def __rsub__(self, other):
        return Interval.point(other) - self

    def __mul__(self, other):
        other = other if isinstance(other, Interval) else Interval.point(other)
        with np.errstate(over='ignore', under='ignore', invalid='ignore'):
            products = (self.lo * other.lo, self.lo * other.hi,
                        self.hi * other.lo, self.hi * other.hi)
            low = np.minimum(np.minimum(products[0], products[1]), np.minimum(products[2], products[3]))
            high = np.maximum(np.maximum(products[0], products[1]), np.maximum(products[2], products[3]))
            return self._computed(down(low), up(high))

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = other if isinstance(other, Interval) else Interval.point(other)
        if ((other.lo <= 0) & (other.hi >= 0)).any():
            raise IntervalArithmeticError('Division interval contains zero')
        with np.errstate(over='ignore', under='ignore', divide='ignore', invalid='ignore'):
            reciprocal = self._computed(down(1. / other.hi), up(1. / other.lo))
        return self * reciprocal

    def square(self):
        with np.errstate(over='ignore', under='ignore', invalid='ignore'):
            first, second = self.lo * self.lo, self.hi * self.hi
            low = np.maximum(0., down(np.minimum(first, second)))
            low = np.where((self.lo <= 0) & (self.hi >= 0), 0., low)
            return self._computed(low, up(np.maximum(first, second)))


def interval_midpoint(interval):
    """A finite point inside every interval, including subnormal point boxes.

    Halving both endpoints avoids overflow, but each half can underflow. Clamp
    that rounded result so mean-value paths stay in the differentiated box.
    """
    return np.clip(interval.lo / 2. + interval.hi / 2., interval.lo, interval.hi)


def norm_upper(interval):
    """Euclidean upper radius over the last axis, with outward accumulation."""
    squares = interval.square()
    total = Interval.point(np.zeros(squares.hi.shape[:-1]))
    for axis in range(squares.hi.shape[-1]):
        total = total + squares[..., axis]
    with np.errstate(over='ignore', under='ignore', invalid='ignore'):
        result = up(np.sqrt(total.hi))
    if not np.isfinite(result).all():
        raise IntervalArithmeticError('Nonfinite norm bound')
    return result
