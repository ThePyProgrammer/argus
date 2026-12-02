"""Actual Go2/ICP/E29 -> source-bound sample storage and retained history.

Known qualified sequences are repeated for insertion validation, not new sensor
calibration, current-environment occupancy or live exploration evidence.
"""
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

import numpy as np
import pytest

from src.bridge.capture_session import CaptureBindingError, OwnedCaptureSession
from src.slam.empirical_surface_history import EmpiricalSurfaceMap, SurfaceHistoryUnavailable
from src.slam.owned_slam_reference import OwnedSLAMReference
from src.slam.scene_rgbd_reference import SceneRGBDReference, CAMERAS, WIDTH, HEIGHT
from src.slam.stepped_empirical_policy import POLICY_ID
from tests.slam.test_landmark_oblique_performance import cv_workers
from tests.slam.test_owned_rgb_reference_campaign import fixture
from tests.slam.test_stepped_owned_slam_campaign import CASES, nominal_biased_seed


@pytest.mark.timeout(420)
def test_actual_owned_packets_commit_surface_data_and_retained_history():
    destination=os.environ.get('ARGUS_SURFACE_HISTORY_ARTIFACTS')
    folder=None if destination is None else Path(destination)
    if folder:folder.mkdir(parents=True,exist_ok=False)
    start=time.perf_counter()
    report=dict(version='e30_actual_surface_history_handoff_v1',observed_revision=subprocess.check_output(
        ['git','rev-parse','HEAD'],text=True).strip(),sequences=[],controls=[],live_exploration_attempts=0,
        repeats_qualified_cases=True,new_reserved_calibration=False,operational_evidence_ready=False)
    def save():
        if folder:(folder/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    def archive_capture(label,capture,result):
        if folder:
            np.savez_compressed(folder/(label+'-capture.npz'),rgb=capture.rgb,depth=capture.depth)
            if result.independent is not None:
                np.savez_compressed(folder/(label+'-points.npz'),points_camera=result.independent.points_camera)
    save()
    with cv_workers(16):
        for name,_,position,yaw in CASES:
            xml,assets,_=fixture(position,yaw)
            if folder:(folder/(name+'.xml')).write_text(xml,encoding='utf-8')
            sequence=dict(id=name,insertions=[]);report['sequences'].append(sequence)
            with OwnedCaptureSession(xml,CAMERAS,assets=assets,width=WIDTH,height=HEIGHT) as source:
                reference=SceneRGBDReference(source,xml,assets,CAMERAS,world_frame_id='connected-left-authored-v1')
                adapter=OwnedSLAMReference(reference,initial_pose=nominal_biased_seed(position,yaw),empirical_policy=POLICY_ID)
                surface=EmpiricalSurfaceMap(map_frame_id='connected-left-authored-v1')
                prefix=[];previous_max=None;total_points=0
                for stage,count in enumerate((0,1,3,8)):
                    if stage==1:source.set_controls([0.,.9,-1.8]*8)
                    if count:source.step(count)
                    capture_start=time.perf_counter();capture=source.capture('A');capture_wall=time.perf_counter()-capture_start
                    result=adapter.process_capture(capture);packet=result.empirical
                    assert result.status=='processed' and packet.status=='experimental_support'
                    inserted=time.perf_counter()
                    outcome=surface.insert(packet,source=source,expected_identity=packet.identity)
                    insert_wall=time.perf_counter()-inserted
                    history=surface.history_snapshot();label=f'{name}-{stage}'
                    row=dict(id=label,capture=capture.snapshot(),observation=result.snapshot(),insertion=outcome.snapshot(),
                        history=history,wall_capture_s=capture_wall,wall_owned_processing_s=result.elapsed_wall_s,
                        wall_insertion_s=insert_wall)
                    sequence['insertions'].append(row);save();archive_capture(label,capture,result)
                    assert outcome.status=='committed',outcome.reason
                    assert history['entries'][:-1]==prefix and history['committed_revision']==stage+1
                    batch=surface.retained_batches()[-1];data=batch.samples;entry=outcome.entry
                    assert entry.identity==packet.identity and entry.map_id==surface.map_id
                    assert entry.provider_lifecycle_id==packet.provider_lifecycle_id
                    assert entry.policy_id==POLICY_ID and entry.qualification_stage==stage
                    assert len(data)==len(packet.points_camera)
                    pose=np.asarray(packet.estimated_world_from_camera)
                    expected=packet.points_camera@pose[:3,:3].T+pose[:3,3]
                    np.testing.assert_allclose(data[:,:3],expected,atol=1e-12,rtol=0)
                    radii=packet.translation_allowance_m+packet.surface_support_allowance_m+2*np.sqrt(
                        np.sum(packet.points_camera**2,axis=1))*np.sin(packet.attitude_allowance_rad/2)
                    np.testing.assert_allclose(data[:,3],radii,atol=1e-12,rtol=0)
                    maximum=float(data[:,3].max());previous_max=maximum if previous_max is None else max(previous_max,maximum)
                    assert history['retained_observation_support_allowance_m']==previous_max
                    total_points+=len(data)
                    assert history['retained_sample_count']==history['committed_sample_count']==total_points
                    assert history['storage_bytes']==total_points*32 and history['uncommitted_batch_count']==0
                    assert history['historical_map_bound_m'] is history['current_environment_map_bound_m'] is None
                    assert not history['scene_persistence_verified'] and not history['operational_updates_allowed']
                    with pytest.raises(ValueError):data.setflags(write=True)
                    if folder:
                        archive=time.perf_counter();np.savez_compressed(folder/(label+'-stored-samples.npz'),samples=data)
                        row['wall_sample_archive_s']=time.perf_counter()-archive
                    prefix=history['entries']
                    if stage==0:
                        duplicate=surface.insert(packet,source=source,expected_identity=packet.identity)
                        report['controls'].append(dict(id=name+'-duplicate',outcome=duplicate.snapshot(),history=surface.history_snapshot()))
                        assert duplicate.status=='refused' and surface.history_snapshot()==history
                        # Real stored batch followed by an injected map-writer exception:
                        # retain raw data, commit no ledger, and never claim rollback.
                        broken=EmpiricalSurfaceMap(map_frame_id='connected-left-authored-v1');write=broken._write_batch
                        def fail(batch):write(batch);raise RuntimeError('injected after actual sample write')
                        broken._write_batch=fail
                        failed=broken.insert(packet,source=source,expected_identity=packet.identity)
                        failed_history=broken.history_snapshot()
                        retry=broken.insert(packet,source=source,expected_identity=packet.identity)
                        report['controls'].append(dict(id=name+'-partial-write',capture_archive_label=label,
                            outcome=failed.snapshot(),retry=retry.snapshot(),history=failed_history))
                        assert failed.status==retry.status=='unavailable'
                        assert failed_history['committed_revision']==0 and failed_history['retained_sample_count']==len(data)
                        assert failed_history['retained_observation_support_allowance_m'] is None
                        assert failed_history['uncommitted_batch_count']==1 and broken.history_snapshot()==failed_history
                        with pytest.raises(SurfaceHistoryUnavailable):broken.retained_batches()
                        if folder:np.savez_compressed(folder/(name+'-partial-write-samples.npz'),samples=broken.diagnostic_batches()[0].samples)
                        del broken
                    save();print(label,'committed retained points',total_points,'support max',previous_max,flush=True)
                source.step();capture=source.capture('A');outside=adapter.process_capture(capture)
                before=surface.history_snapshot()
                refused=surface.insert(outside.empirical,source=source,expected_identity=outside.tracked.identity)
                report['controls'].append(dict(id=name+'-outside-protocol',capture=capture.snapshot(),
                    observation=outside.snapshot(),outcome=refused.snapshot(),history=surface.history_snapshot()))
                archive_capture(name+'-outside-protocol',capture,outside)
                assert refused.status=='refused' and surface.history_snapshot()==before
                sequence['final_history']=surface.history_snapshot();save()
    report['committed_insertions']=sum(len(s['insertions']) for s in report['sequences'])
    report['committed_points']=sum(s['final_history']['committed_sample_count'] for s in report['sequences'])
    report['complete']=report['committed_insertions']==8 and len(report['controls'])==6
    report['elapsed_wall_s']=time.perf_counter()-start
    report['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    if folder:report['artifact_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir() if p.suffix in ('.xml','.npz')}
    save();assert report['complete'] and not report['operational_evidence_ready']
