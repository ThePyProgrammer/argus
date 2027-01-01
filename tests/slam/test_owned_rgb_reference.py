"""E25 genuine owned transactions, algorithm faults and immutable context."""
from dataclasses import replace
import json

import numpy as np
import pytest

from src.bridge.sensor_types import CameraIntrinsics
from src.slam.landmark_reference import LandmarkCandidate
from src.slam.owned_rgb_reference import OwnedRGBReference
from tests.bridge.test_capture_session import fake_renderer, session


def surveyed():
    offsets=np.array([[-.2,.2,0],[.2,.2,0],[.2,-.2,0],[-.2,-.2,0]])
    return {20+i:offsets+np.array([x,y,z]) for i,(x,y,z) in enumerate(
        ((-.65,.65,-1.6),(.65,.65,-2.),(-.65,.10,-2.4),(.65,.10,-2.8)))}


def reference(source,**changes):
    kwargs=dict(robot_id='robot-A',camera_id='A',world_frame_id='authored-world',
        reference_artifact_id='authored-panels',expected_configuration_sha256=source.configuration_sha256)
    kwargs.update(changes)
    return OwnedRGBReference(source,surveyed(),CameraIntrinsics.from_fov(32,24),**kwargs)


def candidate():
    return LandmarkCandidate(np.eye(4),'candidate_only_missing_independent_error_envelopes',
        dict(observed_corners={str(i):[[1.,1.],[2.,1.],[2.,2.],[1.,2.]] for i in range(20,24)},
             detected_ids=list(range(20,24)),max_reprojection_px=0.))


@pytest.fixture
def fake_estimator(monkeypatch):
    calls=[]
    def estimate(rgb,survey,intrinsics,*,corner_method):
        calls.append(dict(shape=rgb.shape,survey=survey,intrinsics=intrinsics,method=corner_method))
        assert not rgb.flags.writeable
        return candidate()
    monkeypatch.setattr('src.slam.owned_rgb_reference.estimate_rgb',estimate)
    return calls


def assert_no_authority(result):
    snapshot=result.snapshot()
    assert snapshot['metric_status']=='unavailable'
    assert snapshot['translation_bound_m'] is snapshot['attitude_bound_rad'] is snapshot['point_measurement_bound_m'] is None
    assert not snapshot['operational_updates_allowed'] and not snapshot['seed_input_used']
    assert not snapshot['global_reference_identity_verified'] and not snapshot['gpu_pixel_freshness_verified']
    assert 'historical_map_bound_m' not in snapshot
    json.dumps(snapshot,allow_nan=False)
    from src.exploration.pose_uncertainty import PoseMapUncertainty
    assert PoseMapUncertainty().check(snapshot,now=0.,max_age=.010,pose=np.eye(4),
        points=np.empty((0,3)),camera_offset=.4,budget=.05,body_xy=np.zeros(2))=='pose_uncertainty_unavailable'
    from src.slam.source_map_contract import current_source_map_handoff
    with pytest.raises(ValueError):current_source_map_handoff(result)


def test_candidate_is_bound_to_exact_owned_exposure_and_spent_once(fake_renderer,fake_estimator):
    with session() as source:
        adapter=reference(source)
        frame=source.capture('A')
        result=adapter.evaluate(frame)
        assert result.status=='candidate' and result.binding.capture is frame
        assert result.binding.snapshot()['simulation_age_s']==0.
        assert result.binding.capture.depth_digest==frame.depth_digest
        assert len(fake_estimator)==1 and fake_estimator[0]['method']=='edge_lines_half_tls'
        assert_no_authority(result)
        assert adapter.evaluate(frame).status=='invalid'
        assert len(fake_estimator)==1


