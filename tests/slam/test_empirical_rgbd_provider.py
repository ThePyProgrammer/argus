"""E27 contract boundaries with EXPLICITLY SYNTHETIC estimator/cloud premises.

These unit mocks establish software conformance, not source accuracy. The
separate actual-camera test exercises the unpatched producer/consumer chain.
"""
from dataclasses import asdict, replace
import math

import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from src.bridge.capture_session import CaptureBindingError, OwnedCaptureSession
from src.exploration.pose_uncertainty import PoseMapUncertainty
import src.slam.empirical_rgbd_provider as provider_module
from src.slam.empirical_rgbd_provider import (
    ExperimentalRGBDProvider, TrackedCameraPose, capture_identity, WORLD_FRAME,
    MIN_AXIAL_M, MAX_AXIAL_M, REFERENCE_TRANSLATION_M, REFERENCE_ATTITUDE_RAD,
)
from src.slam.pose_support import PoseChainSupport
from src.slam.scene_rgbd_reference import CAMERAS, WIDTH, HEIGHT, SceneRGBDReference
from src.slam.source_map_contract import current_source_map_handoff
from src.slam.empirical_map_contract import assess_empirical_map_request
from tests.bridge.test_capture_session import fake_renderer
from tests.slam.test_owned_rgb_reference_campaign import fixture
from tests.slam.test_scene_rgbd_campaign import CASES


@pytest.fixture(scope='module')
def recipe():
    return fixture(CASES[0][1], CASES[0][2])


def rank(state='seeded'):
    return PoseChainSupport(state=state, observed_at_s=0., observable_rank=0 if state == 'seeded' else 6)


@pytest.fixture
def setup(recipe, fake_renderer, monkeypatch):
    xml, assets, _ = recipe
    points = np.zeros((400000, 3)); points[:, 2] = -2.
    with OwnedCaptureSession(xml, CAMERAS, assets=assets, width=WIDTH, height=HEIGHT) as source:
        reference = SceneRGBDReference(source, xml, assets, CAMERAS, world_frame_id=WORLD_FRAME)
        calls = []
        def synthetic(exposure):
            # Verify provider computation also occurs inside the genuine source lock.
            with pytest.raises(CaptureBindingError, match='during_decision'):
                source.step()
            calls.append(exposure.capture_id)
            return 'candidate', 'synthetic_test_premise', tuple(map(tuple, np.eye(4))), b'{}', points.astype('<f8').tobytes()
        monkeypatch.setattr(reference, '_compute_capture', synthetic)
        yield source, reference, ExperimentalRGBDProvider(reference), points, calls


def tracked(frame, pose=None, **identity_changes):
    identity = replace(capture_identity(frame, localization_lifecycle_id='icp-test-uncertified'), **identity_changes)
    return TrackedCameraPose(identity, np.eye(4) if pose is None else pose,
                             'simulator_assisted_initial_pose_without_error_certificate')


def produce(setup, pose=None, support=None, **identity_changes):
    source, _, provider, _, _ = setup
    frame = source.capture('A')
    estimate = tracked(frame, pose, **identity_changes)
    return provider.evaluate(frame, estimate, rank() if support is None else support), estimate, frame


def assert_refused(result):
    assert result.status in ('unavailable', 'invalid') and not len(result.points_camera)
    assert result.translation_allowance_m is result.attitude_allowance_rad is result.surface_support_allowance_m is None
    assert result.estimated_world_from_camera is result.reference_world_from_camera is None
    with pytest.raises(ValueError): result.sensing_surface_samples()


