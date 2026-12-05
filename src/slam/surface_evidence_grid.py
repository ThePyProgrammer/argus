"""Categorical cover of original sensing-surface observations, not free space.

Closed XY boxes outer-cover each original sample's uncertainty neighbourhood.
Per-observation masks preserve provenance. No cell is certified occupied/free,
no negative observation deletes history, and no current-world claim is made.
"""
from dataclasses import dataclass, field
import hashlib
import math

import numpy as np

from src.slam.empirical_surface_history import EmpiricalSurfaceMap, SurfaceHistoryUnavailable


UNKNOWN = 0
SURFACE_SUPPORT = 1
VERSION = 'retained_surface_support_grid_v1'
CELL_EVIDENCE_VERSION = 'retained_surface_cell_evidence_v1'
LIMIT_M = 1024.


def _coordinate(value):
    return type(value) in (int, float) and math.isfinite(value) and abs(value) <= LIMIT_M


@dataclass(frozen=True)
class SurfaceGridSpec:
    map_frame_id: str
    origin_xy_m: tuple
    resolution_m: float
    width: int
    height: int
    z_min_m: float
    z_max_m: float

    def __post_init__(self):
        origin = tuple(self.origin_xy_m)
        if (not isinstance(self.map_frame_id, str) or not self.map_frame_id.strip()
                or len(origin) != 2 or not all(_coordinate(v) for v in origin)
                or type(self.resolution_m) not in (int, float)
                or not 2**-10 <= self.resolution_m <= 1
                or any(type(v) is not int or not 1 <= v <= 256 for v in (self.width, self.height))
                or not all(_coordinate(v) for v in (self.z_min_m, self.z_max_m))
                or self.z_min_m >= self.z_max_m
                or any(not _coordinate(v + size*self.resolution_m)
                       for v, size in zip(origin, (self.width, self.height)))):
            raise ValueError('Explicit finite frame/grid/slab within the raster domain required')
        object.__setattr__(self, 'origin_xy_m', origin)

    def snapshot(self):
        return dict(map_frame_id=self.map_frame_id, origin_xy_m=list(self.origin_xy_m),
                    resolution_m=self.resolution_m, width=self.width, height=self.height,
                    z_min_m=self.z_min_m, z_max_m=self.z_max_m, closed_cell_boundaries=True)


@dataclass(frozen=True)
class SurfaceObservationMask:
    entry: object
    _mask_bytes: bytes = field(repr=False)
    sample_count: int
    samples_intersecting_view: int

    def snapshot(self):
        return dict(entry=self.entry.snapshot(), sample_count=self.sample_count,
                    samples_intersecting_view=self.samples_intersecting_view,
                    support_cells=self._mask_bytes.count(1), mask_sha256=hashlib.sha256(self._mask_bytes).hexdigest())


@dataclass(frozen=True)
class RetainedSurfaceGrid:
    spec: SurfaceGridSpec
    map_id: str
    committed_revision: int
    observations: tuple
    _states_bytes: bytes = field(repr=False)

    @property
    def states(self):
        return np.frombuffer(self._states_bytes, dtype=np.uint8).reshape(self.spec.height, self.spec.width)

    def cell(self, row, col):
        if type(row) is not int or type(col) is not int:
            raise ValueError('Integer cell indices required')
        common = dict(map_id=self.map_id, committed_revision=self.committed_revision,
                      map_frame_id=self.spec.map_frame_id,
                      scope='sensing_surface_observations_at_original_capture_times',
                      confirmed_occupied=False, confirmed_free=False, operational_updates_allowed=False)
        if not 0 <= row < self.spec.height or not 0 <= col < self.spec.width:
            return dict(common, state='outside_view', observation_insertion_ids=[])
        offset = row*self.spec.width + col
        return dict(common, state='surface_support' if self._states_bytes[offset] else 'unknown',
                    observation_insertion_ids=[o.entry.insertion_id for o in self.observations if o._mask_bytes[offset]])

    def query_cell(self, row, col, *, operation='cell_evidence'):
        """Describe capture-time support and its planner interpretation."""
        evidence = self.cell(row, col)
        state = evidence['state']
        status = 'ok' if state != 'outside_view' else 'outside_view'
        if operation != 'cell_evidence':
            status = 'unsupported'
        navigation_cell = {'surface_support': 'blocked', 'unknown': 'unknown', 'outside_view': None}
        return dict(evidence, version=CELL_EVIDENCE_VERSION, operation=operation, status=status,
                    navigation_cell=navigation_cell[state] if status == 'ok' else None)

    def snapshot(self):
        support = self._states_bytes.count(SURFACE_SUPPORT)
        return dict(version=VERSION, map_id=self.map_id, committed_revision=self.committed_revision,
                    spec=self.spec.snapshot(), observations=[o.snapshot() for o in self.observations],
                    support_cells=support, unknown_cells=self.spec.width*self.spec.height-support, free_cells=0,
                    states_sha256=hashlib.sha256(self._states_bytes).hexdigest(),
                    cell_evidence_query=CELL_EVIDENCE_VERSION, supported_cell_operations=['cell_evidence'],
                    support_semantics='outer_box_candidate_cover_not_filled_or_current_occupancy',
                    conflict_semantics='positive_past_observations_coexist_no_negative_evidence_admitted',
                    scene_persistence_verified=False, first_visible_surface_verified=False,
                    empty_space_verified=False, collision_clearance_verified=False,
                    certified_map_bound_m=None, current_environment_map_bound_m=None, future_motion_bound_m=None,
                    operational_updates_allowed=False, production_exploration_backend_registered=False)


