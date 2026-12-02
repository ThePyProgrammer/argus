"""E28 actual pipeline integration with explicitly fake images/RGB estimator.

These software premises are not actual-source accuracy evidence. The stepped
campaign exercises the unpatched Go2 renderer, RGB solver and full point cloud.
"""
import json

import numpy as np
import pytest

from src.bridge.capture_session import CaptureBindingError, OwnedCaptureSession
from src.exploration.pose_uncertainty import PoseMapUncertainty
from src.slam.empirical_map_contract import assess_empirical_map_request
from src.slam.owned_slam_reference import OwnedSLAMReference
from src.slam.scene_rgbd_reference import SceneRGBDReference, CAMERAS, WIDTH, HEIGHT
from src.slam.surface_odometry import SurfaceAlignment
from src.slam.uncertainty import AUTHORED_SEED
from tests.bridge.test_capture_session import fake_renderer
from tests.slam.test_owned_rgb_reference import fake_estimator
from tests.slam.test_scene_rgbd_reference import sparse_depth
from tests.slam.test_owned_rgb_reference_campaign import fixture
from tests.slam.test_scene_rgbd_campaign import CASES


@pytest.fixture(scope='module')
def recipe():return fixture(CASES[0][1],CASES[0][2])


@pytest.fixture
def setup(recipe,fake_renderer,fake_estimator):
    xml,assets,_=recipe
    with OwnedCaptureSession(xml,CAMERAS,assets=assets,width=WIDTH,height=HEIGHT) as source:
        reference=SceneRGBDReference(source,xml,assets,CAMERAS,world_frame_id='connected-left-authored-v1')
        yield source,reference,OwnedSLAMReference(reference,initial_pose=np.eye(4))


def test_actual_pipeline_uses_same_capture_under_lock_with_no_truth(setup,monkeypatch):
    source,_,adapter=setup;observed=[];original=adapter._pipeline.process_frame
    def process(frame):
        assert frame.ground_truth_pose is None and not frame.rgb.flags.writeable and not frame.depth.flags.writeable
        with pytest.raises(CaptureBindingError,match='during_decision'):source.step()
        observed.append(frame)
        return original(frame)
    monkeypatch.setattr(adapter._pipeline,'process_frame',process)
    capture=source.capture('A');result=adapter.process_capture(capture)
    assert result.status=='processed' and observed
    assert result.tracked.identity.capture_id==capture.capture_id
    assert result.tracked.identity.writer_trace_sha256==capture.writer_trace_sha256
    assert result.independent.reference.binding.capture is capture
    assert result.registration_snapshot()['pose_sensor_uncertainty']['seed_provenance']==AUTHORED_SEED
    assert adapter._pipeline.num_frames_processed==1
    assert result.snapshot()['actual_slam_pipeline_used'] and not result.snapshot()['simulator_truth_input_used']
    json.dumps(result.snapshot(),allow_nan=False)
    assert assess_empirical_map_request(result,expected_identity=result.tracked.identity,now_s=0.,operation='occupied_surface').status=='refused'
    assert PoseMapUncertainty().check(result.snapshot(),now=0.,max_age=.010,pose=np.eye(4),points=np.zeros((1,3)),
        camera_offset=.4,budget=.05,body_xy=np.zeros(2))=='pose_uncertainty_unavailable'


@pytest.mark.parametrize('fault',('snapshot','wrong_camera','replay','superseded','stepped_old','duplicate_time'))
def test_bad_capture_does_not_advance_real_tracker_or_return_old_candidates(setup,fault):
    source,_,adapter=setup
    first=source.capture('A');assert adapter.process_capture(first).status=='processed'
    frame=source.capture('A')
    if fault=='snapshot':frame=frame.snapshot()
    elif fault=='wrong_camera':frame=source.capture('B')
    elif fault=='replay':frame=first
    elif fault=='superseded':source.capture('A')
    elif fault=='stepped_old':source.step()
    result=adapter.process_capture(frame)
    assert result.status=='invalid' and result.tracked is result.independent is None
    assert result.registration_snapshot()=={} and adapter._pipeline.num_frames_processed==1


@pytest.mark.parametrize('fault',('acquisition_reset','backend_reset','after_tracking_exception'))
def test_lifecycle_and_partial_update_failures_latch_without_fake_rollback(setup,monkeypatch,fault):
    source,reference,adapter=setup
    assert adapter.process_capture(source.capture('A')).status=='processed'
    if fault=='acquisition_reset':source.reset()
    elif fault=='backend_reset':adapter._pipeline.reset()
    else:
        def fail(_):raise RuntimeError('injected after tracking')
        monkeypatch.setattr(reference,'_compute_capture',fail)
    source.step();result=adapter.process_capture(source.capture('A'))
    assert result.status=='invalid' and result.adapter_fault and result.independent is None
    source.step();later=adapter.process_capture(source.capture('A'))
    assert later.status=='invalid' and later.adapter_fault==result.adapter_fault
    assert later.tracked is later.independent is None


def test_rejected_depth_keeps_actual_reference_then_later_rank_loss_stays_lost(setup,monkeypatch,fake_renderer):
    source,_,adapter=setup
    first=adapter.process_capture(source.capture('A'));previous=adapter._pipeline._prev_cloud
    render=fake_renderer.render
    def empty_depth(renderer):
        return np.zeros((HEIGHT,WIDTH),np.float32) if renderer.depth else render(renderer)
    monkeypatch.setattr(fake_renderer,'render',empty_depth);source.step()
    rejected=adapter.process_capture(source.capture('A'))
    assert rejected.status=='processed' and rejected.independent.reference.status=='unavailable'
    assert rejected.independent.reference.candidate_pose is None and not len(rejected.independent.points_camera)
    assert adapter._pipeline._prev_cloud is previous
    assert rejected.registration_snapshot()['pose_sensor_uncertainty']['reference_at_s']==0.
    monkeypatch.setattr(fake_renderer,'render',render)
    # Explicit synthetic rank sequence tests the production latch, not camera accuracy.
    monkeypatch.setattr('src.slam.slam_pipeline.align_surfaces',lambda *a,**k:SurfaceAlignment(np.eye(4),1.,0.,3,1000))
    source.step();lost=adapter.process_capture(source.capture('A'))
    assert lost.registration_snapshot()['pose_map_support']['state']=='unobservable_motion'
    monkeypatch.setattr('src.slam.slam_pipeline.align_surfaces',lambda *a,**k:SurfaceAlignment(np.eye(4),1.,0.,6,1000))
    source.step();good=adapter.process_capture(source.capture('A'))
    assert good.registration_snapshot()['pose_map_support']['state']=='unobservable_history'
    assert good.registration_snapshot()['pose_sensor_uncertainty']['history_lost']
    assert good.registration_snapshot()['pose_sensor_uncertainty']['translation_bound_m'] is None