def test_displaced_rotated_accepted_pose_gets_explicit_common_allowance_not_correction(setup):
    pose = np.eye(4); pose[:3, 3] = [3., 4., 0.]; pose[:3, :3] = Rotation.from_rotvec([0., 0., .2]).as_matrix()
    result, estimate, _ = produce(setup, pose, support=rank('observable'))
    assert result.status == 'experimental_support'
    assert result.translation_allowance_m == 5. + .002
    assert result.attitude_allowance_rad == pytest.approx(.2 + .0005)
    np.testing.assert_equal(result.estimated_world_from_camera, pose)
    world, radius = result.sensing_surface_samples()
    np.testing.assert_allclose(world[0], [3., 4., -2.], atol=1e-12)
    assert radius[0] == pytest.approx(5.002 + .0021002 + 4*math.sin(.2005/2))
    # Repeating identical correlated bias does not divide any allowance by count.
    again, _, _ = produce(setup, pose, support=rank('observable'))
    assert again.translation_allowance_m == result.translation_allowance_m
    assert again.attitude_allowance_rad == result.attitude_allowance_rad
    assert estimate.seed_provenance == result.seed_provenance and not result.snapshot()['seed_certified']


def test_off_axis_radius_uses_euclidean_range_and_pi_saturates(setup):
    setup[3][0] = [3., 0., -4.]
    result, _, _ = produce(setup)
    _, radii = result.sensing_surface_samples()
    assert radii[0] == pytest.approx(.002 + .0021002 + 10*math.sin(.0005/2))
    assert radii[0] > radii[1]
    pose = np.eye(4); pose[:3, :3] = Rotation.from_rotvec([math.pi, 0, 0]).as_matrix()
    at_pi, _, _ = produce(setup, pose)
    assert at_pi.attitude_allowance_rad == math.pi


def test_snapshots_old_adapters_and_certified_navigation_cannot_promote_packet(setup):
    result, estimate, _ = produce(setup)
    assert result.translation_allowance_m == REFERENCE_TRANSLATION_M
    assert result.attitude_allowance_rad == REFERENCE_ATTITUDE_RAD
    with pytest.raises(ValueError): result.points_camera.setflags(write=True)
    snap = result.snapshot()
    assert snap['kind'] == 'experimental_empirical_allowance' and not snap['operational_updates_allowed']
    assert snap['historical_map_bound_m'] is None and snap['point_measurement_bound_m'] is None
    assert not snap['first_visible_surface_verified'] and not snap['empty_space_verified']
    with pytest.raises(ValueError): current_source_map_handoff(result)
    assert PoseMapUncertainty().check(snap, now=0., max_age=.010, pose=np.eye(4),
        points=np.zeros((1,3)), camera_offset=.4, budget=.05, body_xy=np.zeros(2)) == 'pose_uncertainty_unavailable'
    assert assess_empirical_map_request(snap, expected_identity=estimate.identity, now_s=0., operation='occupied_surface').status == 'refused'
    # Routine typed-record copying must not detach source identity or zero the policy.
    for changes in (dict(identity=replace(estimate.identity,capture_id='other')),
                    dict(translation_allowance_m=0.),dict(attitude_allowance_rad=0.),
                    dict(surface_support_allowance_m=0.)):
        with pytest.raises(ValueError):replace(result,**changes)


@pytest.mark.parametrize('field,value', (
    ('source_id','other'),('lifecycle_id','other'),('capture_id','other'),('sequence',99),('epoch',9),
    ('robot_id','other'),('camera_id','B'),('configuration_sha256','0'*64),('rgb_sha256','0'*64),
    ('depth_sha256','0'*64),('clock_id','other'),('camera_frame_id','other'),('map_frame_id','other'),('observed_at_s',.001),
))
def test_estimate_identity_mismatch_refuses_before_reference(setup,field,value):
    result, _, frame = produce(setup, **{field:value})
    assert_refused(result)
    assert result.reason == 'estimate_capture_frame_or_clock_mismatch' and not setup[4]
    assert_refused(setup[2].evaluate(frame, tracked(frame), rank()))  # Failed decision consumed once.


