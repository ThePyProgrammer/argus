"""E29 software conformance with explicitly synthetic pixels/pose/rank premises.

The separate unpatched integration test supplies actual Go2/SLAM evidence. These
policy boundary fixtures are not calibration or GPU-freshness measurements.
"""
from dataclasses import replace
import json
import math

import numpy as np
import pytest

from src.bridge.capture_session import CaptureBindingError, OwnedCaptureSession
from src.exploration.pose_uncertainty import PoseMapUncertainty
from src.slam.empirical_map_contract import assess_empirical_map_request
from src.slam.empirical_rgbd_provider import (
    EmpiricalRGBDEvidence, TrackedCameraPose, capture_identity, MIN_AXIAL_M, MAX_AXIAL_M,
    POLICY_ID as STATIC_POLICY, REPORT_SHA256 as STATIC_REPORT,
)
from src.slam.owned_slam_reference import OwnedSLAMReference
from src.slam.pose_support import PoseChainSupport
from src.slam.scene_rgbd_reference import SceneRGBDReference, CAMERAS, WIDTH, HEIGHT
import src.slam.stepped_empirical_policy as policy_module
from src.slam.stepped_empirical_policy import POLICY_ID, REPORT_SHA256, SteppedEmpiricalPolicy, QUALIFICATIONS
from src.slam.surface_odometry import SurfaceAlignment
from src.slam.uncertainty import AUTHORED_SEED
from tests.bridge.test_capture_session import fake_renderer
from tests.slam.test_owned_rgb_reference import fake_estimator
from tests.slam.test_owned_rgb_reference_campaign import fixture
from tests.slam.test_stepped_owned_slam_campaign import CASES


@pytest.fixture
def synthetic_pixels(fake_renderer,monkeypatch):
    render=fake_renderer.render
    def sparse(renderer):
        if renderer.depth:
            result=np.zeros((HEIGHT,WIDTH),np.float32);result.ravel()[:400000]=2.
            return result
        return render(renderer)
    monkeypatch.setattr(fake_renderer,'render',sparse)


@pytest.fixture(scope='module')
def recipe():return fixture(CASES[0][2],CASES[0][3])


@pytest.fixture
def direct(recipe,synthetic_pixels):
    xml,assets,_=recipe
    with OwnedCaptureSession(xml,CAMERAS,assets=assets,width=WIDTH,height=HEIGHT) as source:
        reference=SceneRGBDReference(source,xml,assets,CAMERAS,world_frame_id='connected-left-authored-v1')
        policy=SteppedEmpiricalPolicy(reference)
        points=np.zeros((400000,3));points[:,2]=-2.
        yield source,reference,policy,points


def advance(source,stage):
    if stage==1:source.set_controls([0.,.9,-1.8]*8)
    if stage:source.step((0,1,3,8)[stage])


def evaluate(direct,stage=0,*,state=None,pose=None,identity_changes=None,candidate=None):
    source,_,policy,points=direct;capture=source.capture('A')
    identity=capture_identity(capture,localization_lifecycle_id='synthetic-tracker')
    identity=replace(identity,**(identity_changes or {}))
    tracked=TrackedCameraPose(identity,np.eye(4) if pose is None else pose,AUTHORED_SEED)
    support=PoseChainSupport(state=state or ('seeded' if stage==0 else 'observable'),
        observed_at_s=capture.simulation_time_s,observable_rank=0 if stage==0 else 6)
    candidate=candidate or ('candidate','synthetic-reference',tuple(map(tuple,np.eye(4))),b'{}',points.astype('<f8').tobytes())
    bound=source.decide(capture,robot_id='robot_a',camera_id='A',
        consumer=lambda exposure:policy._prepare(exposure,tracked,support,candidate))
    return EmpiricalRGBDEvidence(binding=bound.binding,**bound.value)


def refused(packet):
    assert packet.status in ('unavailable','invalid') and len(packet.points_camera)==0
    assert packet.translation_allowance_m is packet.attitude_allowance_rad is packet.surface_support_allowance_m is None
    assert packet.estimated_world_from_camera is packet.reference_world_from_camera is None
    assert packet.policy_id==POLICY_ID and packet.qualification_report_sha256==REPORT_SHA256
    assert packet.qualification_stage is None
    with pytest.raises(ValueError):packet.sensing_surface_samples()