@pytest.mark.parametrize('fault',('none','serialized','wrong_camera','wrong_robot','forged','foreign','superseded','reset','step','controls','closed'))
def test_token_faults_refuse_before_decoding_and_never_return_previous_candidate(fake_renderer,fake_estimator,fault):
    with session() as source,session() as other:
        adapter=reference(source)
        good=adapter.evaluate(source.capture('A'))
        assert good.status=='candidate'
        frame=source.capture('A')
        if fault=='none':frame=None
        elif fault=='serialized':frame=frame.snapshot()
        elif fault=='wrong_camera':frame=source.capture('B')
        elif fault=='wrong_robot':frame=replace(frame,robot_id='robot-B')
        elif fault=='forged':frame=replace(frame)
        elif fault=='foreign':frame=other.capture('A')
        elif fault=='superseded':source.capture('A')
        elif fault=='reset':source.reset()
        elif fault=='step':source.step()
        elif fault=='controls':source.set_controls(np.empty(0))
        elif fault=='closed':source.close()
        result=adapter.evaluate(frame)
        assert result.status=='invalid' and result.candidate_pose is result.binding is None
        assert result.reason.startswith('capture_binding_refused:') and len(fake_estimator)==1
        assert_no_authority(result)


def test_wrong_caller_does_not_consume_other_camera_and_reset_allows_new_capture(fake_renderer,fake_estimator):
    with session() as source:
        adapter=reference(source)
        b=source.capture('B')
        assert adapter.evaluate(b).status=='invalid'
        own_b=source.decide(b,robot_id='robot-B',camera_id='B',consumer=lambda _: 'B-only')
        assert own_b.value=='B-only'
        source.reset()
        result=adapter.evaluate(source.capture('A'))
        assert result.status=='candidate'
        assert result.binding.capture.lifecycle_id!=b.lifecycle_id


@pytest.mark.parametrize('reason',('insufficient_distinct_landmarks','unknown_landmark_id','duplicate_landmark_id',
                                  'edge_refinement_unavailable','multiple_pnp_candidates'))
def test_algorithm_refusal_has_binding_spends_token_and_never_falls_back(fake_renderer,monkeypatch,reason):
    monkeypatch.setattr('src.slam.owned_rgb_reference.estimate_rgb',lambda *a,**k:LandmarkCandidate(None,reason))
    with session() as source:
        adapter=reference(source);frame=source.capture('A')
        result=adapter.evaluate(frame)
        assert result.status=='unavailable' and result.reason==reason
        assert result.binding.capture is frame and result.candidate_pose is None
        assert adapter.evaluate(frame).status=='invalid'
        assert_no_authority(result)


def test_three_marker_fit_is_unavailable_when_reference_requires_four(fake_renderer,monkeypatch):
    fitted=candidate();fitted.diagnostics['observed_corners'].pop('23')
    monkeypatch.setattr('src.slam.owned_rgb_reference.estimate_rgb',lambda *a,**k:fitted)
    with session() as source:
        result=reference(source).evaluate(source.capture('A'))
        assert result.status=='unavailable' and result.reason=='required_landmarks_missing'
        assert result.binding is not None and result.candidate_pose is None


def test_explicit_permitted_complete_sets_have_distinct_context_and_refuse_others(fake_renderer, monkeypatch):
    survey = surveyed()
    survey[24] = survey[20] + np.array([.65, -.45, -.60])
    allowed = [[20, 21, 22, 23, 24], [20, 22, 23, 24]]
    selected = [20, 22, 23, 24]
    calls = []

    def estimate(rgb, known, intrinsics, *, corner_method):
        calls.append(tuple(known))
        return LandmarkCandidate(np.eye(4), 'candidate', dict(observed_corners={str(identity):
            [[1.,1.],[2.,1.],[2.,2.],[1.,2.]] for identity in selected}))

    monkeypatch.setattr('src.slam.owned_rgb_reference.estimate_rgb', estimate)
    with session() as source:
        context = dict(robot_id='robot-A', camera_id='A', world_frame_id='authored-world',
                       reference_artifact_id='panels', expected_configuration_sha256=source.configuration_sha256)
        intrinsics = CameraIntrinsics.from_fov(32, 24)
        default = OwnedRGBReference(source, survey, intrinsics, **context)
        adapter = OwnedRGBReference(source, survey, intrinsics, permitted_marker_sets=allowed, **context)
        snapshot = adapter.context_snapshot()
        assert snapshot['required_marker_ids'] is None
        assert snapshot['permitted_marker_sets'] == [[20,21,22,23,24], [20,22,23,24]]
        assert snapshot['context_sha256'] != default.context_snapshot()['context_sha256']
        allowed[1].clear()
        assert default.evaluate(source.capture('A')).status == 'unavailable'
        good = adapter.evaluate(source.capture('A'))
        assert good.status == 'candidate'
        assert_no_authority(good)
        selected[:] = [20,21,22,23,24]
        assert adapter.evaluate(source.capture('A')).status == 'candidate'
        for ids in ([20,21,22,24], [20,22,23], [20,22,23,49]):
            selected[:] = ids
            result = adapter.evaluate(source.capture('A'))
            assert result.status == 'unavailable' and result.reason == 'landmark_set_not_permitted'
            assert result.candidate_pose is None and result.binding is not None
        assert len(calls) == 6 and all(call == (20,21,22,23,24) for call in calls)
        for invalid in ([], [[20,21,22]], [[20,21,22,49]], [[20,20,22,23]],
                        [[20,21,22,23], [23,22,21,20]]):
            with pytest.raises(ValueError):
                OwnedRGBReference(source, survey, intrinsics, permitted_marker_sets=invalid, **context)


