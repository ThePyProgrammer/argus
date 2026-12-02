"""E30 ledger/store conformance with explicitly synthetic source/pose premises.

Actual-camera insertion is exercised separately. These fixtures do not establish
calibration, static-scene persistence, occupied/free volume or collision evidence.
"""
from dataclasses import replace
import hashlib
import json

import numpy as np
import pytest

from src.bridge.capture_session import OwnedCaptureSession
from src.exploration.pose_uncertainty import PoseMapUncertainty
from src.slam.empirical_surface_history import EmpiricalSurfaceMap, SurfaceHistoryUnavailable
from src.slam.scene_rgbd_reference import SceneRGBDReference, CAMERAS, WIDTH, HEIGHT
from src.slam.stepped_empirical_policy import SteppedEmpiricalPolicy
from tests.bridge.test_capture_session import fake_renderer
from tests.slam.test_stepped_empirical_policy import direct, recipe, synthetic_pixels, evaluate, advance


WORLD='connected-left-authored-v1'


def insert(store,packet,source,**kwargs):
    return store.insert(packet,source=source,expected_identity=packet.identity,**kwargs)


def test_actual_write_precedes_source_postchecks_and_ledger_commit(direct,monkeypatch):
    source=direct[0];packet=evaluate(direct);store=EmpiricalSurfaceMap(map_frame_id=WORLD)
    write,commit=store._write_batch,store._commit_entry;events=[]
    def write_batch(batch):
        assert source._deciding
        assert store.history_snapshot()['committed_revision']==0
        write(batch);events.append('data')
        assert store.history_snapshot()['status']=='transaction_in_progress'
        assert store.history_snapshot()['retained_observation_support_allowance_m'] is None
    def commit_entry(entry,owner):
        assert not source._deciding and len(store.diagnostic_batches())==1
        events.append('ledger');commit(entry,owner)
    monkeypatch.setattr(store,'_write_batch',write_batch);monkeypatch.setattr(store,'_commit_entry',commit_entry)
    result=insert(store,packet,source)
    assert result.status=='committed' and events==['data','ledger']
    history=store.history_snapshot();assert history['committed_revision']==1
    entry=result.entry;samples=store.retained_batches()[0].samples
    world,radius=packet.sensing_surface_samples()
    np.testing.assert_array_equal(samples[:,:3],world);np.testing.assert_array_equal(samples[:,3],radius)
    assert entry.identity==packet.identity and entry.policy_id==packet.policy_id
    assert entry.map_id==history['map_id'] and entry.point_count==400000
    assert entry.source_points_sha256==packet.snapshot()['points_sha256']
    assert entry.stored_samples_sha256==hashlib.sha256(b'world_xyz_support_radius_float64_v1\0'+samples.tobytes()).hexdigest()
    assert json.loads(json.dumps(history,allow_nan=False))==history
    assert history['historical_map_bound_m'] is history['current_environment_map_bound_m'] is None
    assert not history['scene_persistence_verified'] and not history['operational_updates_allowed']
    assert PoseMapUncertainty().check(history,now=0.,max_age=.010,pose=np.eye(4),points=np.zeros((1,3)),
        camera_offset=.4,budget=.05,body_xy=np.zeros(2))=='pose_uncertainty_unavailable'


def test_better_current_pose_cannot_erase_historical_bias_or_average_repeats(direct):
    source=direct[0];store=EmpiricalSurfaceMap(map_frame_id=WORLD)
    biased=np.eye(4);biased[0,3]=.08
    first=evaluate(direct,pose=biased);assert insert(store,first,source).status=='committed'
    initial=store.history_snapshot();first_entry=initial['entries'][0];old_batch=store.retained_batches()[0]
    expected=first.translation_allowance_m+.0021002+4*np.sin(first.attitude_allowance_rad/2)
    assert initial['retained_observation_support_allowance_m']==pytest.approx(expected)
    for stage,pose in ((1,np.eye(4)),(2,biased),(3,biased)):
        advance(source,stage);current=evaluate(direct,stage,pose=pose)
        assert insert(store,current,source).status=='committed'
        history=store.history_snapshot()
        assert history['entries'][0]==first_entry
        assert history['retained_observation_support_allowance_m']==initial['retained_observation_support_allowance_m']
        assert history['committed_sample_count']==(stage+1)*400000
        assert history['correlation_handling']=='retained_maximum_no_averaging_or_cancellation'
    with pytest.raises(ValueError):old_batch.samples.setflags(write=True)
    changed=old_batch.samples;changed.shape=(1600000,)
    assert old_batch.samples.shape==(400000,4)
    snapshot=store.history_snapshot();snapshot['entries'][0]['identity']['map_frame_id']='corrupted-copy'
    assert store.history_snapshot()['entries'][0]['identity']['map_frame_id']==WORLD
    for name in ('map_id','map_frame_id','predecessor_map_id'):
        with pytest.raises(AttributeError):setattr(store,name,'changed')


