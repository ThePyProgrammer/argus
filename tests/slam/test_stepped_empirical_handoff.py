"""Unpatched E29 Go2/actual ICP -> allowance -> map-preflight integration.

Repeats the eight E28 qualified observations; no new reserved calibration or
mesh-scoring trial. Extra captures are explicit out-of-protocol refusal controls.
"""
import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import time

import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from src.bridge.capture_session import OwnedCaptureSession
from src.slam.empirical_map_contract import assess_empirical_map_request
from src.slam.owned_slam_reference import OwnedSLAMReference
from src.slam.scene_rgbd_reference import SceneRGBDReference, CAMERAS, WIDTH, HEIGHT
from src.slam.stepped_empirical_policy import POLICY_ID, REPORT_SHA256
from tests.slam.test_landmark_oblique_performance import cv_workers
from tests.slam.test_owned_rgb_reference_campaign import fixture
from tests.slam.test_stepped_owned_slam_campaign import CASES, nominal_biased_seed


@pytest.mark.timeout(300)
def test_actual_stepped_go2_allowances_reach_experimental_map_consumer():
    destination=os.environ.get('ARGUS_STEPPED_POLICY_ARTIFACTS')
    folder=None if destination is None else Path(destination)
    if folder:folder.mkdir(parents=True,exist_ok=False)
    start=time.perf_counter()
    report=dict(version='e29_actual_stepped_empirical_handoff_v1',policy_id=POLICY_ID,
        qualification_report_sha256=REPORT_SHA256,
        observed_revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        repeats_qualified_cases=True,new_reserved_calibration=False,live_exploration_attempts=0,
        positive_observations=[],controls=[],operational_evidence_ready=False)
    def save():
        if folder:(folder/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    def archive(label,capture,result):
        if folder:
            np.savez_compressed(folder/(label+'-capture.npz'),rgb=capture.rgb,depth=capture.depth)
            if result.independent is not None:
                np.savez_compressed(folder/(label+'-points.npz'),points_camera=result.independent.points_camera)
    save()
    with cv_workers(16):
        for name,_,position,yaw in CASES:
            xml,assets,_=fixture(position,yaw)
            if folder:(folder/(name+'.xml')).write_text(xml,encoding='utf-8')
            with OwnedCaptureSession(xml,CAMERAS,assets=assets,width=WIDTH,height=HEIGHT) as source:
                reference=SceneRGBDReference(source,xml,assets,CAMERAS,world_frame_id='connected-left-authored-v1')
                adapter=OwnedSLAMReference(reference,initial_pose=nominal_biased_seed(position,yaw),empirical_policy=POLICY_ID)
                for stage,count in enumerate((0,1,3,8)):
                    if stage==1:source.set_controls([0.,.9,-1.8]*8)
                    if count:source.step(count)
                    captured=time.perf_counter();capture=source.capture('A');capture_wall=time.perf_counter()-captured
                    evaluated=time.perf_counter();result=adapter.process_capture(capture);process_wall=time.perf_counter()-evaluated
                    packet=result.empirical
                    row=dict(id=f'{name}-{stage}',capture=capture.snapshot(),result=result.snapshot(),
                        wall_capture_s=capture_wall,wall_processing_s=process_wall)
                    report['positive_observations'].append(row);save();archive(row['id'],capture,result)
                    assert result.status=='processed' and packet.status=='experimental_support',result.reason
                    assert packet.binding is result.independent.reference.binding and packet.binding.capture is capture
                    assert packet.qualification_stage==stage
                    assert result.registration_snapshot()['pose_sensor_empirical']==packet.snapshot()
                    assert adapter._pipeline.registration_metrics['pose_sensor_empirical']==packet.snapshot()
                    assert packet.seed_provenance=='authored_nominal_initial_pose_without_error_certificate'
                    np.testing.assert_array_equal(packet.estimated_world_from_camera,result.tracked.world_from_camera)
                    np.testing.assert_array_equal(packet.points_camera,result.independent.points_camera)
                    assert len(packet.points_camera)==int(np.count_nonzero(np.isfinite(capture.depth)&(capture.depth>0)&(capture.depth<=10)))
                    estimate=np.asarray(packet.estimated_world_from_camera);independent=np.asarray(packet.reference_world_from_camera)
                    expected_t=float(np.linalg.norm(estimate[:3,3]-independent[:3,3]))+.002
                    expected_a=min(math.pi,float(Rotation.from_matrix(estimate[:3,:3].T@independent[:3,:3]).magnitude())+.0005)
                    assert packet.translation_allowance_m==expected_t
                    assert abs(packet.attitude_allowance_rad-expected_a)<1e-12
                    # The biased seed must remain visible rather than replaced or averaged.
                    assert packet.translation_allowance_m>.025 and packet.attitude_allowance_rad>.002
                    check=assess_empirical_map_request(packet,expected_identity=result.tracked.identity,
                        now_s=capture.simulation_time_s,operation='occupied_surface')
                    row['map_preflight']=check.snapshot()
                    assert check.status=='experimental_surface_support'
                    assert check.policy_id==POLICY_ID and check.qualification_report_sha256==REPORT_SHA256
                    assert check.qualification_stage==stage
                    materialized=time.perf_counter();world,radius=packet.sensing_surface_samples()
                    np.testing.assert_allclose(world,packet.points_camera@estimate[:3,:3].T+estimate[:3,3],atol=1e-12,rtol=0)
                    expected=expected_t+.0021002+2*np.sqrt(np.sum(packet.points_camera**2,axis=1))*np.sin(expected_a/2)
                    np.testing.assert_allclose(radius,expected,atol=1e-11,rtol=0)
                    row.update(point_count=len(world),min_support_radius_m=float(radius.min()),max_support_radius_m=float(radius.max()),
                        wall_support_check_s=time.perf_counter()-materialized)
                    for operation in ('free_sensing_volume','free_collision_volume','motion_clearance'):
                        assert assess_empirical_map_request(packet,expected_identity=packet.identity,
                            now_s=capture.simulation_time_s,operation=operation).status=='refused'
                    assert packet.snapshot()['historical_map_bound_m'] is None and not check.snapshot()['operational_updates_allowed']
                    if stage==0:
                        replay=adapter.process_capture(capture)
                        report['controls'].append(dict(id=name+'-replay',capture_archive_label=row['id'],result=replay.snapshot()))
                        assert replay.status=='invalid' and replay.empirical.status=='invalid'
                        assert replay.empirical.translation_allowance_m is None and len(replay.empirical.points_camera)==0
                    save();print(row['id'],'positive actual allowance and experimental surface handoff',flush=True)
                source.step();capture=source.capture('A');outside=adapter.process_capture(capture)
                report['controls'].append(dict(id=name+'-after-protocol',capture=capture.snapshot(),result=outside.snapshot()))
                archive(name+'-after-protocol',capture,outside);save()
                assert outside.empirical.status=='unavailable' and len(outside.empirical.points_camera)==0
                assert outside.empirical.reason=='qualified_stepped_protocol_exhausted'
    report['positive_handoff_complete']=len(report['positive_observations'])==8 and all(
        r['map_preflight']['status']=='experimental_surface_support' for r in report['positive_observations'])
    report['refusal_controls_complete']=len(report['controls'])==4
    report['elapsed_wall_s']=time.perf_counter()-start
    report['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    if folder:report['artifact_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir() if p.suffix in ('.xml','.npz')}
    save();assert report['positive_handoff_complete'] and report['refusal_controls_complete']
