"""Frozen E33 actual Go2 camera blind-region probes, diagnostics only.

All simulator poses/rays are confined to probe authoring/scoring. The existing
owned tracker/provider sees pixels and nominal seed only; variants are unqualified.
"""
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import traceback
import xml.etree.ElementTree as ET

import mujoco
import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from src.bridge.capture_session import OwnedCaptureSession
from src.bridge.gl_readback_audit import inspect_classic_gl
from src.exploration.surface_navigation_preview import surface_navigation_preview
from src.slam.empirical_map_contract import assess_empirical_map_request
from src.slam.empirical_surface_history import EmpiricalSurfaceMap
from src.slam.free_space_source_audit import audit_free_space_source
from src.slam.owned_slam_reference import OwnedSLAMReference
from src.slam.scene_rgbd_reference import SceneRGBDReference, CAMERAS, WIDTH, HEIGHT
from src.slam.stepped_empirical_policy import POLICY_ID, QUALIFICATIONS
from src.slam.surface_evidence_grid import SurfaceGridSpec, project_surface_history
from tests.slam.test_landmark_oblique_performance import cv_workers
from tests.slam.test_owned_rgb_reference_campaign import fixture
from tests.slam.test_stepped_owned_slam_campaign import CASES, nominal_biased_seed


NAMES=('baseline','near-clip','small-feature','excluded-geometry','visible-control')


def recipes():
    """Frozen probes from a separate nominal compiled camera, never pixel tuning."""
    _,_,position,yaw=CASES[0];xml,assets,_=fixture(position,yaw)
    model=mujoco.MjModel.from_xml_string(xml,assets);data=mujoco.MjData(model);mujoco.mj_forward(model,data)
    camera=model.camera('robot_a_cam').id
    origin=data.cam_xpos[camera].copy();rotation=data.cam_xmat[camera].reshape(3,3).copy()
    quaternion=Rotation.from_matrix(rotation).as_quat()[[3,0,1,2]]
    fx=HEIGHT/(2*np.tan(np.deg2rad(70)/2))
    result=[('baseline',xml,None)]
    probes=(('near-clip',.004,(.001,.001,.001),2),
            ('small-feature',.25,(.05*.25/fx,.05*.25/fx,.001),2),
            ('excluded-geometry',.25,(.05,.05,.001),3),
            ('visible-control',.25,(16*.25/fx,16*.25/fx,.001),2))
    for name,depth,halfsize,group in probes:
        root=ET.fromstring(xml);world=root.find('worldbody')
        centre=origin+rotation@np.array([0.,0.,-depth])
        ET.SubElement(root.find('asset'),'material',name='free_audit_material',rgba='1 0 0 1',
                      emission='1',reflectance='0',specular='0',shininess='0')
        ET.SubElement(world,'geom',name='free_audit_probe',type='box',size=' '.join(map(str,halfsize)),
            pos=' '.join(map(str,centre)),quat=' '.join(map(str,quaternion)),group=str(group),
            contype='1',conaffinity='1',material='free_audit_material',rgba='1 0 0 1')
        diagnostic=dict(axial_centre_m=depth,halfsize_m=list(halfsize),render_group=group,
            camera_world_origin_m=origin.tolist(),world_from_camera_rotation=rotation.tolist(),
            probe_world_centre_m=centre.tolist(),nonzero_query_halfsize_m=[v/4 for v in halfsize],
            reference_front_axial_m=depth-halfsize[2],authoring_uses_simulator_truth=True,
            runtime_provider_uses_simulator_truth=False)
        result.append((name,ET.tostring(root,encoding='unicode'),diagnostic))
    return result,assets,position,yaw


