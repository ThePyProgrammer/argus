"""E32 exact raster fixtures and synthetic source/history consumer controls.

Fraction oracles use represented inputs as exact rationals. They do not justify
the actual sensor's error allowances; actual Go2 checks are a separate test.
"""
from dataclasses import replace
from fractions import Fraction as F
from threading import Event, Thread
from types import SimpleNamespace

import numpy as np
import pytest

from src.exploration.occupancy_grid import OccupancyGrid2D
from src.exploration.path_planner import PathPlanner
from src.exploration.surface_navigation_preview import surface_navigation_preview
from src.slam.empirical_surface_history import EmpiricalSurfaceMap, StoredSurfaceBatch, SurfaceHistoryUnavailable
from src.slam.surface_evidence_grid import SurfaceGridSpec, project_surface_history, _observation_mask
from src.slam.surface_sample_storage import sample_digest, BLOCK_ENCODING
from tests.bridge.test_capture_session import fake_renderer
from tests.slam.test_stepped_empirical_policy import direct, recipe, synthetic_pixels, evaluate, advance
from tests.slam.test_empirical_surface_history import WORLD, insert


def spec(**changes):
    return SurfaceGridSpec(**dict(dict(map_frame_id=WORLD, origin_xy_m=(-1., -1.), resolution_m=.125,
                                      width=16, height=16, z_min_m=-3., z_max_m=2.), **changes))


def synthetic_mask(rows, grid):
    raw = np.asarray(rows, dtype='<f8').reshape(-1, 4).tobytes()
    batch = StoredSurfaceBatch('synthetic-only', sample_digest(raw), raw)
    return _observation_mask(SimpleNamespace(point_count=len(rows)), batch, grid)


def rational_oracle(rows, grid):
    cells = np.zeros((grid.height, grid.width), dtype=bool)
    for x, y, z, radius in rows:
        x, y, z, radius = map(F, (x, y, z, radius))
        if z-radius > F(grid.z_max_m) or z+radius < F(grid.z_min_m):continue
        for row in range(grid.height):
            ymin = F(grid.origin_xy_m[1]) + row*F(grid.resolution_m)
            ymax = ymin + F(grid.resolution_m)
            for col in range(grid.width):
                xmin = F(grid.origin_xy_m[0]) + col*F(grid.resolution_m)
                xmax = xmin + F(grid.resolution_m)
                if x-radius <= xmax and x+radius >= xmin and y-radius <= ymax and y+radius >= ymin:
                    cells[row, col] = True
    return cells


@pytest.mark.parametrize('resolution', (.125, .1))
@pytest.mark.parametrize('row', ((0.,0.,0.,0.), (.0625,.0625,0.,.0625), (-1.,-1.,-3.,0.),
                                (1.,1.,2.,0.), (-2.,0.,0.,.125), (0.,0.,2.125,.125),
                                (float(np.nextafter(0., -np.inf)),0.,0.,0.),
                                (float(np.nextafter(.125, np.inf)),0.,0.,0.)))
def test_no_exact_closed_box_cell_is_lost_at_boundaries(resolution, row):
    grid = spec(resolution_m=resolution)
    mask = np.frombuffer(synthetic_mask([row], grid)._mask_bytes, dtype=np.uint8).reshape(grid.height, grid.width)
    expected = rational_oracle([row], grid)
    assert np.all(mask[expected] == 1)
    # Outer rounding may include adjacent cells; no false free claim exists.
    assert set(mask.flat) <= {0, 1}


def test_union_matches_independent_rational_fixture_and_keeps_occluded_prefix_unknown():
    grid = spec(origin_xy_m=(0.,-1.), width=48)
    rows = [(4.,0.,1.,.125), (4.,.5,1.,.0625)]
    actual = np.frombuffer(synthetic_mask(rows, grid)._mask_bytes, np.uint8).reshape(grid.height,grid.width)
    np.testing.assert_array_equal(actual, rational_oracle(rows, grid))
    assert actual[8,32] and not actual[8,16] and not actual[8,40]
    # A possible nearer occluder, or different collision protrusion at x=2,
    # remains unknown, not free, despite an exact return on the back surface.


@pytest.mark.parametrize('change', ({'resolution_m':0.}, {'resolution_m':float('nan')}, {'width':True},
                                  {'height':257}, {'origin_xy_m':(1024.,0.)}, {'z_min_m':2.},
                                  {'map_frame_id':''}))
