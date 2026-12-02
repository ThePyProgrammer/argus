"""E28 frozen stepped-camera/actual-ICP qualification, not live exploration.

Research criteria and tracker availability are reported separately from software
artifact completion. No reference or scoring truth corrects the tracker seed.
"""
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

from scripts.check_go2_transfer_archive import exact_squared_triangle_distance, zero_tolerance_distances
from src.bridge.capture_session import OwnedCaptureSession
from src.bridge.sensor_types import STANDING_QPOS
from src.slam.empirical_rgbd_provider import MIN_AXIAL_M, MAX_AXIAL_M, WORLD_FRAME
from src.slam.mesh_surface_diagnostic import TriangleSurfaceIndex, compiled_sensing_reference
from src.slam.owned_slam_reference import OwnedSLAMReference, nominal_camera_mount
from src.slam.scene_rgbd_reference import SceneRGBDReference, CAMERAS, WIDTH, HEIGHT
from tests.bridge.test_capture_writer_trace import root_digest, append
from tests.slam.test_landmark_oblique_performance import cv_workers
from tests.slam.test_owned_rgb_reference_campaign import fixture


CASES=(('step-d','development',(-4.012,-1.996,.305),.013),
       ('step-h','reserved',(-3.984,-2.019,.308),-.018))
STEPS=(0,1,3,8)
BATCH=65536


def nominal_biased_seed(position,yaw):
    base=np.eye(4);base[:3,:3]=Rotation.from_rotvec([0.,0.,yaw]).as_matrix();base[:3,3]=position
    seed=base@nominal_camera_mount()
    seed[0,3]+=.025
    seed[:3,:3]=Rotation.from_rotvec([0.,0.,.002]).as_matrix()@seed[:3,:3]
    return seed