def _raster_indices(samples, spec):
    if (samples.ndim != 2 or samples.shape[1] != 4 or not np.isfinite(samples).all()
            or np.any(np.abs(samples) > LIMIT_M) or np.any(samples[:, 3] < 0)):
        raise ValueError('Samples outside supported raster numerical domain')
    radius = samples[:, 3]
    lower = np.nextafter(samples[:, :3] - radius[:, None], -np.inf)
    upper = np.nextafter(samples[:, :3] + radius[:, None], np.inf)
    lo = np.floor(np.nextafter(np.nextafter(lower[:, :2] - spec.origin_xy_m, -np.inf)
                              / spec.resolution_m, -np.inf)).astype(np.int64)
    hi = np.floor(np.nextafter(np.nextafter(upper[:, :2] - spec.origin_xy_m, np.inf)
                              / spec.resolution_m, np.inf)).astype(np.int64)
    valid = ((lower[:, 2] <= spec.z_max_m) & (upper[:, 2] >= spec.z_min_m)
             & (lo[:, 0] < spec.width) & (hi[:, 0] >= 0)
             & (lo[:, 1] < spec.height) & (hi[:, 1] >= 0))
    return (np.maximum(lo[valid], 0), np.minimum(hi[valid], (spec.width-1, spec.height-1)))


def _observation_mask(entry, batch, spec):
    delta = np.zeros((spec.height+1, spec.width+1), dtype=np.int64)
    count = visible = 0
    for samples in batch.iter_sample_blocks():
        lo, hi = _raster_indices(samples, spec)
        count += len(samples); visible += len(lo)
        # Each inclusive candidate rectangle contributes four corners. Prefix
        # sums yield an outer-cover mask, not occupied probability/volume.
        np.add.at(delta, (lo[:, 1], lo[:, 0]), 1)
        np.add.at(delta, (hi[:, 1]+1, lo[:, 0]), -1)
        np.add.at(delta, (lo[:, 1], hi[:, 0]+1), -1)
        np.add.at(delta, (hi[:, 1]+1, hi[:, 0]+1), 1)
    mask = (delta.cumsum(axis=0).cumsum(axis=1)[:-1, :-1] > 0).astype(np.uint8).tobytes()
    if count != entry.point_count:
        raise SurfaceHistoryUnavailable('observation_point_count_changed')
    return SurfaceObservationMask(entry, mask, count, visible)


def _project_verified_observations(spec, map_id, entries, batches):
    observations = tuple(_observation_mask(e, b, spec) for e, b in zip(entries, batches, strict=True))
    states = np.zeros((spec.height, spec.width), dtype=np.uint8)
    for observation in observations:
        states |= np.frombuffer(observation._mask_bytes, dtype=np.uint8).reshape(states.shape)
    return RetainedSurfaceGrid(spec, map_id, len(entries), observations, states.tobytes())


def project_surface_history(surface, spec, *, expected_map_id):
    """Project one owned, verified revision; no caller arrays/imported history."""
    if not isinstance(surface, EmpiricalSurfaceMap) or not isinstance(spec, SurfaceGridSpec):
        raise SurfaceHistoryUnavailable('typed_owned_history_and_grid_spec_required')
    if surface.map_id != expected_map_id or surface.map_frame_id != spec.map_frame_id:
        raise SurfaceHistoryUnavailable('map_identity_or_frame_mismatch')
    return surface.read_retained_observations(
        lambda entries, batches: _project_verified_observations(spec, surface.map_id, entries, batches),
    )