@pytest.mark.parametrize('failure',('before_materialize','write_before','write_after','commit_before','commit_after','source_postcheck'))
def test_failed_transaction_retains_prefix_and_never_claims_known_rollback(direct,monkeypatch,failure):
    source=direct[0];store=EmpiricalSurfaceMap(map_frame_id=WORLD)
    assert insert(store,evaluate(direct),source).status=='committed'
    initial=store.history_snapshot();advance(source,1);packet=evaluate(direct,1)
    if failure=='before_materialize':
        def fail(_):raise RuntimeError('prewrite materialization')
        monkeypatch.setattr(store,'_materialize',fail)
    elif failure.startswith('write') or failure=='source_postcheck':
        original=store._write_batch
        def fail(batch):
            if failure!='write_before':original(batch)
            if failure=='source_postcheck':source._fault='injected_after_map_write'
            else:raise RuntimeError('injected batch write')
        monkeypatch.setattr(store,'_write_batch',fail)
    else:
        original=store._commit_entry
        def fail(entry,owner):
            if failure=='commit_after':original(entry,owner)
            raise RuntimeError('injected ledger commit')
        monkeypatch.setattr(store,'_commit_entry',fail)
    result=insert(store,packet,source);history=store.history_snapshot()
    assert history['entries'][0]==initial['entries'][0]
    if failure=='before_materialize':
        assert result.status=='refused' and history==initial
    else:
        assert result.status=='unavailable' and history['status']=='unavailable'
        assert history['retained_observation_support_allowance_m'] is None
        assert history['last_committed_max_support_radius_m']>=initial['last_committed_max_support_radius_m']
        with pytest.raises(SurfaceHistoryUnavailable):store.retained_batches()
        before=history;assert insert(store,packet,source).status=='unavailable';assert store.history_snapshot()==before
        if failure in ('write_after','commit_before','source_postcheck'):
            assert history['retained_sample_count']==800000 and history['committed_sample_count']==400000
            assert history['uncommitted_batch_count']==1


def test_duplicate_missing_and_old_context_are_prewrite_refusals(direct):
    source=direct[0];packet=evaluate(direct);store=EmpiricalSurfaceMap(map_frame_id=WORLD)
    assert insert(store,packet,source).status=='committed';initial=store.history_snapshot()
    assert insert(store,packet,source).reason=='capture_already_inserted'
    for evidence in (None,packet.snapshot()):
        assert store.insert(evidence,source=source,expected_identity=packet.identity).status=='refused'
    advance(source,1)  # Receipt invalid even though only2 ms have passed.
    assert insert(store,packet,source).status=='refused'
    assert store.history_snapshot()==initial


@pytest.mark.parametrize('operation',('free_sensing_volume','floor','trajectory','free_collision_volume','motion_clearance','downsample'))
def test_unsupported_operation_cannot_change_data_or_history(direct,operation):
    packet=evaluate(direct);store=EmpiricalSurfaceMap(map_frame_id=WORLD);initial=store.history_snapshot()
    assert insert(store,packet,direct[0],operation=operation).status=='refused'
    assert store.history_snapshot()==initial and initial['retained_observation_support_allowance_m'] is None


@pytest.mark.parametrize('uncertainty,allowed',((.010,True),(float(np.nextafter(.010,np.inf)),False),(-.001,False),(True,False)))
def test_bound_context_still_checks_clock_uncertainty(direct,uncertainty,allowed):
    packet=evaluate(direct);store=EmpiricalSurfaceMap(map_frame_id=WORLD)
    assert (insert(store,packet,direct[0],clock_uncertainty_s=uncertainty).status=='committed')==allowed


@pytest.mark.parametrize('kwargs',({'map_frame_id':'other-world'},{'map_frame_id':WORLD,'robot_id':'robot_b'},
                                {'map_frame_id':WORLD,'camera_id':'B'}))
def test_frame_robot_and_camera_owners_are_independent(direct,kwargs):
    packet=evaluate(direct);store=EmpiricalSurfaceMap(**kwargs)
    assert insert(store,packet,direct[0]).status=='refused'
    assert store.history_snapshot()['committed_revision']==0


def test_new_source_or_localization_cannot_silently_restart_old_map(direct,recipe):
    source=direct[0];packet=evaluate(direct);store=EmpiricalSurfaceMap(map_frame_id=WORLD)
    assert insert(store,packet,source).status=='committed';initial=store.history_snapshot()
    xml,assets,_=recipe
    with OwnedCaptureSession(xml,CAMERAS,assets=assets,width=WIDTH,height=HEIGHT) as peer:
        reference=SceneRGBDReference(peer,xml,assets,CAMERAS,world_frame_id=WORLD)
        other=evaluate((peer,reference,SteppedEmpiricalPolicy(reference),direct[3]))
        assert insert(store,other,source).status=='refused'  # Wrong source cannot authenticate this receipt.
        assert store.history_snapshot()==initial
        assert insert(store,other,peer).status=='unavailable'
    history=store.history_snapshot();assert history['entries']==initial['entries']
    assert history['last_committed_max_support_radius_m']==initial['last_committed_max_support_radius_m']
    assert insert(store,packet,source).status=='unavailable'