@pytest.mark.timeout(1200)
def test_frozen_stepped_owned_go2_actual_slam_campaign():
    destination=os.environ.get('ARGUS_STEPPED_SLAM_ARTIFACTS')
    folder=None if destination is None else Path(destination)
    if folder:folder.mkdir(parents=True,exist_ok=False)
    started=time.perf_counter()
    report=dict(version='stepped_owned_go2_slam_qualification_v1',criteria_revision='ed31b8760bed39e4463564311e51a71ffaf01c81',
        observed_revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        artifact_complete=False,empirical_criteria_passed=False,operational_evidence_ready=False,
        empirical_policy_extended=False,live_exploration_attempts=0,
        limits=dict(translation_m=.002,attitude_rad=.0005,surface_witness_m=.0021002,
                    oracle_disagreement_m=1e-9,min_points=400000,motion_translation_m=.001,motion_attitude_rad=.0005),
        versions=dict(mujoco=mujoco.__version__,opencv=cv2.__version__,numpy=np.__version__),
        sequences=[],source_sha256={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (
            'src/bridge/capture_session.py','src/slam/slam_pipeline.py','src/slam/uncertainty.py',
            'src/slam/owned_slam_reference.py','src/slam/scene_rgbd_reference.py',
            'src/slam/landmark_reference.py','src/slam/depth_to_cloud.py','src/slam/mesh_surface_diagnostic.py',
            'scripts/check_go2_transfer_archive.py','tests/slam/test_stepped_owned_slam_campaign.py')})
    def save():
        if folder:(folder/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    save()
    workers=cv2.getNumThreads()
    with cv_workers(16):
        for name,role,position,yaw in CASES:
            sequence=dict(id=name,role=role,initial_base_position_m=position,initial_base_yaw_rad=yaw,
                status='incomplete',frames=[],physics_steps=0,commands=[])
            report['sequences'].append(sequence);save()
            try:
                xml,assets,_=fixture(position,yaw)
                if folder:(folder/(name+'.xml')).write_text(xml,encoding='utf-8')
                records=[]
                with OwnedCaptureSession(xml,CAMERAS,assets=assets,width=WIDTH,height=HEIGHT) as source:
                    reference=SceneRGBDReference(source,xml,assets,CAMERAS,world_frame_id=WORLD_FRAME)
                    seed=nominal_biased_seed(position,yaw)
                    adapter=OwnedSLAMReference(reference,initial_pose=seed)
                    sequence.update(configuration_sha256=source.configuration_sha256,
                        scene_audit=reference.audit_snapshot(),initial_tracker_seed=seed.tolist(),
                        assets_sha256={k:hashlib.sha256(v).hexdigest() for k,v in sorted(assets.items())})
                    expected_trace=root_digest(source.configuration_sha256)
                    for index,count in enumerate(STEPS):
                        events=[]
                        if index==1:
                            controls=np.tile(STANDING_QPOS,2).tolist()
                            source.set_controls(controls);events.append(dict(operation='set_controls',values=controls))
                        if count:
                            source.step(count);events.append(dict(operation='step',count=count))
                            sequence['physics_steps']+=count
                        for event in events:expected_trace=append(expected_trace,event)
                        sequence['commands'].extend(events)
                        capture_start=time.perf_counter();capture=source.capture('A');capture_wall=time.perf_counter()-capture_start
                        assert capture.writer_trace_sha256==expected_trace
                        process_start=time.perf_counter();observation=adapter.process_capture(capture);process_wall=time.perf_counter()-process_start
                        valid=np.isfinite(capture.depth)&(capture.depth>0)&(capture.depth<=10.)
                        label=f'{name}-{index}'
                        row=dict(id=label,index=index,status='captured',criteria_passed=False,
                            preceding_commands=events,capture=capture.snapshot(),observation=observation.snapshot(),
                            mask_points=int(np.count_nonzero(valid)),invalid_depth_pixels=int(np.count_nonzero(capture.depth==0)),
                            above_range_pixels=int(np.count_nonzero(capture.depth>10.)),
                            wall_capture_s=capture_wall,wall_processing_s=process_wall)
                        sequence['frames'].append(row)
                        if folder:
                            archive=time.perf_counter()
                            np.savez_compressed(folder/(label+'-capture.npz'),rgb=capture.rgb,depth=capture.depth)
                            if observation.independent is not None:
                                np.savez_compressed(folder/(label+'-points.npz'),points_camera=observation.independent.points_camera)
                            row['wall_capture_archive_s']=time.perf_counter()-archive
                        records.append((observation,row));save()
                        print(label,'owned tracker/reference processing:',observation.status,flush=True)
                # This separate model and its pose/joint state are created only
                # AFTER every owned estimator result in the sequence is frozen.
                model=mujoco.MjModel.from_xml_string(xml,assets);data=mujoco.MjData(model);mujoco.mj_forward(model,data)
                sequence['diagnostic_timestep_s']=float(model.opt.timestep)
                if folder:mujoco.mj_saveModel(model,str(folder/(name+'.mjb')))
                initial_truth=None
                for observation,row in records:
                    for event in row['preceding_commands']:
                        if event['operation']=='set_controls':data.ctrl[:]=event['values']
                        else:
                            for _ in range(event['count']):mujoco.mj_step(model,data)
                            mujoco.mj_forward(model,data)
                    assert float(data.time)==row['capture']['simulation_time_s']
                    camera=model.camera('robot_a_cam').id
                    truth=np.eye(4);truth[:3,3]=data.cam_xpos[camera];truth[:3,:3]=data.cam_xmat[camera].reshape(3,3)
                    if initial_truth is None:initial_truth=truth.copy()
                    motion_m=float(np.linalg.norm(truth[:3,3]-initial_truth[:3,3]))
                    motion_rad=float(Rotation.from_matrix(initial_truth[:3,:3].T@truth[:3,:3]).magnitude())
                    row.update(camera_motion_from_bootstrap_m=motion_m,camera_motion_from_bootstrap_rad=motion_rad)
                    if folder:
                        np.savez_compressed(folder/(row['id']+'-diagnostic-state.npz'),
                            world_from_camera_truth=truth,qpos=data.qpos,qvel=data.qvel,
                            simulation_time_s=data.time,timestep_s=model.opt.timestep)
                    if observation.status!='processed' or observation.independent.reference.status!='candidate':
                        row.update(status='complete',failures=['tracker_or_independent_candidate_unavailable'],criteria_passed=False)
                        save();continue
                    score_start=time.perf_counter();candidate=np.asarray(observation.independent.reference.candidate_pose)
                    translation=float(np.linalg.norm(candidate[:3,3]-truth[:3,3]))
                    attitude=float(Rotation.from_matrix(candidate[:3,:3].T@truth[:3,:3]).magnitude())
                    tracked=np.asarray(observation.tracked.world_from_camera)
                    tracking_translation=float(np.linalg.norm(tracked[:3,3]-truth[:3,3]))
                    tracking_attitude=float(Rotation.from_matrix(tracked[:3,:3].T@truth[:3,:3]).magnitude())
                    vertices,faces,owners,geometry=compiled_sensing_reference(model,data)
                    index=TriangleSurfaceIndex(vertices,faces,owners)
                    points=observation.independent.points_camera;n=len(points)
                    distances=np.empty(n);oracle=np.empty(n);primitive_ids=np.empty(n,dtype=np.int64)
                    for begin in range(0,n,BATCH):
                        end=min(n,begin+BATCH);world=points[begin:end]@truth[:3,:3].T+truth[:3,3]
                        witness=index.witnesses(world);ids=witness['primitive_ids']
                        distances[begin:end]=witness['distances_m'];primitive_ids[begin:end]=ids
                        oracle[begin:end]=zero_tolerance_distances(world,vertices[faces[ids]])
                    delta=np.abs(distances-oracle)
                    probes=[]
                    for i in sorted({0,n//2,n-1,int(np.argmax(distances)),int(np.argmax(delta))}):
                        world=points[i]@truth[:3,:3].T+truth[:3,3]
                        exact=exact_squared_triangle_distance(world,vertices[faces[primitive_ids[i]]])
                        value=math.sqrt(float(exact))
                        probes.append(dict(index=i,exact_squared_distance=str(exact),
                            witness_disagreement_m=abs(float(distances[i])-value),
                            oracle_disagreement_m=abs(float(oracle[i])-value)))
                    failures=[]
                    if translation>.002:failures.append('reference_translation_limit_exceeded')
                    if attitude>.0005:failures.append('reference_attitude_limit_exceeded')
                    if n<400000 or n!=row['mask_points']:failures.append('cloud_count_or_participation_failed')
                    if np.max(distances)>.0021002:failures.append('surface_witness_limit_exceeded')
                    if np.max(delta)>1e-9 or any(max(p['witness_disagreement_m'],p['oracle_disagreement_m'])>1e-9 for p in probes):
                        failures.append('independent_oracle_disagreement')
                    row.update(status='complete',failures=failures,criteria_passed=not failures,
                        reference_translation_error_m=translation,reference_attitude_error_rad=attitude,
                        tracking_translation_error_m=tracking_translation,tracking_attitude_error_rad=tracking_attitude,
                        point_count=n,min_axial_m=float(np.min(-points[:,2])),max_axial_m=float(np.max(-points[:,2])),
                        old_e27_axial_span_eligible=bool(np.all(-points[:,2]>=MIN_AXIAL_M)&np.all(-points[:,2]<=MAX_AXIAL_M)),
                        max_surface_witness_m=float(np.max(distances)),surface_exceedances=int(np.count_nonzero(distances>.0021002)),
                        max_oracle_disagreement_m=float(np.max(delta)),exact_probes=probes,
                        reference_vertices=len(vertices),reference_triangles=len(faces),reference_geoms=geometry,
                        wall_offline_scoring_s=time.perf_counter()-score_start)
                    if folder:
                        archive=time.perf_counter();label=row['id']
                        np.savez_compressed(folder/(label+'-scoring-reference.npz'),vertices=vertices,faces=faces,geom_ids=owners,
                            world_from_camera_truth=truth,qpos=data.qpos,qvel=data.qvel,simulation_time_s=data.time)
                        np.savez_compressed(folder/(label+'-scores.npz'),distances_m=distances,oracle_distances_m=oracle,primitive_ids=primitive_ids)
                        row['wall_scoring_archive_s']=time.perf_counter()-archive
                    save();print(row['id'],'reference/source criteria:',row['criteria_passed'],flush=True)
                sequence['motion_exercised']=any(r['camera_motion_from_bootstrap_m']>=.001
                    or r['camera_motion_from_bootstrap_rad']>=.0005 for r in sequence['frames'][1:])
                sequence['status']='complete'
                sequence['empirical_criteria_passed']=sequence['motion_exercised'] and all(r['criteria_passed'] for r in sequence['frames'])
            except Exception as error:
                sequence.update(status='invalid',reason=type(error).__name__+':'+str(error));save()
    rows=[r for sequence in report['sequences'] for r in sequence['frames']]
    report['workers_restored']=cv2.getNumThreads()==workers
    report['artifact_complete']=len(rows)==8 and all(s['status']=='complete' and len(s['frames'])==4 for s in report['sequences'])
    report['empirical_criteria_passed']=report['artifact_complete'] and all(s['empirical_criteria_passed'] for s in report['sequences'])
    report['tracking_supported_frames']=sum(r['observation']['registration'].get('pose_map_support',{}).get('state') in ('seeded','observable') for r in rows)
    report['independent_candidate_unavailable_frames']=sum(r['observation']['independent'] is None
        or r['observation']['independent']['status']!='candidate' for r in rows)
    report['elapsed_wall_s']=time.perf_counter()-started
    report['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    if folder:report['artifact_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.iterdir())
                                       if p.suffix in ('.xml','.mjb','.npz')}
    save()
    assert report['artifact_complete'],[(s['id'],s.get('reason')) for s in report['sequences']]
    assert report['workers_restored'] and not report['operational_evidence_ready']
