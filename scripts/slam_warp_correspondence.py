"""Warp nearest-neighbour candidate scoped to issue #23's offline replay."""

from __future__ import annotations

import numpy as np
from scipy.spatial import cKDTree
import warp as wp


@wp.kernel(enable_backward=False)
def bounded_nearest(
    grid: wp.uint64,
    reference: wp.array(dtype=wp.vec3d),
    points: wp.array(dtype=wp.vec3d),
    cutoff_squared: wp.float64,
    grid_radius: wp.float64,
    tie_tolerance: wp.float64,
    indices: wp.array(dtype=wp.int32),
):
    i = wp.tid()
    point = points[i]
    nearest = wp.int32(-1)
    best = grid_radius * grid_radius
    second = best
    query = wp.hash_grid_query(grid, point, grid_radius)
    for j in query:
        distance = wp.length_sq(reference[j] - point)
        if distance < best:
            second = best
            best = distance
            nearest = j
        elif distance < second:
            second = distance
    if nearest >= 0:
        # Resolve ambiguous assignments with scipy's original tree, including
        # its tie order and the exact strict correspondence mask.
        if wp.abs(best - cutoff_squared) <= tie_tolerance or (
            best < cutoff_squared and second - best <= tie_tolerance
        ):
            nearest = -2
        elif best >= cutoff_squared:
            nearest = -1
    indices[i] = nearest


class WarpCorrespondence:
    """The offline solver uses only one nearest index inside a known radius."""

    def __init__(self, points, cutoff, device, telemetry):
        self.reference = np.ascontiguousarray(points, dtype=np.float64)
        self.cutoff = cutoff
        self.device = device
        self.telemetry = telemetry
        self.radius = cutoff * 1.05
        self.tie_tolerance = 256 * np.finfo(np.float64).eps
        self.tree = None
        self.data = wp.array(self.reference, dtype=wp.vec3d, device=device)
        self.grid = wp.HashGrid(64, 64, 64, dtype=wp.float64, device=device)
        self.grid.build(self.data, self.radius)

    def query(self, points):
        points = np.ascontiguousarray(points, dtype=np.float64)
        device_points = wp.array(points, dtype=wp.vec3d, device=self.device)
        found = wp.empty(len(points), dtype=wp.int32, device=self.device)
        wp.launch(bounded_nearest, dim=len(points), inputs=[self.grid.id, self.data, device_points,
            self.cutoff ** 2, self.radius, self.tie_tolerance, found], device=self.device)
        indices = found.numpy().astype(np.intp)
        valid = indices >= 0
        differences = points[valid] - self.reference[indices[valid]]
        distances = np.full(len(points), np.inf, dtype=np.float64)
        distances[valid] = np.sqrt(np.einsum("ij,ij->i", differences, differences))

        # np.sqrt above is host float64. Guard the boundary again after
        # conversion, so even an arithmetic difference cannot flip admission.
        ambiguous = indices == -2
        ambiguous[valid] |= np.abs(distances[valid] - self.cutoff) <= self.tie_tolerance
        if ambiguous.any():
            if self.tree is None:
                self.tree = cKDTree(self.reference)
            distances[ambiguous], indices[ambiguous] = self.tree.query(points[ambiguous])
            self.telemetry["cpu_ambiguous_queries"] += int(ambiguous.sum())
        indices[indices < 0] = len(self.reference)
        self.telemetry["queried_points"] += len(points)
        return distances, indices
