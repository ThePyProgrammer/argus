"""E35 complete nominal model covers; exact independent certificate checks.

No camera acquisition, physics step, live pose or encoder evidence enters the
geometric producer. Controller qpos reads below are diagnostic only.
"""
import datetime
from fractions import Fraction as F
import hashlib
from itertools import product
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
from src.slam.collision_volume_cover import audit_model_volume_covers
from src.slam.empirical_map_contract import assess_empirical_map_request
from src.slam.collision_visual_correspondence import geom_rotation,audit_collision_visual_correspondence
from src.slam.scene_rgbd_reference import CAMERAS,WIDTH,HEIGHT
from src.slam.stepped_empirical_policy import QUALIFICATIONS
from tests.slam.test_owned_rgb_reference_campaign import fixture
from tests.slam.test_stepped_owned_slam_campaign import CASES


def exact_affine(c,r,p):
    return tuple(c[i]+sum(r[i][j]*p[j] for j in range(3)) for i in range(3))


def independent_certificate_checks(model,proof,separating_points=()):
    """No producer norm, cover builder, KD tree or outward helper is called."""
    meta=proof.snapshot();data=proof.arrays();half=tuple(map(F,meta['exact_enclosing_halfsize_m']))
    counts=tuple(meta['grid_counts']);total=counts[0]*counts[1]*counts[2]
    assert total==meta['cell_count']==len(data['cell_indices'])
    assert total<=250000 and all(2*h/n<=F(1,100) for h,n in zip(half,counts))
    c=tuple(map(F,meta['centre_m']));r=tuple(tuple(map(F,row)) for row in meta['rotation'])
    lookup=[];cache={};surface_arrays={}
    for surface in meta['surfaces']:
        geom=surface['geom_id'];mesh=int(model.geom_dataid[geom]);va=int(model.mesh_vertadr[mesh]);fa=int(model.mesh_faceadr[mesh])
        vertices=np.asarray(model.mesh_vert[va:va+int(model.mesh_vertnum[mesh])],dtype='<f8')
        faces=np.asarray(model.mesh_face[fa:fa+int(model.mesh_facenum[mesh])],dtype='<i8')
        assert hashlib.sha256(vertices.tobytes()).hexdigest()==surface['vertices_sha256']
        assert hashlib.sha256(faces.tobytes()).hexdigest()==surface['faces_sha256']
        refs=sorted(set(map(int,faces.ravel())))
        assert len(refs)==surface['referenced_vertex_count']
        vc=tuple(map(F,model.geom_pos[geom]));vr=tuple(tuple(map(F,row)) for row in geom_rotation(model,geom))
        lookup.extend((vertices,index,vc,vr) for index in refs)
        surface_arrays['geom_'+str(geom)+'_vertices']=vertices
        surface_arrays['geom_'+str(geom)+'_faces']=faces
        surface_arrays['geom_'+str(geom)+'_centre']=np.array(surface['centre_m'])
        surface_arrays['geom_'+str(geom)+'_rotation']=np.array(surface['rotation'])
    cell_half=tuple(h/n for h,n in zip(half,counts));radius=F(meta['cell_radius_upper_m'])
    for signs in product((-1,1),repeat=3):
        vector=tuple(sum(r[i][j]*signs[j]*cell_half[j] for j in range(3)) for i in range(3))
        assert sum(v*v for v in vector)<=radius**2
    for row,expected in enumerate(product(*(range(n) for n in counts))):
        assert tuple(map(int,data['cell_indices'][row]))==expected
        index=int(data['witness_indices'][row]);assert 0<=index<len(lookup)
        if index not in cache:
            vertices,vertex,vc,vr=lookup[index]
            cache[index]=exact_affine(vc,vr,tuple(map(F,vertices[vertex])))
        local=tuple(-h+F(2*k+1)*h/n for h,k,n in zip(half,expected,counts))
        centre=exact_affine(c,r,local);vertex=cache[index]
        assert sum((x-y)**2 for x,y in zip(centre,vertex))<=F(data['distance_upper_m'][row])**2
        assert F(data['cell_upper_m'][row])>=radius+F(data['distance_upper_m'][row])
    assert meta['conditional_nominal_volume_surface_upper_m']==float(data['cell_upper_m'].max())
    assert F(meta['conditional_nominal_own_margin_upper_m'])>=F(meta['conditional_nominal_volume_surface_upper_m'])+F(meta['own_declared_margin_m'])
    rotations=(((1,0,0),(0,1,0),(0,0,1)),((0,-1,0),(1,0,0),(0,0,1)),((-1,0,0),(0,1,0),(0,0,-1)))
    translations=((0,0,0),(3,-2,F(1,2)),(-5,3,-1));probes=0
    # BBox corners and interior probes include all primitive extrema and may
    # conservatively probe points outside curved primitives as well.
    for local in product(*(tuple((-h,F(0),h)) for h in half)):
        indices=tuple(min(n-1,int((p+h)*n/(2*h))) for p,h,n in zip(local,half,counts))
        row=(indices[0]*counts[1]+indices[1])*counts[2]+indices[2]
        index=int(data['witness_indices'][row])
        if index not in cache:
            vertices,vertex,vc,vr=lookup[index];cache[index]=exact_affine(vc,vr,tuple(map(F,vertices[vertex])))
        point=exact_affine(c,r,local);vertex=cache[index];squared=sum((x-y)**2 for x,y in zip(point,vertex))
        assert squared<=F(data['cell_upper_m'][row])**2
        for rotation,translation in zip(rotations,translations):
            wp=exact_affine(translation,rotation,point);wv=exact_affine(translation,rotation,vertex)
            assert sum((x-y)**2 for x,y in zip(wp,wv))==squared;probes+=1
    for original in separating_points:
        # Locating a witness uses floats only to choose a valid existing cell.
        # Its body-frame distance check below is exact and uses the complete
        # per-primitive upper component, not a KD floating distance.
        local=np.linalg.solve(np.array(meta['rotation']),np.array(original)-np.array(meta['centre_m']))
        indices=tuple(max(0,min(n-1,int((float(p)+float(h))*n/(2*float(h))))) for p,h,n in zip(local,half,counts))
        row=(indices[0]*counts[1]+indices[1])*counts[2]+indices[2];index=int(data['witness_indices'][row])
        if index not in cache:
            vertices,vertex,vc,vr=lookup[index];cache[index]=exact_affine(vc,vr,tuple(map(F,vertices[vertex])))
        point=tuple(map(F,original));vertex=cache[index]
        assert sum((x-y)**2 for x,y in zip(point,vertex))<=F(meta['conditional_nominal_volume_surface_upper_m'])**2
    return dict(cells_verified=total,referenced_witness_vertices=len(cache),rigid_corner_interior_probes=probes,
                original_e34_witnesses_checked=len(separating_points)),surface_arrays