def test_invalid_grid_domain_refuses(change):
    with pytest.raises(ValueError):spec(**change)


@pytest.mark.parametrize('row', ((float('nan'),0.,0.,0.),(1025.,0.,0.,0.),(0.,0.,0.,-1.)))
def test_unsupported_sample_domain_is_not_clamped(row):
    with pytest.raises(ValueError):synthetic_mask([row], spec())


@pytest.mark.parametrize('encoding', ('raw_float64_v1', BLOCK_ENCODING))
def test_original_stamps_bias_and_union_survive_revisits(direct, encoding):
    source=direct[0];store=EmpiricalSurfaceMap(map_frame_id=WORLD, storage_encoding=encoding)
    previous=None; old_max=None
    for stage in range(4):
        if stage:advance(source,stage)
        pose=np.eye(4);pose[0,3]=.08 if stage!=1 else 0
        packet=evaluate(direct,stage,pose=pose);assert insert(store,packet,source).status=='committed'
        view=project_surface_history(store,spec(),expected_map_id=store.map_id)
        assert view.committed_revision==stage+1 and len(view.observations)==stage+1
        assert view.observations[-1].entry==store._ledger.entries[-1]
        assert all(o.sample_count==400000 for o in view.observations)
        assert not view.states.flags.writeable
        with pytest.raises(ValueError):view.states.setflags(write=True)
        if previous is not None:
            assert view.observations[:-1]==previous.observations
            assert np.all(view.states[previous.states.astype(bool)]==1)
        current=store.history_snapshot()['retained_observation_support_allowance_m']
        if old_max is None:old_max=current
        assert current==old_max
        assert view.snapshot()['free_cells']==0 and not view.snapshot()['collision_clearance_verified']
        assert view.cell(-1,0)['state']=='outside_view'
        assert view.cell(8,8)['state']=='surface_support'
        assert len(view.cell(8,8)['observation_insertion_ids'])==stage+1
        previous=view
    with pytest.raises(AttributeError):view.committed_revision=99


def test_empty_owned_map_is_unknown_not_free_and_wrong_inputs_refuse():
    store=EmpiricalSurfaceMap(map_frame_id=WORLD)
    view=project_surface_history(store,spec(),expected_map_id=store.map_id)
    assert not view.states.any() and view.cell(1,1)['state']=='unknown'
    assert view.snapshot()['unknown_cells']==256
    for source,grid,identity in (({},spec(),store.map_id),(store,spec(),'foreign'),
                                 (store,spec(map_frame_id='foreign'),store.map_id)):
        with pytest.raises(SurfaceHistoryUnavailable):project_surface_history(source,grid,expected_map_id=identity)


def test_categorical_query_distinguishes_support_unknown_outside_and_unsupported(direct):
    source = direct[0]
    store = EmpiricalSurfaceMap(map_frame_id=WORLD)
    committed = insert(store, evaluate(direct), source)
    assert committed.status == 'committed'
    view = project_surface_history(store, spec(), expected_map_id=store.map_id)

    supported = view.query_cell(8, 8)
    unknown_row, unknown_col = map(int, np.argwhere(view.states == 0)[0])
    unknown = view.query_cell(unknown_row, unknown_col)
    outside = view.query_cell(-1, 0)
    assert (supported['status'], supported['state'], supported['navigation_cell']) == ('ok', 'surface_support', 'blocked')
    assert supported['observation_insertion_ids'] == [committed.entry.insertion_id]
    assert (unknown['status'], unknown['state'], unknown['navigation_cell']) == ('ok', 'unknown', 'unknown')
    assert outside['status'] == outside['state'] == 'outside_view' and outside['navigation_cell'] is None
    assert not unknown['observation_insertion_ids'] and not outside['observation_insertion_ids']
    for operation in ('ray_prefix', 'occupancy_probability', 'current_occupancy', 'free_sensing_volume',
                      'free_collision_volume', 'conflict_resolution', 'other'):
        response = view.query_cell(8, 8, operation=operation)
        assert response['status'] == 'unsupported' and response['navigation_cell'] is None
        assert response['operation'] == operation and response['state'] == 'surface_support'
        assert response['observation_insertion_ids'] == supported['observation_insertion_ids']
        assert not response['confirmed_free'] and not response['confirmed_occupied']
    assert view.snapshot()['supported_cell_operations'] == ['cell_evidence']


