"""E26 newly reserved same-capture pose/full-depth empirical measurements."""
import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import time

import cv2
import mujoco
import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from scripts.check_go2_transfer_archive import exact_squared_triangle_distance,zero_tolerance_distances
from src.bridge.capture_session import OwnedCaptureSession
from src.bridge.sensor_types import CameraIntrinsics
from src.slam.mesh_surface_diagnostic import TriangleSurfaceIndex,compiled_sensing_reference
from src.slam.scene_rgbd_reference import CAMERAS,HEIGHT,WIDTH,SceneRGBDReference
from tests.slam.test_landmark_oblique_performance import cv_workers
from tests.slam.test_owned_rgb_reference_campaign import fixture


CASES=(('s-a',(-4.018,-1.988,.312),.017),('s-b',(-3.976,-2.026,.287),-.019),
       ('s-c',(-4.032,-2.006,.318),.026),('s-d',(-3.948,-1.983,.296),-.014))
BATCH=65536


@pytest.mark.timeout(600)
def test_frozen_scene_consistent_rgbd_campaign():
    folder=os.environ.get('ARGUS_SCENE_RGBD_ARTIFACTS')
    folder=None if folder is None else Path(folder)
    if folder:folder.mkdir(parents=True,exist_ok=False)
    started=time.perf_counter()
    report=dict(version='scene_consistent_rgbd_campaign_v1',criteria_revision='a28bdcc',
        observed_revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        artifact_complete=False,empirical_criteria_passed=False,operational_evidence_ready=False,
        limits=dict(translation_m=.002,attitude_rad=.0005,surface_witness_m=.0021002,
                    oracle_disagreement_m=1e-9,min_points=400000),
        domain=dict(width=WIDTH,height=HEIGHT,depth_resized=False,cloud_config_key='1',max_axial_m=10.),
        cases=[],controls=[],physics_steps=0,live_exploration_attempts=0,
        versions=dict(mujoco=mujoco.__version__,opencv=cv2.__version__,numpy=np.__version__),
        source_sha256={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (
            'src/bridge/capture_session.py','src/slam/scene_rgbd_reference.py','src/slam/owned_rgb_reference.py',
            'src/slam/depth_to_cloud.py','src/slam/mesh_surface_diagnostic.py',
            'scripts/check_go2_transfer_archive.py','tests/slam/test_scene_rgbd_campaign.py')})
    def save():
        if folder:(folder/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    save()
    workers=cv2.getNumThreads()
    with cv_workers(16):
        for name,position,yaw in CASES:
            row=dict(case=name,base_position_m=position,yaw_rad=yaw,status='incomplete',criteria_passed=False)
            report['cases'].append(row);save()
            try:
                setup_start=time.perf_counter()
                xml,assets,proposed=fixture(position,yaw)
                if folder:(folder/(name+'.xml')).write_text(xml,encoding='utf-8')
                row['asset_sha256']={k:hashlib.sha256(v).hexdigest() for k,v in sorted(assets.items())}
                with OwnedCaptureSession(xml,CAMERAS,assets=assets,width=WIDTH,height=HEIGHT) as source:
                    reference=SceneRGBDReference(source,xml,assets,CAMERAS,
                        world_frame_id='connected-left-authored-v1',proposed_survey=proposed)
                    row['wall_setup_and_scene_audit_s']=time.perf_counter()-setup_start
                    capture_start=time.perf_counter();capture=source.capture('A')
                    row['wall_capture_s']=time.perf_counter()-capture_start
                    compute_start=time.perf_counter();result=reference.evaluate(capture)
                    row['wall_joint_reference_and_cloud_s']=time.perf_counter()-compute_start
                    row.update(result=result.snapshot(),capture=capture.snapshot())
                    if folder:
                        np.savez_compressed(folder/(name+'-capture.npz'),rgb=capture.rgb,depth=capture.depth)
                        np.savez_compressed(folder/(name+'-points.npz'),points_camera=result.points_camera)
                    save()
                    if name==CASES[0][0]:
                        try:
                            SceneRGBDReference(source,xml,assets,CAMERAS,world_frame_id='connected-left-authored-v1',
                                proposed_survey={k:p+[6.,0.,0.] for k,p in proposed.items()})
                        except ValueError as error:
                            report['controls'].append(dict(name='six_metre_proposed_survey',passed=True,reason=str(error)))
                        else:report['controls'].append(dict(name='six_metre_proposed_survey',passed=False))
                        replay=reference.evaluate(capture)
                        report['controls'].append(dict(name='replay',passed=replay.reference.status=='invalid',
                            result=replay.snapshot(),capture_archive_label=name))
                        save()
                    if result.reference.status!='candidate':
                        row.update(status='unavailable',reason=result.reference.reason)
                        save();continue
                    # Separate scoring model/transform are created only after
                    # the owned estimator/cloud decision is already complete.
                    scoring_start=time.perf_counter()
                    model=mujoco.MjModel.from_xml_string(xml,assets);data=mujoco.MjData(model)
                    mujoco.mj_forward(model,data)
                    cam=model.camera('robot_a_cam').id
                    truth=np.eye(4);truth[:3,3]=data.cam_xpos[cam];truth[:3,:3]=data.cam_xmat[cam].reshape(3,3)
                    estimate=np.asarray(result.reference.candidate_pose)
                    translation=float(np.linalg.norm(estimate[:3,3]-truth[:3,3]))
                    attitude=float(Rotation.from_matrix(estimate[:3,:3].T@truth[:3,:3]).magnitude())
                    vertices,faces,owners,geometry=compiled_sensing_reference(model,data)
                    index=TriangleSurfaceIndex(vertices,faces,owners)
                    points=result.points_camera
                    n=len(points)
                    distances=np.empty(n);oracle=np.empty(n);primitive_ids=np.empty(n,dtype=np.int64)
                    for begin in range(0,n,BATCH):
                        end=min(begin+BATCH,n)
                        world=points[begin:end]@truth[:3,:3].T+truth[:3,3]
                        witness=index.witnesses(world)
                        distances[begin:end]=witness['distances_m'];primitive_ids[begin:end]=witness['primitive_ids']
                        oracle[begin:end]=zero_tolerance_distances(world,vertices[faces[witness['primitive_ids']]])
                    valid=np.isfinite(capture.depth)&(capture.depth>0)&(capture.depth<=10.)
                    oracle_delta=np.abs(oracle-distances)
                    chosen=sorted({0,n//2,n-1,int(np.argmax(distances)),int(np.argmax(oracle_delta))})
                    probes=[]
                    for i in chosen:
                        world=points[i]@truth[:3,:3].T+truth[:3,3]
                        exact=exact_squared_triangle_distance(world,vertices[faces[primitive_ids[i]]])
                        exact_distance=math.sqrt(float(exact))
                        probes.append(dict(index=i,exact_squared_distance=str(exact),
                            witness_disagreement_m=abs(float(distances[i])-exact_distance),
                            oracle_disagreement_m=abs(float(oracle[i])-exact_distance)))
                    failures=[]
                    if translation>.002:failures.append('translation_limit_exceeded')
                    if attitude>.0005:failures.append('attitude_limit_exceeded')
                    if n<400000 or n!=int(np.count_nonzero(valid)):failures.append('cloud_coverage_or_count_failed')
                    if np.max(distances)>.0021002:failures.append('surface_witness_limit_exceeded')
                    if np.max(oracle_delta)>1e-9 or any(max(p['witness_disagreement_m'],p['oracle_disagreement_m'])>1e-9 for p in probes):
                        failures.append('independent_oracle_disagreement')
                    row.update(status='complete',criteria_passed=not failures,failures=failures,
                        translation_error_m=translation,attitude_error_rad=attitude,admitted_points=n,
                        invalid_depth_pixels=int(np.count_nonzero(capture.depth==0)),
                        above_range_pixels=int(np.count_nonzero(capture.depth>10.)),
                        max_surface_witness_m=float(np.max(distances)),surface_exceedances=int(np.count_nonzero(distances>.0021002)),
                        p95_surface_witness_m=float(np.quantile(distances,.95)),p99_surface_witness_m=float(np.quantile(distances,.99)),
                        max_oracle_disagreement_m=float(np.max(oracle_delta)),exact_probes=probes,
                        reference_geoms=geometry,reference_vertices=len(vertices),reference_triangles=len(faces),
                        wall_offline_scoring_s=time.perf_counter()-scoring_start)
                    archive_start=time.perf_counter()
                    if folder:
                        mujoco.mj_saveModel(model,str(folder/(name+'.mjb')))
                        np.savez_compressed(folder/(name+'-scoring-reference.npz'),vertices=vertices,faces=faces,geom_ids=owners,
                            world_from_camera_truth=truth,qpos=data.qpos,qvel=data.qvel,simulation_time_s=data.time)
                        np.savez_compressed(folder/(name+'-scores.npz'),distances_m=distances,oracle_distances_m=oracle,
                                            primitive_ids=primitive_ids)
                    row['wall_scoring_archive_s']=time.perf_counter()-archive_start
                    save()
            except Exception as error:
                row.update(status='invalid',reason=type(error).__name__+':'+str(error));save()
    report['workers_restored']=cv2.getNumThreads()==workers
    report['artifact_complete']=len(report['cases'])==4 and all(r['status']=='complete' for r in report['cases'])
    report['empirical_criteria_passed']=report['artifact_complete'] and all(r['criteria_passed'] for r in report['cases'])
    report['controls_passed']=len(report['controls'])==2 and all(r['passed'] for r in report['controls'])
    report['elapsed_wall_s']=time.perf_counter()-started
    report['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    if folder:report['artifact_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(folder.iterdir()) if p.suffix in ('.npz','.mjb','.xml')}
    save()
    assert report['artifact_complete'],report['cases']
    assert report['controls_passed'] and report['workers_restored']
    assert not report['operational_evidence_ready']