@pytest.mark.timeout(420)
def test_frozen_actual_camera_free_space_premises_and_policy_refusals():
    destination=os.environ.get('ARGUS_FREE_SPACE_CAMERA_ARTIFACTS');folder=None if destination is None else Path(destination)
    if folder:folder.mkdir(parents=True,exist_ok=False)
    start=time.perf_counter();cases,assets,position,yaw=recipes()
    report=dict(version='e33_actual_camera_free_space_audit_v1',observed_revision=subprocess.check_output(
        ['git','rev-parse','HEAD'],text=True).strip(),cases=[],physics_steps=0,live_exploration_attempts=0,
        new_source_qualification=False,positive_free_evidence=False,complete=False)
    def save():
        if folder:(folder/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    if folder:
        destination_assets=folder/'assets';destination_assets.mkdir()
        for name,raw in assets.items():
            target=(destination_assets/name).resolve()
            assert target.is_relative_to(destination_assets.resolve())
            target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
    save();baseline_depth=baseline_rgb=None
    with cv_workers(16):
        for name,xml,probe in cases:
            row=dict(id=name,probe_diagnostic=probe,checks={},capture_acquired=False)
            report['cases'].append(row);save()
            try:
                before=time.perf_counter()
                # Separate model/data exist only for scoring and artifact preservation.
                model=mujoco.MjModel.from_xml_string(xml,assets);data=mujoco.MjData(model);mujoco.mj_forward(model,data)
                camera=model.camera('robot_a_cam').id
                origin=data.cam_xpos[camera].copy();rotation=data.cam_xmat[camera].reshape(3,3).copy()
                if folder:
                    (folder/(name+'.xml')).write_text(xml,encoding='utf-8')
                    mujoco.mj_saveModel(model,str(folder/(name+'.mjb')),None)
                    np.savez_compressed(folder/(name+'-diagnostic.npz'),qpos=data.qpos,qvel=data.qvel,
                        camera_origin=origin,camera_rotation=rotation)
                if probe is not None:
                    identifier=np.full(1,-1,dtype=np.int32)
                    distance=mujoco.mj_ray(model,data,origin,-rotation[:,2],np.ones(6,dtype=np.uint8),1,-1,identifier)
                    row['diagnostic_ray']=dict(distance_m=float(distance),geom_id=int(identifier[0]),
                        geom_name=mujoco.mj_id2name(model,mujoco.mjtObj.mjOBJ_GEOM,int(identifier[0])) if identifier[0]>=0 else None,
                        scope='diagnostic_model_ray_not_sensor_or_map_evidence')
                    row['checks']['known_probe_is_first_continuous_ray_obstacle']=bool(
                        identifier[0]==model.geom('free_audit_probe').id and abs(distance-probe['reference_front_axial_m'])<=1e-10)
                    row['checks']['positive_volume_query_inside_probe']=bool(min(probe['nonzero_query_halfsize_m'])>0 and
                        all(a<b for a,b in zip(probe['nonzero_query_halfsize_m'],probe['halfsize_m'])))
                with OwnedCaptureSession(xml,CAMERAS,assets=assets,width=WIDTH,height=HEIGHT) as source:
                    audit=audit_free_space_source(xml,assets,CAMERAS,width=WIDTH,height=HEIGHT,
                        expected_configuration_sha256=source.configuration_sha256)
                    row['source_audit']=audit.snapshot()
                    captured=time.perf_counter();capture=source.capture('A');row['capture_wall_s']=time.perf_counter()-captured
                    row.update(capture_acquired=True,capture=capture.snapshot())
                    row['gl_diagnostic']=inspect_classic_gl(source._renderers['A']).snapshot()
                    rgb,depth=capture.rgb,capture.depth
                    if folder:np.savez_compressed(folder/(name+'-capture.npz'),rgb=rgb,depth=depth)
                    if name=='baseline':baseline_depth=depth.copy();baseline_rgb=rgb.copy()
                    row.update(depth_changed_pixels=int(np.count_nonzero(depth!=baseline_depth)),
                        rgb_changed_pixels=int(np.count_nonzero(np.any(rgb!=baseline_rgb,axis=2))),
                        centre_depth_m=float(depth[HEIGHT//2,WIDTH//2]))
                    reference=SceneRGBDReference(source,xml,assets,CAMERAS,world_frame_id='connected-left-authored-v1')
                    adapter=OwnedSLAMReference(reference,initial_pose=nominal_biased_seed(position,yaw),empirical_policy=POLICY_ID)
                    result=adapter.process_capture(capture);packet=result.empirical
                    row['observation']=result.snapshot()
                    if folder:
                        candidate_points=np.empty((0,3)) if result.independent is None else result.independent.points_camera
                        np.savez_compressed(folder/(name+'-points.npz'),candidate_points_camera=candidate_points,
                            published_points_camera=np.empty((0,3)) if packet is None else packet.points_camera)
                    free=assess_empirical_map_request(packet,expected_identity=None if packet is None else packet.identity,
                        now_s=source.simulation_time(),operation='free_sensing_volume')
                    collision=assess_empirical_map_request(packet,expected_identity=None if packet is None else packet.identity,
                        now_s=source.simulation_time(),operation='free_collision_volume',representation='collision')
                    row['free_preflight']=free.snapshot();row['collision_preflight']=collision.snapshot()
                    row['checks']['source_audit_has_no_empty_or_collision_claim']=bool(audit.snapshot()['status']=='unavailable' and
                        not audit.snapshot()['empty_sensing_volumes'] and not audit.snapshot()['empty_collision_volumes'])
                    row['checks']['all_free_claims_refused']=free.status==collision.status=='refused'
                    row['checks']['gl_observed_and_restored']=row['gl_diagnostic']['status']=='observed' and row['gl_diagnostic']['context_restored']
                    if name=='baseline':
                        row['checks']['original_qualified_configuration']=source.configuration_sha256 in dict(QUALIFICATIONS)
                        row['checks']['baseline_depth_and_empirical_support']=row['centre_depth_m']>1. and packet is not None and packet.status=='experimental_support'
                        surface=EmpiricalSurfaceMap(map_frame_id=packet.identity.map_frame_id)
                        insertion=surface.insert(packet,source=source,expected_identity=packet.identity)
                        view=project_surface_history(surface,SurfaceGridSpec(surface.map_frame_id,(-16.,-16.),.125,256,256,0.,2.),expected_map_id=surface.map_id)
                        navigation=surface_navigation_preview(surface,view,start_world=[-4.,-2.],goal_world=[-3.,-2.])
                        row['baseline_handoff']=dict(insertion=insertion.snapshot(),view=view.snapshot(),navigation=navigation.snapshot())
                        row['checks']['baseline_surface_only_handoff']=bool(insertion.status=='committed' and
                            view.snapshot()['free_cells']==0 and navigation.candidate_route is None and navigation.reachable_cells==0)
                    else:
                        row['checks']['changed_configuration_rejected']=bool(source.configuration_sha256 not in dict(QUALIFICATIONS) and
                            packet is not None and packet.status!='experimental_support' and not packet._points_bytes and
                            packet.translation_allowance_m is None and packet.attitude_allowance_rad is None and packet.surface_support_allowance_m is None)
                        if name in ('near-clip','small-feature','excluded-geometry'):
                            row['checks']['depth_bit_identical_to_baseline']=depth.tobytes()==baseline_depth.tobytes()
                        if name=='excluded-geometry':
                            row['checks']['rgb_bit_identical_to_baseline']=rgb.tobytes()==baseline_rgb.tobytes()
                            row['checks']['probe_is_excluded_collision_candidate']=model.geom('free_audit_probe').id in audit.snapshot()['collision_candidates_excluded_by_group']
                        if name=='visible-control':
                            row['checks']['visible_feature_changes_depth']=row['depth_changed_pixels']>=64
                            row['checks']['visible_front_depth_within_1mm']=abs(row['centre_depth_m']-.249)<=.001
                    row['case_wall_s']=time.perf_counter()-before
            except Exception as error:
                row['error']=type(error).__name__+':'+str(error);row['traceback']=traceback.format_exc()
            save();print(name,'depth changes',row.get('depth_changed_pixels'),'empirical',
                (row.get('observation',{}).get('empirical_pose_surface') or {}).get('status'),
                'failed checks',[k for k,v in row['checks'].items() if not v],flush=True)
    report.update(artifact_complete=len(report['cases'])==5 and all(c['capture_acquired'] and 'error' not in c for c in report['cases']),
        elapsed_wall_s=time.perf_counter()-start,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    report['all_frozen_checks_passed']=all(c['checks'] and all(c['checks'].values()) for c in report['cases'])
    report['complete']=report['artifact_complete'] and report['all_frozen_checks_passed']
    if folder:report['artifact_sha256']={p.relative_to(folder).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
        for p in folder.rglob('*') if p.is_file() and p.name!='report.json'}
    save();assert report['complete'],'Preserve fixed camera hypothesis failures; do not tune or promote free claims'