@pytest.mark.parametrize('operation', ('free_sensing_volume','free_collision_volume','floor','trajectory',
                                       'downsample','motion_clearance','conflict_resolution'))
def test_unsupported_negative_evidence_cannot_delete_old_support(direct, operation):
    source=direct[0];packet=evaluate(direct);store=EmpiricalSurfaceMap(map_frame_id=WORLD)
    assert insert(store,packet,source).status=='committed'
    old=project_surface_history(store,spec(),expected_map_id=store.map_id)
    advance(source,1);current=evaluate(direct,1)
    assert insert(store,current,source,operation=operation).status=='refused'
    new=project_surface_history(store,spec(),expected_map_id=store.map_id)
    assert old==new


def test_missing_and_expired_updates_preserve_cells_and_reset_requires_new_owner(direct):
    source = direct[0]
    store = EmpiricalSurfaceMap(map_frame_id=WORLD)
    assert insert(store, evaluate(direct), source).status == 'committed'
    view = project_surface_history(store, spec(), expected_map_id=store.map_id)
    advance(source, 1)
    later = evaluate(direct, 1)
    missing = store.insert(None, source=source, expected_identity=later.identity)
    stale = insert(store, later, source, clock_uncertainty_s=.011)
    assert missing.reason == 'typed_packet_and_owned_source_required'
    assert stale.status == 'refused' and 'stale_or_future_empirical_evidence' in stale.reason
    assert project_surface_history(store, spec(), expected_map_id=store.map_id) == view

    restarted = store.restart_empty()
    empty = project_surface_history(restarted, spec(), expected_map_id=restarted.map_id)
    assert empty.map_id != view.map_id and empty.committed_revision == 0
    assert empty.snapshot()['unknown_cells'] == 256 and empty.query_cell(8, 8)['state'] == 'unknown'
    result = surface_navigation_preview(restarted, view, start_world=[-.9, -.9], goal_world=[.9, .9])
    assert result.refusal_reasons == ('stale_or_foreign_projection',)


def test_read_transaction_refuses_reentrancy_and_discards_invalidated_candidate(direct):
    source=direct[0];packet=evaluate(direct);store=EmpiricalSurfaceMap(map_frame_id=WORLD)
    assert insert(store,packet,source).status=='committed'
    def consumer(entries,batches):
        assert insert(store,packet,source).reason=='nested_map_transaction'
        with pytest.raises(SurfaceHistoryUnavailable,match='nested'):store.read_retained_observations(lambda *_:True)
        assert entries[0].insertion_id==batches[0].insertion_id
        return 'complete'
    assert store.read_retained_observations(consumer)=='complete'
    before=store.history_snapshot()
    def ordinary_error(*_):raise ValueError('projection arithmetic failure')
    with pytest.raises(ValueError):store.read_retained_observations(ordinary_error)
    assert store.history_snapshot()==before
    def invalidated(*_):store.invalidate_history('during_projection');return 'must not publish'
    with pytest.raises(SurfaceHistoryUnavailable,match='during_projection'):store.read_retained_observations(invalidated)


def test_writer_waits_for_consistent_read_and_old_view_has_old_revision(direct):
    source=direct[0];store=EmpiricalSurfaceMap(map_frame_id=WORLD)
    assert insert(store,evaluate(direct),source).status=='committed'
    advance(source,1);packet=evaluate(direct,1);started,done=Event(),Event();results=[]
    def writer():
        started.set()
        try:results.append(insert(store,packet,source))
        finally:done.set()
    worker=Thread(target=writer)
    def consumer(entries,batches):
        worker.start();assert started.wait(2)
        assert not done.wait(.05)
        return len(entries)
    assert store.read_retained_observations(consumer)==1
    worker.join(10);assert done.is_set() and results[0].status=='committed'
    assert store.history_snapshot()['committed_revision']==2


def test_projection_detects_corrupt_storage_even_if_consumer_reads_nothing(direct):
    store=EmpiricalSurfaceMap(map_frame_id=WORLD,storage_encoding=BLOCK_ENCODING)
    assert insert(store,evaluate(direct),direct[0]).status=='committed'
    batch=store.diagnostic_batches()[0]
    object.__setattr__(batch._storage.blocks[0],'payload',b'!'+batch._storage.blocks[0].payload[1:])
    called=[]
    with pytest.raises(SurfaceHistoryUnavailable):store.read_retained_observations(lambda *_:called.append(True))
    assert not called and store.history_snapshot()['status']=='unavailable'