@pytest.mark.parametrize('fault', ('snapshot','missing_pose','missing_rank','rejected_rank','stale_rank','replay','wrong_camera','stepped','reset'))
def test_missing_stale_replayed_or_wrong_capture_never_returns_previous_cloud(setup,fault):
    source, _, provider, _, _ = setup
    previous, _, old = produce(setup)
    frame = source.capture('A'); estimate = tracked(frame); support = rank()
    if fault == 'snapshot': frame = frame.snapshot()
    elif fault == 'missing_pose': estimate = None
    elif fault == 'missing_rank': support = None
    elif fault == 'rejected_rank': support = rank('unavailable')
    elif fault == 'stale_rank': support.observed_at_s = -.001
    elif fault == 'replay': frame = old
    elif fault == 'wrong_camera': frame = source.capture('B')
    elif fault == 'stepped': source.step()
    elif fault == 'reset': source.reset()
    assert_refused(provider.evaluate(frame,estimate,support))
    assert previous.status == 'experimental_support'


@pytest.mark.parametrize('state', ('unobservable_motion','unobservable_history'))
def test_permanent_rank_loss_survives_good_reference_rejection_and_source_reset(setup,state):
    bad, _, _ = produce(setup, support=rank(state))
    assert_refused(bad); assert bad.history_lost
    for support in (rank('observable'),rank('unavailable'),rank()):
        result, _, _ = produce(setup,support=support)
        assert_refused(result); assert result.history_lost and result.reason == 'pose_history_unobservable'
    source, _, provider, _, _ = setup; source.reset(); frame=source.capture('A')
    result=provider.evaluate(frame,tracked(frame),rank())
    assert_refused(result); assert result.history_lost


def test_localization_or_acquisition_lifecycle_change_is_not_a_history_reset(setup):
    produce(setup)
    changed, _, _ = produce(setup,localization_lifecycle_id='new-icp')
    assert_refused(changed)
    assert changed.reason == 'localization_or_acquisition_lifecycle_changed'
    restored, _, _ = produce(setup)
    assert_refused(restored)
    source, _, provider, _, _ = setup; source.reset(); frame=source.capture('A')
    assert_refused(provider.evaluate(frame,tracked(frame),rank()))


@pytest.mark.parametrize('boundary', (MIN_AXIAL_M, MAX_AXIAL_M))
def test_qualified_axial_boundary_is_inclusive_and_next_float_outside_is_refused(setup,boundary):
    setup[3][0,2] = -boundary
    positive, _, _ = produce(setup)
    assert positive.status == 'experimental_support'
    direction = -np.inf if boundary == MIN_AXIAL_M else np.inf
    setup[3][0,2] = -np.nextafter(boundary,direction)
    result, _, _ = produce(setup)
    assert_refused(result); assert result.reason == 'outside_qualified_full_cloud_domain'


@pytest.mark.parametrize('fault', ('missing_marker','empty','too_few','nonfinite','exception','config','audit','world','versions','new_epoch'))
def test_reference_cloud_policy_and_applicability_failures(setup,monkeypatch,fault):
    source, reference, provider, _, _ = setup
    if fault == 'missing_marker':
        monkeypatch.setattr(reference,'_compute_capture',lambda _:('unavailable','required_landmarks_missing',None,b'{}',b''))
    elif fault in ('empty','too_few','nonfinite'):
        points=np.zeros((0 if fault=='empty' else 2 if fault=='too_few' else 400000,3));points[:,2]=-2.
        if fault=='nonfinite':points[0,0]=np.nan
        monkeypatch.setattr(reference,'_compute_capture',lambda _:('candidate','synthetic',np.eye(4),b'{}',points.tobytes()))
    elif fault == 'exception':
        def fail(_):raise RuntimeError('synthetic encoder failure')
        monkeypatch.setattr(reference,'_compute_capture',fail)
    elif fault == 'config':monkeypatch.setattr(provider_module,'QUALIFICATIONS',())
    elif fault == 'audit':provider._audit['audit_sha256']='0'*64
    elif fault == 'world':provider._audit['world_frame_id']='other'
    elif fault == 'versions':monkeypatch.setattr(provider_module,'VERSIONS',('other','other','other'))
    elif fault == 'new_epoch':source.set_controls(np.zeros(source._model.nu))  # Test writer, no motion needed.
    result, _, _ = produce(setup)
    assert_refused(result)


