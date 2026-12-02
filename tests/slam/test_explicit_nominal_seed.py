"""Explicit nominal seed does not import simulator truth or an error bound."""
import numpy as np
import pytest

from src.bridge.sensor_types import CameraIntrinsics
from src.slam.slam_pipeline import SLAMPipeline
from src.slam.uncertainty import AUTHORED_SEED, DepthOnlyEvidenceProvider
from tests.slam.test_icp_motion import room_frame


class TruthMustNotBeRead:
    def copy(self):raise AssertionError('Simulator truth was read')


def test_nominal_seed_copy_rejection_reference_retention_and_reset():
    k=CameraIntrinsics.from_fov(96,72);initial=np.eye(4);initial[0,3]=.025
    pipeline=SLAMPipeline(k,cloud_config_key='1',initial_pose=initial,initial_pose_provenance=AUTHORED_SEED)
    initial[0,3]=9.
    def process(stamp,empty=False):
        frame=room_frame(np.eye(4),k,stamp,np.eye(4));frame.ground_truth_pose=TruthMustNotBeRead()
        if empty:frame.depth=None
        pose=pipeline.process_frame(frame)
        return pose,pipeline.registration_metrics['pose_sensor_uncertainty']
    pose,seed=process(0.)
    assert pose[0,3]==.025 and seed['seed_provenance']==AUTHORED_SEED
    _,rejected=process(.1,True)
    assert rejected['reference_at_s']==seed['reference_at_s']==0.
    _,good=process(.2)
    assert good['accepted_increments']==1 and good['reference_at_s']==.2
    assert good['kind']=='unavailable' and good['translation_bound_m'] is None
    old_identity=good['frame_id'];pipeline.reset();new_pose,new=process(0.)
    assert new_pose[0,3]==.025 and new['frame_id']!=old_identity and new['seed_provenance']==AUTHORED_SEED


@pytest.mark.parametrize('pose,provenance',(
    (np.eye(4),None),(None,AUTHORED_SEED),(np.eye(4),'certified'),
    (np.zeros((4,4)),AUTHORED_SEED),(np.eye(4,dtype=bool),AUTHORED_SEED),
    (np.full((4,4),np.nan),AUTHORED_SEED),(np.eye(3),AUTHORED_SEED),
))
def test_bad_or_unlabelled_explicit_seed_refuses(pose,provenance):
    with pytest.raises(ValueError):SLAMPipeline(CameraIntrinsics.from_fov(32,24),initial_pose=pose,initial_pose_provenance=provenance)


def test_seed_provenance_alone_cannot_claim_a_certificate():
    with pytest.raises(ValueError):DepthOnlyEvidenceProvider(seed_provenance='certified_seed')
