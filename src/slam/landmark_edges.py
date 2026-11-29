"""Experimental marker edge refinement under an unverified image model.

The area-integral crossing identity requires a suitable black/white straight
edge response. Quality checks below do not establish that model, an error bound,
camera calibration or capture identity. No simulator/survey/pose input is used.
"""
from dataclasses import dataclass, field
import math

import numpy as np


@dataclass(frozen=True)
class EdgeRefinement:
    corners: np.ndarray | None
    reason: str
    diagnostics: dict = field(default_factory=dict)


def _bilinear(gray, coordinates):
    x, y = coordinates[..., 0], coordinates[..., 1]
    if ((x < 0).any() or (y < 0).any()
            or (x > gray.shape[1] - 1).any() or (y > gray.shape[0] - 1).any()):
        raise ValueError('clipped_edge_profiles')
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    x1, y1 = np.minimum(x0 + 1, gray.shape[1] - 1), np.minimum(y0 + 1, gray.shape[0] - 1)
    wx, wy = x - x0, y - y0
    return ((1 - wx) * (1 - wy) * gray[y0, x0]
            + wx * (1 - wy) * gray[y0, x1]
            + (1 - wx) * wy * gray[y1, x0] + wx * wy * gray[y1, x1])


def _normal_and_spread(centered, line_fit):
    """TLS normal and largest singular value; analytic option is 2D only."""
    if line_fit == 'svd':
        _, singular, axes = np.linalg.svd(centered, full_matrices=False)
        return axes[-1], float(singular[0])
    if line_fit != 'analytic':
        raise ValueError('invalid_line_fit_method')
    x, y = centered[:, 0], centered[:, 1]
    xx, xy, yy = float(x @ x), float(x @ y), float(y @ y)
    direction = .5 * math.atan2(2 * xy, xx - yy)
    normal = np.array([-math.sin(direction), math.cos(direction)])
    spread = math.sqrt(max(0., .5 * (xx + yy + math.hypot(xx - yy, 2 * xy))))
    return normal, spread


def refine_marker_edges(gray, corners, *, line_fit='svd'):
    """Fit four outer-edge lines, then intersect them; refuse unsupported input.

    The frozen domain/checks are recorded under D14-4 in the independent-evidence
    design note. Failure never falls back to seed corners or skips a marker.
    Returned corners are empirical estimates, not accuracy certificates.
    """
    edges = []
    try:
        if not isinstance(line_fit, str) or line_fit not in ('svd', 'analytic'):
            raise ValueError('invalid_line_fit_method')
        if not isinstance(gray, np.ndarray) or gray.dtype != np.uint8 or gray.ndim != 2:
            raise ValueError('invalid_grayscale_image')
        corners = np.asarray(corners, dtype=np.float64)
        if (corners.shape != (4, 2) or not np.isfinite(corners).all()
                or (corners < 0).any() or (corners[:, 0] >= gray.shape[1]).any()
                or (corners[:, 1] >= gray.shape[0]).any()):
            raise ValueError('invalid_seed_corners')
        vectors = np.roll(corners, -1, axis=0) - corners
        lengths = np.linalg.norm(vectors, axis=1)
        if (lengths < 20.).any():
            raise ValueError('short_or_degenerate_edge')
        crosses = (vectors[:, 0] * np.roll(vectors, -1, axis=0)[:, 1]
                   - vectors[:, 1] * np.roll(vectors, -1, axis=0)[:, 0])
        if not ((crosses > 0).all() or (crosses < 0).all()):
            raise ValueError('nonconvex_seed_corners')
        center = corners.mean(axis=0)
        offsets = np.arange(-3.5, 3.5 + .125, .25)
        lines = []
        for index, (vector, length) in enumerate(zip(vectors, lengths)):
            count = min(192, max(16, int(np.ceil(.6 * length))))
            fractions = np.linspace(.2, .8, count)
            seeds = corners[index] + fractions[:, None] * vector
            normal = np.array([-vector[1], vector[0]]) / length
            if np.dot(normal, center - seeds.mean(axis=0)) > 0:
                normal = -normal
            coordinates = seeds[:, None, :] + offsets[None, :, None] * normal
            profiles = _bilinear(gray, coordinates)
            black, white = profiles[:, 0], profiles[:, -1]
            contrast = white - black
            negative = np.maximum(-np.diff(profiles, axis=1), 0.).sum(axis=1)
            valid = ((black < 80.) & (white > 175.) & (contrast >= 80.)
                     & (negative <= .1 * contrast))
            detail = dict(edge=index, profile_count=count, valid_profile_count=int(valid.sum()))
            edges.append(detail)
            if valid.sum() < 12 or valid.mean() < .8:
                raise ValueError('unsupported_edge_profiles')
            normalized = np.clip((profiles[valid] - black[valid, None]) / contrast[valid, None], 0., 1.)
            integral = .25 * ((normalized[:, :-1] + normalized[:, 1:]) * .5).sum(axis=1)
            crossing_offsets = 3.5 - integral
            crossings = seeds[valid] + crossing_offsets[:, None] * normal
            centroid = crossings.mean(axis=0)
            fitted_normal, spread = _normal_and_spread(crossings - centroid, line_fit)
            if spread <= 1e-8:
                raise ValueError('degenerate_edge_support')
            if np.dot(fitted_normal, normal) < 0:
                fitted_normal = -fitted_normal
            intercept = float(np.dot(fitted_normal, centroid))
            residual = float(np.abs(crossings @ fitted_normal - intercept).max())
            detail.update(max_support_residual_px=residual,
                          line=[float(fitted_normal[0]), float(fitted_normal[1]), intercept])
            if residual > .35:
                raise ValueError('inconsistent_edge_line')
            lines.append((fitted_normal, intercept))
        refined = []
        for index in range(4):
            previous, current = lines[index - 1], lines[index]
            matrix = np.array([previous[0], current[0]])
            if abs(np.linalg.det(matrix)) < .1:
                raise ValueError('near_parallel_edge_lines')
            refined.append(np.linalg.solve(matrix, [previous[1], current[1]]))
        refined = np.asarray(refined)
        movement = np.linalg.norm(refined - corners, axis=1)
        if not np.isfinite(refined).all() or movement.max() > 1.:
            raise ValueError('excess_corner_movement')
        return EdgeRefinement(refined, 'empirical_edge_intersections_only',
                              dict(edges=edges, corner_movement_px=movement.tolist(),
                                   image_formation_provenance='not_available', accuracy_bound_px=None))
    except (ValueError, TypeError, np.linalg.LinAlgError) as error:
        return EdgeRefinement(None, str(error), dict(edges=edges, accuracy_bound_px=None))
