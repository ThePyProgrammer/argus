"""Trace the reference cubic coefficient construction into scalar interval ops.

The tape contains only input, constant, outward add, exact negation and outward
multiply. It shares the reference polynomial expression, not a fitted model.
"""
from functools import lru_cache
from types import SimpleNamespace

import numpy as np

from src.slam.enclosure_intervals import Interval
from src.slam.pose_polynomial import _projection_polynomials


class _Scalar(Interval):
    def __init__(self, graph, index):
        object.__setattr__(self, 'graph', graph)
        object.__setattr__(self, 'index', index)

    def __add__(self, other):
        return self.graph.operation(2, self, other)

    __radd__ = __add__

    def __neg__(self):
        return self.graph.operation(3, self, self)

    def __sub__(self, other):
        return self + -self.graph.scalar(other)

    def __rsub__(self, other):
        return self.graph.scalar(other) - self

    def __mul__(self, other):
        return self.graph.operation(4, self, other)

    __rmul__ = __mul__


class _Graph:
    def __init__(self):
        self.nodes = []
        self.cache = {}

    def node(self, opcode, left=0, right=0, low=0., high=0.):
        key = (opcode, left, right, np.float64(low).tobytes(), np.float64(high).tobytes())
        if key not in self.cache:
            self.cache[key] = len(self.nodes)
            self.nodes.append((opcode, left, right, low, high))
        return _Scalar(self, self.cache[key])

    def scalar(self, value):
        if isinstance(value, _Scalar):
            if value.graph is not self:
                raise ValueError('Mixed arithmetic tapes')
            return value
        interval = value if isinstance(value, Interval) else Interval.point(value)
        if interval.lo.shape != ():
            raise ValueError('Scalar coefficient trace required')
        return self.node(1, low=float(interval.lo), high=float(interval.hi))

    def operation(self, opcode, left, right):
        return self.node(opcode, self.scalar(left).index, self.scalar(right).index)

    def input(self, index):
        return self.node(0, index)


class _Points:
    def __init__(self, graph, offset):
        self.graph, self.offset = graph, offset

    def __getitem__(self, key):
        return self.graph.input(self.offset + key[1])


@lru_cache(maxsize=4)
def coefficient_tape(chart):
    graph = _Graph()
    hypothesis = SimpleNamespace(points=_Points(graph, 0))
    problem = SimpleNamespace(intrinsics=[graph.input(i) for i in range(3, 7)], pixels=_Points(graph, 7))
    center = [graph.input(i) for i in range(9, 15)]
    horizontal, vertical, depth = _projection_polynomials(problem, hypothesis, center, chart)
    keys = sorted(set(horizontal.terms) | set(vertical.terms))
    outputs = np.array([[graph.scalar(p.terms.get(key, 0.)).index for key in keys]
                        for p in (horizontal, vertical, depth)], dtype=np.int64)
    nodes = graph.nodes
    arrays = (np.array([r[0] for r in nodes], dtype=np.int64),
              np.array([r[1] for r in nodes], dtype=np.int64),
              np.array([r[2] for r in nodes], dtype=np.int64),
              np.array([r[3] for r in nodes]), np.array([r[4] for r in nodes]),
              outputs, np.array(keys, dtype=np.int64))
    for value in arrays:
        value.setflags(write=False)
    return arrays