@pytest.mark.parametrize('fault',('exception','nan_pose','mirror_pose','nan_diagnostic','wrong_output','bad_corners','off_image'))
def test_malformed_or_throwing_estimator_is_invalid_and_still_spends_token(fake_renderer,monkeypatch,fault):
    def estimate(*args,**kwargs):
        if fault=='exception':raise RuntimeError('deliberate consumer failure')
        if fault=='wrong_output':return {}
        value=candidate()
        if fault=='nan_pose':value.pose[0,3]=np.nan
        elif fault=='mirror_pose':value.pose[0,0]=-1.
        elif fault=='nan_diagnostic':value.diagnostics['error']=np.inf
        elif fault=='bad_corners':value.diagnostics['observed_corners']['20']=[[1.,1.]]
        elif fault=='off_image':value.diagnostics['observed_corners']['20'][0][0]=32.
        return value
    monkeypatch.setattr('src.slam.owned_rgb_reference.estimate_rgb',estimate)
    with session() as source:
        adapter=reference(source);frame=source.capture('A');result=adapter.evaluate(frame)
        assert result.status=='invalid' and result.candidate_pose is result.binding is None
        assert result.reason.startswith('reference_estimation_failed:')
        assert adapter.evaluate(frame).reason.startswith('capture_binding_refused:')
        assert_no_authority(result)


def test_caller_mutation_cannot_change_context_or_returned_snapshots(fake_renderer,fake_estimator):
    with session() as source:
        survey=surveyed();camera=CameraIntrinsics.from_fov(32,24)
        adapter=OwnedRGBReference(source,survey,camera,robot_id='robot-A',camera_id='A',world_frame_id='world',
            reference_artifact_id='authored',expected_configuration_sha256=source.configuration_sha256)
        before=adapter.context_snapshot()
        survey[20][:]=np.nan;survey.clear();camera.fx=1.;camera.width=1
        result=adapter.evaluate(source.capture('A'))
        assert result.status=='candidate'
        assert fake_estimator[0]['intrinsics'].width==32
        assert np.isfinite(fake_estimator[0]['survey'][20]).all()
        snapshot=result.snapshot();snapshot['reference_context']['marker_corners_world_m'].clear()
        snapshot['candidate_world_from_camera'][0][3]=99.
        assert adapter.context_snapshot()==before
        assert result.snapshot()['candidate_world_from_camera'][0][3]==0.


@pytest.mark.parametrize('change',({'expected_configuration_sha256':'0'*64},{'world_frame_id':''},{'camera_id':''},{'reference_artifact_id':''}))
def test_missing_or_incompatible_reference_context_is_refused(fake_renderer,change):
    with session() as source:
        with pytest.raises(ValueError):reference(source,**change)


def test_capture_resolution_mismatch_is_invalid_before_estimator(fake_renderer,fake_estimator):
    with session() as source:
        adapter=OwnedRGBReference(source,surveyed(),CameraIntrinsics.from_fov(64,48),
            robot_id='robot-A',camera_id='A',world_frame_id='world',reference_artifact_id='authored',
            expected_configuration_sha256=source.configuration_sha256)
        result=adapter.evaluate(source.capture('A'))
        assert result.status=='invalid' and 'dimensions_mismatch' in result.reason
        assert not fake_estimator
