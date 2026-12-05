"""Explicitly unavailable navigation preview for past surface-only evidence."""
from dataclasses import dataclass

import numpy as np

from src.exploration.frontier_detector import FrontierDetector
from src.exploration.occupancy_grid import OccupancyGrid2D, CELL_OCCUPIED, CELL_UNKNOWN
from src.exploration.path_planner import PathPlanner
from src.slam.empirical_surface_history import EmpiricalSurfaceMap, SurfaceHistoryUnavailable
from src.slam.surface_evidence_grid import RetainedSurfaceGrid, SurfaceGridSpec, _project_verified_observations


@dataclass(frozen=True)
class SurfaceNavigationPreview:
    map_id: str | None
    committed_revision: int | None
    refusal_reasons: tuple
    support_blocker_cells: int = 0
    frontier_count: int = 0
    reachable_cells: int = 0
    candidate_route: None = None

    def snapshot(self):
        return dict(version='retained_surface_navigation_preview_v1', status='unavailable',
                    map_id=self.map_id, committed_revision=self.committed_revision,
                    refusal_reasons=list(self.refusal_reasons), support_blocker_cells=self.support_blocker_cells,
                    frontier_count=self.frontier_count, reachable_cells=self.reachable_cells,
                    candidate_route=None, free_cells=0, operational_updates_allowed=False,
                    compatibility_occupied_semantics='policy_blocker_not_physical_collision_occupancy',
                    allow_unknown=False, historical_map_bound_m=None, future_motion_bound_m=None,
                    production_exploration_backend_registered=False)


def surface_navigation_preview(surface, view, *, start_world, goal_world):
    """Run existing consumers under explicit unknown exclusion, grant no route.

    No mutable legacy grid is returned or trusted as evidence. Even at a known
    revision, original surface observations provide no supported free region.
    """
    if (not isinstance(surface, EmpiricalSurfaceMap) or not isinstance(view, RetainedSurfaceGrid)
            or not isinstance(view.spec, SurfaceGridSpec)):
        return SurfaceNavigationPreview(None, None, ('typed_history_and_view_required',))
    start, goal = np.asarray(start_world), np.asarray(goal_world)
    if any(v.shape not in ((2,), (3,)) or v.dtype.kind not in 'fiu' or not np.isfinite(v).all() for v in (start, goal)):
        return SurfaceNavigationPreview(view.map_id, view.committed_revision, ('invalid_navigation_query',))
    def preview(entries, batches):
        if (view.map_id != surface.map_id or view.spec.map_frame_id != surface.map_frame_id
                or view.committed_revision != len(entries)
                or tuple(o.entry for o in view.observations) != entries):
            return SurfaceNavigationPreview(view.map_id, view.committed_revision, ('stale_or_foreign_projection',))
        # Verify the submitted aggregate and original stamps while the owner
        # holds the read transaction used by the planner.
        if len(view._states_bytes) != view.spec.width*view.spec.height or any(v not in (0, 1) for v in view._states_bytes):
            return SurfaceNavigationPreview(view.map_id, view.committed_revision, ('invalid_surface_cover_codes',))
        canonical = _project_verified_observations(view.spec, surface.map_id, entries, batches)
        if view != canonical:
            return SurfaceNavigationPreview(view.map_id, view.committed_revision, ('projection_support_mismatch',))
        grid = OccupancyGrid2D(np.where(canonical.states, CELL_OCCUPIED, CELL_UNKNOWN).astype(np.int8),
            view.spec.resolution_m, np.array(view.spec.origin_xy_m), view.spec.width, view.spec.height)
        planner = PathPlanner(allow_unknown=False)
        frontiers = FrontierDetector(resolution=view.spec.resolution_m).detect(np.empty((0, 3)), grid)
        reachable = planner.reachable_mask(start, grid)
        route = planner.plan(start, goal, grid)
        if frontiers or reachable.any() or route is not None:
            return SurfaceNavigationPreview(view.map_id, view.committed_revision, ('consumer_contract_violation',))
        return SurfaceNavigationPreview(view.map_id, view.committed_revision,
            ('supported_free_space_unavailable', 'scene_persistence_unavailable', 'collision_representation_unavailable'),
            support_blocker_cells=int(np.count_nonzero(canonical.states)))
    try:
        return surface.read_retained_observations(preview)
    except SurfaceHistoryUnavailable as error:
        return SurfaceNavigationPreview(view.map_id, view.committed_revision, ('history_unavailable:'+str(error),))
