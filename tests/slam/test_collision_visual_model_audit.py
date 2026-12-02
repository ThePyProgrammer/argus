"""E34 actual qualified model geometry, no camera render or physics steps.

Joint states are diagnostic transforms, not new E29 exposures or useful motion.
"""
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import traceback

import mujoco
import numpy as np
import pytest

from src.bridge.capture_session import OwnedCaptureSession
from src.slam.collision_visual_correspondence import (
    DIRECTIONS, body_mesh_vertices, audit_collision_visual_correspondence,
)
from src.slam.empirical_map_contract import assess_empirical_map_request
from src.slam.mesh_surface_diagnostic import compiled_sensing_reference
from src.slam.scene_rgbd_reference import CAMERAS, WIDTH, HEIGHT
from src.slam.stepped_empirical_policy import QUALIFICATIONS
from tests.slam.test_owned_rgb_reference_campaign import fixture
from tests.slam.test_stepped_owned_slam_campaign import CASES


@pytest.mark.timeout(300)
def test_both_qualified_models_retain_rigid_correspondence_and_explicit_unknown_coverage():
    destination=os.environ.get('ARGUS_COLLISION_VISUAL_ARTIFACTS');folder=None if destination is None else Path(destination)
    if folder:folder.mkdir(parents=True,exist_ok=False)
    start=time.perf_counter();report=dict(version='e34_actual_collision_visual_audit_v1',observed_revision=subprocess.check_output(
        ['git','rev-parse','HEAD'],text=True).strip(),models=[],render_acquisitions=0,physics_steps=0,
        live_exploration_attempts=0,new_source_qualification=False,complete=False)
    def save():
        if folder:(folder/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    save()
    for name,_,position,yaw in CASES:
        row=dict(id=name,states=[],checks={});report['models'].append(row);save()
        try:
            xml,assets,_=fixture(position,yaw);model=mujoco.MjModel.from_xml_string(xml,assets)
            with OwnedCaptureSession(xml,CAMERAS,assets=assets,width=WIDTH,height=HEIGHT) as source:configuration=source.configuration_sha256
            row['configuration_sha256']=configuration
            begin=time.perf_counter();audit=audit_collision_visual_correspondence(xml,assets,CAMERAS,width=WIDTH,height=HEIGHT,
                expected_configuration_sha256=configuration);data=audit.snapshot();row['audit_wall_s']=time.perf_counter()-begin;row['audit']=data
            row['checks']['original_qualification_identity']=configuration in dict(QUALIFICATIONS)
            row['checks']['all_46_candidates_26_parts_accounted']=data['excluded_candidate_count']==data['associated_candidate_count']==46 and len(data['parts'])==26
            row['checks']['no_coverage_or_representation_bound_granted']=data['status']=='unavailable' and data['representation_error_upper_m'] is None and not data['sensing_to_collision_coverage_verified']
            request=assess_empirical_map_request(audit,expected_identity=None,now_s=0.,operation='free_collision_volume',representation='collision')
            row['consumer']=request.snapshot();row['checks']['diagnostic_promotion_refused']=request.status=='refused'
            locals_by_geom={m['geom_id']:body_mesh_vertices(model,m['geom_id']) for p in data['parts'] for m in p['meshes']}
            if folder:
                (folder/(name+'.xml')).write_bytes(xml.encode())
                mujoco.mj_saveModel(model,str(folder/(name+'.mjb')),None)
                np.savez_compressed(folder/(name+'-body-meshes.npz'),**{'geom_'+str(g):v for g,v in locals_by_geom.items()})
                asset_dir=folder/'assets';asset_dir.mkdir(exist_ok=True)
                for asset,raw in assets.items():
                    target=(asset_dir/asset).resolve();assert target.is_relative_to(asset_dir.resolve())
                    target.parent.mkdir(parents=True,exist_ok=True)
                    if target.exists():assert target.read_bytes()==raw
                    else:target.write_bytes(raw)
            hinge_ids=[i for i in range(model.njnt) if model.jnt_type[i]==mujoco.mjtJoint.mjJNT_HINGE]
            normals=np.asarray(DIRECTIONS,dtype=float);lengths=np.linalg.norm(normals,axis=1)
            for state_name in ('qpos0','home','lower','upper'):
                begin=time.perf_counter();state=mujoco.MjData(model)
                if state_name=='home':
                    for joint,value in zip(hinge_ids,[0.,.9,-1.8]*8,strict=True):state.qpos[model.jnt_qposadr[joint]]=value
                elif state_name in ('lower','upper'):
                    for joint in hinge_ids:state.qpos[model.jnt_qposadr[joint]]=model.jnt_range[joint,0 if state_name=='lower' else 1]
                mujoco.mj_forward(model,state)
                vertices,faces,owners,geoms=compiled_sensing_reference(model,state)
                world_by_geom={};offsets={};cursor=0
                for geom in geoms:
                    identifier=geom['id'];mesh=int(model.geom_dataid[identifier])
                    count=int(model.mesh_vertnum[mesh]) if model.geom_type[identifier]==mujoco.mjtGeom.mjGEOM_MESH else 8
                    world_by_geom[identifier]=vertices[cursor:cursor+count];offsets[identifier]=(cursor,count);cursor+=count
                assert cursor==len(vertices)
                extraction_error=0.
                for geom,local in locals_by_geom.items():
                    body=int(model.geom_bodyid[geom]);rotation=state.xmat[body].reshape(3,3)
                    reconstructed=local@rotation.T+state.xpos[body]
                    extraction_error=max(extraction_error,float(np.abs(reconstructed-world_by_geom[geom]).max()))
                robot_meshes=list(locals_by_geom)
                lower=np.stack([world_by_geom[g].min(axis=0) for g in robot_meshes]);upper=np.stack([world_by_geom[g].max(axis=0) for g in robot_meshes])
                world_points=[];world_normals=[];world_gaps=[];outside=[];max_gap_error=0.
                for candidate in data['candidates']:
                    body=candidate['body_id'];rotation=state.xmat[body].reshape(3,3);translation=state.xpos[body]
                    local_points=np.array([w['point_body_m'] for w in candidate['witnesses']])
                    points=local_points@rotation.T+translation;directions=normals@rotation.T
                    visual=np.concatenate([world_by_geom[g] for g in candidate['candidate_visual_geom_ids']])
                    support=np.max(visual@directions.T,axis=0)
                    gaps=(np.einsum('ij,ij->i',points,directions)-support)/lengths
                    expected=np.array([w['projected_gap_m'] for w in candidate['witnesses']])
                    max_gap_error=max(max_gap_error,float(np.abs(gaps-expected).max()))
                    # Sufficient exterior test against every individual robot
                    # visual mesh outer AABB, not a point-in-solid assertion.
                    inside=np.all((points[:,None,:]>=lower[None,:,:]-1e-10)&(points[:,None,:]<=upper[None,:,:]+1e-10),axis=2).any(axis=1)
                    is_protrusion=np.array([w['above_reporting_threshold'] for w in candidate['witnesses']])
                    outside.append(is_protrusion&~inside)
                    world_points.append(points);world_normals.append(directions);world_gaps.append(gaps)
                outside=np.array(outside)
                state_row=dict(id=state_name,diagnostic_only=True,stable_or_reachable_asserted=False,
                    extraction_max_abs_error_m=extraction_error,rigid_gap_max_abs_error_m=max_gap_error,
                    raw_witnesses_outside_all_robot_mesh_aabbs=int(outside.sum()),
                    raw_candidates_with_global_aabb_exterior_witness=int(outside.any(axis=1).sum()),
                    exterior_flags=outside.tolist(),elapsed_wall_s=time.perf_counter()-begin)
                row['states'].append(state_row);save()
                if folder:np.savez_compressed(folder/(name+'-'+state_name+'.npz'),qpos=state.qpos,qvel=state.qvel,
                    vertices=vertices,faces=faces,owners=owners,
                    geom_ids=np.array(list(offsets)),geom_vertex_slices=np.array(list(offsets.values())),
                    points_world=np.array(world_points),normals_world=np.array(world_normals),gaps_m=np.array(world_gaps),
                    exterior_flags=outside,robot_mesh_aabb_lower=lower,robot_mesh_aabb_upper=upper)
                row['checks'][state_name+'_common_body_rigidity']=extraction_error<=1e-10 and max_gap_error<=1e-10
            save();print(name,'associated',data['associated_candidate_count'],'raw protruding',data['raw_protrusion_candidate_count'],
                'own-margin diagnostics',data['own_margin_protrusion_candidate_count'],flush=True)
        except Exception as error:
            row['error']=type(error).__name__+':'+str(error);row['traceback']=traceback.format_exc();save()
    report.update(elapsed_wall_s=time.perf_counter()-start,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  artifact_complete=len(report['models'])==2 and all('error' not in m and len(m['states'])==4 for m in report['models']))
    report['complete']=report['artifact_complete'] and all(m['checks'] and all(m['checks'].values()) for m in report['models'])
    if folder:report['artifact_sha256']={p.relative_to(folder).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
        for p in folder.rglob('*') if p.is_file() and p.name!='report.json'}
    save();assert report['complete'],'Preserve model applicability/rigidity failures without changing witness criteria'