@pytest.mark.parametrize('bad', (np.zeros((4,4)), np.full((4,4),np.nan), np.ones((3,3)), np.eye(4,dtype=bool)))
def test_bad_current_transform_is_invalid_at_interface(setup,bad):
    frame=setup[0].capture('A')
    with pytest.raises(ValueError):tracked(frame,bad)


def test_surface_consumer_preserves_occlusion_and_sensing_collision_distinction(setup):
    # Synthetic background samples at z=-2, with an unmodelled occluder at z=-1:
    # proximity to the background cannot distinguish that foreground condition.
    result, estimate, _ = produce(setup)
    for operation in ('first_visible_surface','free_sensing_volume','free_collision_volume','motion_clearance','ray_prefix','floor','trajectory'):
        check=assess_empirical_map_request(result,expected_identity=estimate.identity,now_s=0.,operation=operation)
        assert check.status=='refused'
    # A visual marker panel is deliberately non-colliding; no collision query may inherit its support.
    collision=assess_empirical_map_request(result,expected_identity=estimate.identity,now_s=0.,operation='occupied_surface',representation='collision')
    assert collision.status=='refused' and 'sensing_surface_is_not_collision_geometry' in collision.refusal_reasons
    positive=assess_empirical_map_request(result,expected_identity=estimate.identity,now_s=0.,operation='occupied_surface')
    assert positive.status=='experimental_surface_support'
    assert positive.identity==estimate.identity and positive.provider_lifecycle_id==result.provider_lifecycle_id
    assert positive.snapshot()['identity']==asdict(estimate.identity)
    assert not positive.snapshot()['occupied_volume_verified'] and not positive.snapshot()['empty_space_verified']


@pytest.mark.parametrize('now,uncertainty,allowed', (
    (0.,0.,True),(.010,0.,True),(0.,.010,True),(.005,.005,True),
    (float(np.nextafter(.010,np.inf)),0.,False),(0.,float(np.nextafter(.010,np.inf)),False),
    (-.001,0.,False),(.009,.002,False),(math.inf,0.,False),(0.,math.nan,False),(0.,True,False),
))
def test_consumer_exact_clock_budget_boundary(setup,now,uncertainty,allowed):
    result, estimate, _=produce(setup)
    check=assess_empirical_map_request(result,expected_identity=estimate.identity,now_s=now,
        clock_uncertainty_s=uncertainty,operation='occupied_surface')
    assert (check.status=='experimental_surface_support')==allowed


def test_consumer_incompatible_frames_and_reset_identity_are_refused(setup):
    result, estimate, _=produce(setup)
    for field in ('map_frame_id','camera_frame_id','clock_id','source_id','lifecycle_id','localization_lifecycle_id','capture_id'):
        expected=replace(estimate.identity,**{field:'different'})
        assert assess_empirical_map_request(result,expected_identity=expected,now_s=0.,operation='occupied_surface').status=='refused'
    assert assess_empirical_map_request(None,expected_identity=estimate.identity,now_s=0.,operation='occupied_surface').status=='refused'


@pytest.mark.parametrize('fault', ('changed_xml_bytes','different_world'))
def test_scene_consistency_alone_does_not_qualify_a_new_source(recipe,fake_renderer,fault):
    xml,assets,_=recipe
    if fault=='changed_xml_bytes':xml+=' '
    with OwnedCaptureSession(xml,CAMERAS,assets=assets,width=WIDTH,height=HEIGHT) as source:
        reference=SceneRGBDReference(source,xml,assets,CAMERAS,
            world_frame_id='unqualified-world' if fault=='different_world' else WORLD_FRAME)
        assert reference.audit_snapshot()['scene_reference_consistency_verified']
        frame=source.capture('A')
        result=ExperimentalRGBDProvider(reference).evaluate(frame,tracked(frame),rank())
        assert_refused(result)
        assert result.reason=='unqualified_source_or_reference_configuration'