def test_ordered_policy_stages_bias_not_averaged_and_consumer_labels(direct):
    source=direct[0];pose=np.eye(4);pose[0,3]=.025
    from scipy.spatial.transform import Rotation
    pose[:3,:3]=Rotation.from_rotvec([0.,0.,.002]).as_matrix()
    previous_identity=None
    for stage in range(4):
        advance(source,stage);packet=evaluate(direct,stage,pose=pose)
        assert packet.status=='experimental_support' and packet.qualification_stage==stage
        assert packet.translation_allowance_m==pytest.approx(.027) and packet.attitude_allowance_rad==pytest.approx(.0025)
        assert packet.snapshot()['domain']['epoch']==(0,2,3,4)[stage]
        assert packet.snapshot()['domain']['simulation_time_s']==packet.identity.observed_at_s
        check=assess_empirical_map_request(packet,expected_identity=packet.identity,now_s=packet.identity.observed_at_s,operation='occupied_surface')
        assert check.status=='experimental_surface_support'
        assert check.snapshot()['policy_id']==POLICY_ID and check.snapshot()['qualification_report_sha256']==REPORT_SHA256
        assert check.snapshot()['qualification_stage']==stage
        assert packet.snapshot()['historical_map_bound_m'] is None and not check.snapshot()['operational_updates_allowed']
        if previous_identity is not None:
            assert assess_empirical_map_request(packet,expected_identity=previous_identity,
                now_s=packet.identity.observed_at_s,operation='occupied_surface').status=='refused'
        assert assess_empirical_map_request(packet,expected_identity=packet.identity,
            now_s=packet.identity.observed_at_s+.011,operation='occupied_surface').status=='refused'
        previous_identity=packet.identity
    source.step();refused(evaluate(direct,3))


@pytest.mark.parametrize('fault',('wrong_controls','split_step_group','skip_capture','extra_capture','missing_bootstrap'))
def test_same_clock_or_similar_motion_does_not_authorize_different_protocol(direct,fault):
    source=direct[0]
    if fault=='missing_bootstrap':advance(source,1);refused(evaluate(direct,1));return
    assert evaluate(direct).status=='experimental_support'
    if fault=='wrong_controls':source.set_controls([0.]*24);source.step()
    elif fault=='split_step_group':advance(source,1);assert evaluate(direct,1).status=='experimental_support';source.step();source.step(2)
    elif fault=='skip_capture':advance(source,1);advance(source,2)
    elif fault=='extra_capture':source.capture('A');advance(source,1)
    refused(evaluate(direct,2 if fault in ('split_step_group','skip_capture') else 1))


@pytest.mark.parametrize('fault',('configuration','audit','world','versions','missing_marker','empty','partial','nonfinite','bad_pose','rejected'))
def test_unavailable_policy_input_latches_without_old_numeric_values(direct,monkeypatch,fault):
    source,_,policy,points=direct;candidate=None;state=None
    if fault=='configuration':monkeypatch.setattr(policy_module,'QUALIFICATIONS',())
    elif fault=='audit':policy._audit['audit_sha256']='0'*64
    elif fault=='world':policy._audit['world_frame_id']='other'
    elif fault=='versions':monkeypatch.setattr(policy_module,'VERSIONS',('unknown',)*3)
    elif fault=='missing_marker':candidate=('unavailable','required_landmarks_missing',None,b'{}',b'')
    elif fault in ('empty','partial'):
        candidate=('candidate','synthetic',np.eye(4),b'{}',points[:0 if fault=='empty' else 399999].tobytes())
    elif fault=='nonfinite':points[0,0]=np.nan
    elif fault=='bad_pose':candidate=('candidate','synthetic',np.full((4,4),np.nan),b'{}',points.tobytes())
    elif fault=='rejected':state='unavailable'
    first=evaluate(direct,candidate=candidate,state=state);refused(first)
    advance(source,1);again=evaluate(direct,1);refused(again)
    assert again.reason.startswith('stepped_policy_latched:')


@pytest.mark.parametrize('state',('unobservable_motion','unobservable_history'))
def test_rank_loss_cannot_be_repaired_by_later_reference_or_relabelled_rank(direct,state):
    source=direct[0];assert evaluate(direct).status=='experimental_support'
    advance(source,1);lost=evaluate(direct,1,state=state);refused(lost);assert lost.history_lost
    advance(source,2);good=evaluate(direct,2);refused(good);assert good.history_lost


@pytest.mark.parametrize('field,value',(('map_frame_id','other'),('camera_frame_id','other'),('clock_id','other'),
    ('localization_lifecycle_id','other'),('rgb_sha256','0'*64),('writer_trace_sha256','0'*64),('writer_trace_sha256',None)))
def test_current_capture_frame_and_localization_identity_are_enforced(direct,field,value):
    assert evaluate(direct).status=='experimental_support';advance(direct[0],1)
    refused(evaluate(direct,1,identity_changes={field:value}))


@pytest.mark.parametrize('boundary',(MIN_AXIAL_M,MAX_AXIAL_M))
def test_complete_cloud_domain_edge_and_next_float(direct,boundary):
    source,_,_,points=direct;points[0,2]=-boundary
    assert evaluate(direct).status=='experimental_support'
    advance(source,1);points[0,2]=-np.nextafter(boundary,-np.inf if boundary==MIN_AXIAL_M else np.inf)
    refused(evaluate(direct,1))