def test_backend_lifecycle_change_and_rank_loss_are_not_history_resets(direct):
    source=direct[0];packet=evaluate(direct);store=EmpiricalSurfaceMap(map_frame_id=WORLD)
    assert insert(store,packet,source).status=='committed'
    # Explicit synthetic new-localization premise; source receipt remains genuine/current.
    relocalized=replace(packet,identity=replace(packet.identity,localization_lifecycle_id='new-backend'),
                        provider_lifecycle_id='new-provider')
    assert insert(store,relocalized,source).status=='unavailable'
    assert store.history_snapshot()['committed_revision']==1
    fresh=store.restart_empty();assert fresh.map_id!=store.map_id
    assert fresh.predecessor_map_id==store.map_id and fresh.history_snapshot()['status']=='unobserved'
    assert fresh.history_snapshot()['retained_observation_support_allowance_m'] is None
    advance(source,1);lost=evaluate(direct,1,state='unobservable_motion')
    assert insert(fresh,lost,source).status=='unavailable'
    assert fresh.restart_empty().insert(lost,source=source,expected_identity=lost.identity).status=='unavailable'


@pytest.mark.parametrize('change',('downsampling','floor_cleanup','pruning','frame_transform','untracked_import'))
def test_untracked_mutation_reports_unavailable_without_deleting_observations(direct,change):
    packet=evaluate(direct);store=EmpiricalSurfaceMap(map_frame_id=WORLD)
    assert insert(store,packet,direct[0]).status=='committed';initial=store.history_snapshot()
    store.invalidate_history(change);history=store.history_snapshot()
    assert history['status']=='unavailable' and history['entries']==initial['entries']
    assert history['retained_sample_count']==400000 and history['retained_observation_support_allowance_m'] is None
    assert insert(store,packet,direct[0]).status=='unavailable'


@pytest.mark.parametrize('empty',(False,True))
def test_preexisting_import_never_inherits_current_packet_or_fake_zero_history(direct,empty):
    original=np.empty((0,3)) if empty else np.array([[1.,2.,3.]])
    store=EmpiricalSurfaceMap.from_existing_samples(original,map_frame_id=WORLD)
    if not empty:original[:]=99.;np.testing.assert_array_equal(store.imported_samples(),[[1.,2.,3.]])
    with pytest.raises(ValueError):store.imported_samples().setflags(write=True)
    packet=evaluate(direct);assert insert(store,packet,direct[0]).status=='unavailable'
    history=store.history_snapshot();assert history['retained_observation_support_allowance_m'] is None
    assert history['last_committed_max_support_radius_m'] is None and history['committed_revision']==0


def test_partial_failure_requires_explicit_new_storage_and_identity(direct,monkeypatch):
    source=direct[0];packet=evaluate(direct);old=EmpiricalSurfaceMap(map_frame_id=WORLD);write=old._write_batch
    def fail(batch):write(batch);raise RuntimeError('partial writer')
    monkeypatch.setattr(old,'_write_batch',fail)
    assert insert(old,packet,source).status=='unavailable'
    old_state=old.history_snapshot();fresh=old.restart_empty()
    assert fresh.map_id!=old.map_id and fresh.history_snapshot()['retained_sample_count']==0
    assert insert(fresh,packet,source).status=='committed'
    assert old.history_snapshot()==old_state and old_state['retained_sample_count']==400000


def test_explicit_unknown_event_is_not_hidden_by_a_prewrite_exception(direct,monkeypatch):
    source=direct[0];packet=evaluate(direct);store=EmpiricalSurfaceMap(map_frame_id=WORLD)
    def invalidated(_):
        store.invalidate_history('external_change_during_preparation')
        raise RuntimeError('preparation stopped')
    monkeypatch.setattr(store,'_materialize',invalidated)
    assert insert(store,packet,source).status=='unavailable'
    assert store.history_snapshot()['retained_sample_count']==0
    assert store.history_snapshot()['retained_observation_support_allowance_m'] is None


@pytest.mark.parametrize('stage',('write','ledger'))
def test_success_return_without_actual_data_or_ledger_commit_is_unavailable(direct,monkeypatch,stage):
    source=direct[0];packet=evaluate(direct);store=EmpiricalSurfaceMap(map_frame_id=WORLD)
    if stage=='write':monkeypatch.setattr(store,'_write_batch',lambda _:None)
    else:monkeypatch.setattr(store,'_commit_entry',lambda *args:None)
    assert insert(store,packet,source).status=='unavailable'
    assert store.history_snapshot()['committed_revision']==0
    assert store.history_snapshot()['retained_observation_support_allowance_m'] is None