@pytest.mark.timeout(600)
def test_both_qualified_models_have_complete_checkable_nominal_volume_components():
    destination=os.environ.get('ARGUS_COLLISION_VOLUME_ARTIFACTS');folder=None if destination is None else Path(destination)
    if folder:folder.mkdir(parents=True,exist_ok=False)
    start=time.perf_counter();report=dict(version='e35_complete_nominal_volume_model_audit_v1',observed_revision=subprocess.check_output(
        ['git','rev-parse','HEAD'],text=True).strip(),models=[],render_acquisitions=0,physics_steps=0,
        live_exploration_attempts=0,new_source_qualification=False,complete=False)
    def save():
        if folder:(folder/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    save()
    for name,_,position,yaw in CASES:
        row=dict(id=name,checks={},proofs=[]);report['models'].append(row);save()
        try:
            xml,assets,_=fixture(position,yaw);model=mujoco.MjModel.from_xml_string(xml,assets)
            with OwnedCaptureSession(xml,CAMERAS,assets=assets,width=WIDTH,height=HEIGHT) as source:
                configuration=source.configuration_sha256
                addresses=[int(model.jnt_qposadr[j]) for j in range(model.njnt) if model.jnt_type[j]==mujoco.mjtJoint.mjJNT_HINGE]
                # Diagnostic evidence that commands and actual joint state are
                # distinct; neither array enters the geometric producer.
                before=source._data.qpos[addresses].copy();target=np.array([0.,.9,-1.8]*8)
                source.set_controls(target);after=source._data.qpos[addresses].copy()
                row['control_diagnostic']=dict(target_not_readback=bool(not np.array_equal(target,after)),
                    readback_unchanged_without_step=bool(np.array_equal(before,after)),
                    max_target_readback_difference_rad=float(np.abs(target-after).max()),
                    simulation_time_s=source.simulation_time(),not_an_encoder_evidence_packet=True)
                if folder:np.savez_compressed(folder/(name+'-command-no-feedback.npz'),targets=target,before=before,after=after)
            begin=time.perf_counter();result=audit_model_volume_covers(xml,assets,CAMERAS,width=WIDTH,height=HEIGHT,
                expected_configuration_sha256=configuration);row['audit_wall_s']=time.perf_counter()-begin;meta=result.snapshot();row['audit']=meta
            row['checks']['original_qualified_input']=configuration in dict(QUALIFICATIONS)
            row['checks']['targets_not_measurements']=row['control_diagnostic']['target_not_readback'] and row['control_diagnostic']['readback_unchanged_without_step']
            row['checks']['all_46_components_complete']=meta['nominal_coverage_complete'] and meta['complete_cover_count']==meta['excluded_candidate_count']==46
            row['checks']['no_source_bound_or_permission']=meta['representation_error_upper_m'] is None and not meta['operational_updates_allowed'] and not meta['sensing_to_collision_coverage_verified']
            refusal=assess_empirical_map_request(result,expected_identity=None,now_s=0.,operation='free_collision_volume',representation='collision')
            row['consumer']=refusal.snapshot();row['checks']['conditional_geometry_promotion_refused']=refusal.status=='refused'
            old=audit_collision_visual_correspondence(xml,assets,CAMERAS,width=WIDTH,height=HEIGHT,
                expected_configuration_sha256=configuration).snapshot()
            row['checks']['e34_association_identity_retained']=old['audit_sha256']==meta['association_audit_sha256']
            old_points={c['geom_id']:[w['point_body_m'] for w in c['witnesses']] for c in old['candidates']}
            if folder:
                (folder/(name+'.xml')).write_bytes(xml.encode());mujoco.mj_saveModel(model,str(folder/(name+'.mjb')),None)
                asset_dir=folder/'assets';asset_dir.mkdir(exist_ok=True)
                for asset,raw in assets.items():
                    target_path=(asset_dir/asset).resolve();assert target_path.is_relative_to(asset_dir.resolve())
                    target_path.parent.mkdir(parents=True,exist_ok=True)
                    if target_path.exists():assert target_path.read_bytes()==raw
                    else:target_path.write_bytes(raw)
            surfaces={};begin=time.perf_counter()
            for geom,cover in result.covers:
                verified,source_surfaces=independent_certificate_checks(model,cover,old_points[geom]);surfaces.update(source_surfaces)
                row['proofs'].append(dict(geom_id=geom,proof_sha256=cover.snapshot()['proof_sha256'],**verified));save()
                if folder:np.savez_compressed(folder/(name+'-geom-'+str(geom)+'-cover.npz'),**cover.arrays())
            row['verification_wall_s']=time.perf_counter()-begin
            row['checks']['all_cells_independently_verified']=len(row['proofs'])==46
            if folder:np.savez_compressed(folder/(name+'-surfaces.npz'),**surfaces)
            save();print(name,'complete',meta['complete_cover_count'],'nominal upper',meta['conditional_nominal_volume_surface_upper_m'],
                         'cells',sum(x['cells_verified'] for x in row['proofs']),flush=True)
        except Exception as error:
            row['error']=type(error).__name__+':'+str(error);row['traceback']=traceback.format_exc();save()
    report.update(elapsed_wall_s=time.perf_counter()-start,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        artifact_complete=len(report['models'])==2 and all('error' not in row and len(row['proofs'])==46 for row in report['models']))
    report['complete']=report['artifact_complete'] and all(row['checks'] and all(row['checks'].values()) for row in report['models'])
    if folder:report['artifact_sha256']={p.relative_to(folder).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
        for p in folder.rglob('*') if p.is_file() and p.name!='report.json'}
    save();assert report['complete'],'Retain incomplete/unavailable bounds and failed checks without tuning the cover'