def test_packet_relabel_snapshot_age_and_unsupported_spatial_claims(direct):
    packet=evaluate(direct)
    assert json.loads(json.dumps(packet.snapshot(),allow_nan=False))==packet.snapshot()
    for changes in (dict(policy_id='unknown'),dict(qualification_report_sha256='0'*64),dict(qualification_stage=1),
        dict(qualification_stage=True),dict(scene_audit_sha256='0'*64),dict(translation_allowance_m=0.),
        dict(policy_id=STATIC_POLICY,qualification_report_sha256=STATIC_REPORT,qualification_stage=None)):
        with pytest.raises(ValueError):replace(packet,**changes)
    with pytest.raises(ValueError):packet.points_camera.setflags(write=True)
    for operation in ('free_sensing_volume','free_collision_volume','motion_clearance','first_visible_surface','floor','trajectory'):
        assert assess_empirical_map_request(packet,expected_identity=packet.identity,now_s=0.,operation=operation).status=='refused'
    for value in (packet.snapshot(),None):
        assert assess_empirical_map_request(value,expected_identity=packet.identity,now_s=0.,operation='occupied_surface').status=='refused'
    for stamp,uncertainty,positive in ((.010,0.,True),(float(np.nextafter(.010,np.inf)),0.,False),(.009,.002,False),(-.001,0.,False)):
        check=assess_empirical_map_request(packet,expected_identity=packet.identity,now_s=stamp,
            clock_uncertainty_s=uncertainty,operation='occupied_surface')
        assert (check.status=='experimental_surface_support')==positive
    assert assess_empirical_map_request(packet,expected_identity=packet.identity,now_s=0.,operation='occupied_surface',representation='collision').status=='refused'
    assert PoseMapUncertainty().check(packet.snapshot(),now=0.,max_age=.010,pose=np.eye(4),points=np.zeros((1,3)),
        camera_offset=.4,budget=.05,body_xy=np.zeros(2))=='pose_uncertainty_unavailable'


def test_packet_copy_cannot_erase_current_seed_discrepancy(direct):
    from scipy.spatial.transform import Rotation
    pose=np.eye(4);pose[0,3]=.025;pose[:3,:3]=Rotation.from_rotvec([0.,0.,.002]).as_matrix()
    packet=evaluate(direct,pose=pose)
    for changes in (dict(translation_allowance_m=.002),dict(attitude_allowance_rad=.0005)):
        with pytest.raises(ValueError,match='discrepancy'):replace(packet,**changes)


def test_packet_copy_cannot_change_full_capture_participation(direct):
    packet=evaluate(direct)
    extra=np.vstack([packet.points_camera,packet.points_camera[:1]]).astype('<f8').tobytes()
    with pytest.raises(ValueError,match='Complete finite qualified point domain'):replace(packet,_points_bytes=extra)


@pytest.mark.parametrize('fault',('replay','snapshot','missing_capture','source_reset','backend_reset','partial_failure','rank_loss'))
def test_opt_in_actual_adapter_failure_publication_never_reuses_positive_packet(recipe,synthetic_pixels,fake_estimator,monkeypatch,fault):
    xml,assets,_=recipe
    with OwnedCaptureSession(xml,CAMERAS,assets=assets,width=WIDTH,height=HEIGHT) as source:
        reference=SceneRGBDReference(source,xml,assets,CAMERAS,world_frame_id='connected-left-authored-v1')
        adapter=OwnedSLAMReference(reference,initial_pose=np.eye(4),empirical_policy=POLICY_ID)
        first_capture=source.capture('A');first=adapter.process_capture(first_capture)
        assert first.empirical.status=='experimental_support'
        assert first.registration_snapshot()['pose_sensor_empirical']==first.empirical.snapshot()
        monkeypatch.setattr('src.slam.slam_pipeline.align_surfaces',lambda *a,**k:SurfaceAlignment(np.eye(4),1.,0.,3 if fault=='rank_loss' else 6,1000))
        if fault=='replay':capture=first_capture
        elif fault=='snapshot':capture=first_capture.snapshot()
        elif fault=='missing_capture':capture=None
        else:
            if fault=='source_reset':source.reset()
            elif fault=='backend_reset':adapter._pipeline.reset()
            elif fault=='partial_failure':
                def fail(_):raise RuntimeError('injected post-tracking failure')
                monkeypatch.setattr(reference,'_compute_capture',fail)
            advance(source,1);capture=source.capture('A')
        result=adapter.process_capture(capture);refused(result.empirical)
        assert adapter._pipeline.registration_metrics['pose_sensor_empirical']['translation_allowance_m'] is None
        if fault=='rank_loss':
            assert result.empirical.history_lost
            monkeypatch.setattr('src.slam.slam_pipeline.align_surfaces',lambda *a,**k:SurfaceAlignment(np.eye(4),1.,0.,6,1000))
            advance(source,2);refused(adapter.process_capture(source.capture('A')).empirical)
        elif fault in ('replay','snapshot','missing_capture'):
            advance(source,1);good=adapter.process_capture(source.capture('A'))
            assert good.empirical.status=='experimental_support' and good.empirical.qualification_stage==1
