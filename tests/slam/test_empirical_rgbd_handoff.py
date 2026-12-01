"""Unpatched simulated Go2 capture -> experimental provider -> map consumer.

Reuses one previously qualified E26 scene: interface verification, not new
reserved calibration, production SLAM integration or a live exploration trial.
The caller estimate is an explicit test premise, never simulator scoring truth.
"""
from dataclasses import asdict
import datetime
import json
import os
from pathlib import Path
import time

import numpy as np
import pytest

from src.bridge.capture_session import OwnedCaptureSession
from src.slam.empirical_rgbd_provider import (
    ExperimentalRGBDProvider, TrackedCameraPose, capture_identity, WORLD_FRAME,
    QUALIFICATIONS, REPORT_SHA256,
)
from src.slam.pose_support import PoseChainSupport
from src.slam.scene_rgbd_reference import SceneRGBDReference, CAMERAS, WIDTH, HEIGHT
from src.slam.empirical_map_contract import assess_empirical_map_request
from tests.slam.test_landmark_oblique_performance import cv_workers
from tests.slam.test_owned_rgb_reference_campaign import fixture
from tests.slam.test_scene_rgbd_campaign import CASES


@pytest.mark.timeout(180)
def test_actual_owned_go2_capture_has_positive_experimental_surface_handoff():
    folder=os.environ.get('ARGUS_EMPIRICAL_PROVIDER_ARTIFACTS')
    folder=None if folder is None else Path(folder)
    if folder:folder.mkdir(parents=True,exist_ok=False)
    start=time.perf_counter()
    xml,assets,_=fixture(CASES[0][1],CASES[0][2])
    with cv_workers(16), OwnedCaptureSession(xml,CAMERAS,assets=assets,width=WIDTH,height=HEIGHT) as source:
        reference=SceneRGBDReference(source,xml,assets,CAMERAS,world_frame_id=WORLD_FRAME)
        assert (source.configuration_sha256,reference.audit_snapshot()['audit_sha256'])==QUALIFICATIONS[0]
        provider=ExperimentalRGBDProvider(reference)
        captured=time.perf_counter();frame=source.capture('A');capture_wall=time.perf_counter()-captured
        # Illustrative current tracking estimate. No mjData/camera truth is read.
        pose=np.eye(4);pose[:3,3]=[-4.,-2.,.3]
        estimate=TrackedCameraPose(capture_identity(frame,localization_lifecycle_id='uncertified-test-tracker'),
            pose,'simulator_assisted_initial_pose_without_error_certificate')
        rank=PoseChainSupport();rank.update(0.,accepted=True,rank=0,seeded=True)
        evaluated=time.perf_counter();result=provider.evaluate(frame,estimate,rank);provider_wall=time.perf_counter()-evaluated
        check=assess_empirical_map_request(result,expected_identity=estimate.identity,now_s=0.,operation='occupied_surface')
        report=dict(version='e27_actual_go2_provider_handoff_v1',qualification_report_sha256=REPORT_SHA256,
            test_premise='caller_estimate_and_seeded_rank_not_independent_accuracy_evidence',
            physics_steps=0,live_exploration_attempts=0,source_capture=frame.snapshot(),
            rank_premise=rank.snapshot(),result=result.snapshot(),map_consumer=check.snapshot(),
            wall_capture_s=capture_wall,wall_provider_s=provider_wall)
        if result.status=='experimental_support':
            sampled=time.perf_counter();world,radii=result.sensing_surface_samples()
            report.update(wall_support_materialization_s=time.perf_counter()-sampled,
                min_support_radius_m=float(radii.min()),max_support_radius_m=float(radii.max()),
                point_count=len(world),all_support_values_finite=bool(np.isfinite(world).all() and np.isfinite(radii).all()))
            # Independently recompute every radius from the returned immutable inputs.
            t=np.asarray(result.reference_world_from_camera)
            expected_translation=float(np.linalg.norm(pose[:3,3]-t[:3,3]))+.002
            assert result.translation_allowance_m==expected_translation
            np.testing.assert_allclose(world,result.points_camera@pose[:3,:3].T+pose[:3,3],atol=1e-12,rtol=0)
            np.testing.assert_allclose(radii,expected_translation+.0021002+
                2*np.sqrt(np.sum(result.points_camera**2,axis=1))*np.sin(result.attitude_allowance_rad/2),atol=1e-12,rtol=0)
            np.testing.assert_array_equal(result.estimated_world_from_camera,pose)
        replay=provider.evaluate(frame,estimate,rank)
        report['replay']=replay.snapshot()
        report['elapsed_wall_s']=time.perf_counter()-start
        report['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
        if folder:
            (folder/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
            (folder/'scene.xml').write_text(xml,encoding='utf-8')
            np.savez_compressed(folder/'capture.npz',rgb=frame.rgb,depth=frame.depth)
        assert result.status=='experimental_support',result.reason
        assert check.status=='experimental_surface_support'
        assert len(result.points_camera)==2342961
        assert result.binding.capture is frame and result.identity==estimate.identity
        assert replay.status=='invalid' and len(replay.points_camera)==0
        for operation in ('free_sensing_volume','free_collision_volume','motion_clearance'):
            assert assess_empirical_map_request(result,expected_identity=estimate.identity,now_s=0.,operation=operation).status=='refused'
        assert not result.snapshot()['operational_updates_allowed']