@pytest.mark.parametrize('event', ('import','invalidation','rank','partial'))
def test_unknown_histories_cannot_project(direct, event):
    source=direct[0];packet=evaluate(direct);store=EmpiricalSurfaceMap(map_frame_id=WORLD)
    if event=='import':store=EmpiricalSurfaceMap.from_existing_samples(np.empty((0,3)),map_frame_id=WORLD)
    elif event=='invalidation':
        assert insert(store,packet,source).status=='committed';store.invalidate_history('floor_cleanup')
    elif event=='rank':
        lost=replace(packet,status='unavailable',reason='synthetic_rank_loss',history_lost=True,
            translation_allowance_m=None,attitude_allowance_rad=None,surface_support_allowance_m=None,
            estimated_world_from_camera=None,reference_world_from_camera=None,_points_bytes=b'')
        assert insert(store,lost,source).status=='unavailable'
    else:
        write=store._write_batch
        def broken(batch):write(batch);raise RuntimeError('partial write')
        store._write_batch=broken;assert insert(store,packet,source).status=='unavailable'
    with pytest.raises(SurfaceHistoryUnavailable):project_surface_history(store,spec(),expected_map_id=store.map_id)


@pytest.mark.parametrize('same_goal', (False,True))
def test_real_consumers_do_not_route_through_unknown(direct, same_goal):
    source=direct[0];store=EmpiricalSurfaceMap(map_frame_id=WORLD)
    assert insert(store,evaluate(direct),source).status=='committed'
    view=project_surface_history(store,spec(),expected_map_id=store.map_id)
    start=np.array([-.9,-.9,0.]);goal=start if same_goal else np.array([.9,.9,0.])
    result=surface_navigation_preview(store,view,start_world=start,goal_world=goal).snapshot()
    assert result['status']=='unavailable' and result['candidate_route'] is None
    assert result['frontier_count']==result['reachable_cells']==result['free_cells']==0
    assert result['support_blocker_cells']>0 and not result['operational_updates_allowed']
    # A concrete counterexample to relying on the planner's permissive default.
    unknown=OccupancyGrid2D(np.full((5,5),-1,np.int8),.125,np.zeros(2),5,5)
    assert PathPlanner().plan(np.array([.1,.1]),np.array([.4,.4]),unknown) is not None
    assert PathPlanner(allow_unknown=False).plan(np.array([.1,.1]),np.array([.4,.4]),unknown) is None


def test_stale_foreign_invalidated_and_injected_free_compatibility_views_refuse(direct, monkeypatch):
    import importlib
    module=importlib.import_module('src.exploration.surface_navigation_preview')
    source=direct[0];store=EmpiricalSurfaceMap(map_frame_id=WORLD)
    assert insert(store,evaluate(direct),source).status=='committed'
    view=project_surface_history(store,spec(),expected_map_id=store.map_id)
    kwargs=dict(start_world=[-.9,-.9],goal_world=[.9,.9])
    foreign=replace(view,map_id='foreign')
    assert surface_navigation_preview(store,foreign,**kwargs).refusal_reasons==('stale_or_foreign_projection',)
    corrupt=replace(view,_states_bytes=bytes([255])*256)
    assert surface_navigation_preview(store,corrupt,**kwargs).refusal_reasons==('invalid_surface_cover_codes',)
    erased = bytes(256)
    altered_aggregate = replace(view, _states_bytes=erased)
    altered_stamps = replace(altered_aggregate, observations=(replace(view.observations[0], _mask_bytes=erased),))
    for altered in (altered_aggregate, altered_stamps):
        assert surface_navigation_preview(store, altered, **kwargs).refusal_reasons == ('projection_support_mismatch',)
    original=module.OccupancyGrid2D
    def falsely_free(*args,**kw):
        grid=original(*args,**kw);grid.grid[:]=0;return grid
    with monkeypatch.context() as patch:
        patch.setattr(module,'OccupancyGrid2D',falsely_free)
        assert surface_navigation_preview(store,view,**kwargs).refusal_reasons==('consumer_contract_violation',)
    advance(source,1);assert insert(store,evaluate(direct,1),source).status=='committed'
    assert surface_navigation_preview(store,view,**kwargs).refusal_reasons==('stale_or_foreign_projection',)
    store.invalidate_history('unknown_import')
    assert surface_navigation_preview(store,view,**kwargs).refusal_reasons[0].startswith('history_unavailable:')
