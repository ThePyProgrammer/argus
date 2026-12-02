"""Offline nominal same-body geometry association and protrusion witnesses.

No camera visibility, solid containment, directed-distance upper bound or free
space is certified. Compiled model geometry is a diagnostic reference, never a
runtime occupancy oracle. Fixed support planes detect some, not all protrusions.
"""
from dataclasses import dataclass, field
import hashlib
from itertools import product
import json
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np

from src.slam.free_space_source_audit import audit_free_space_source


DIRECTIONS = tuple(v for v in product((-1, 0, 1), repeat=3) if any(v))
REPORT_THRESHOLD_M = 1e-6


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _payload(value):
    return json.dumps(value,sort_keys=True,separators=(',', ':'),allow_nan=False).encode()


def geom_rotation(model, geom):
    import mujoco
    values=np.empty(9,dtype=float)
    mujoco.mju_quat2Mat(values,model.geom_quat[geom])
    return values.reshape(3,3)


def body_mesh_vertices(model, geom):
    """Compiled mesh -> geom pose -> body, without reapplying mesh transforms."""
    import mujoco
    if model.geom_type[geom] != mujoco.mjtGeom.mjGEOM_MESH:
        raise ValueError('Rendered mesh association required')
    mesh=int(model.geom_dataid[geom]);start=int(model.mesh_vertadr[mesh]);count=int(model.mesh_vertnum[mesh])
    if count < 3:
        raise ValueError('Nonempty compiled mesh required')
    vertices=np.asarray(model.mesh_vert[start:start+count],dtype=float)
    result=vertices@geom_rotation(model,geom).T+model.geom_pos[geom]
    if not np.isfinite(result).all():
        raise ValueError('Finite compiled body-local vertices required')
    return result


def primitive_support_point(kind, size, centre, rotation, direction):
    """Nominal support point of a sphere/box/cylinder/capsule, body frame."""
    import mujoco
    size,centre,rotation,direction=(np.asarray(v,dtype=float) for v in (size,centre,rotation,direction))
    if (size.shape!=(3,) or centre.shape!=(3,) or rotation.shape!=(3,3) or direction.shape!=(3,)
            or not all(np.isfinite(v).all() for v in (size,centre,rotation,direction))
            or not np.allclose(rotation.T@rotation,np.eye(3),atol=1e-12,rtol=0)
            or not np.isclose(np.linalg.det(rotation),1.,atol=1e-12,rtol=0)):
        raise ValueError('Finite shape/pose/direction and proper rotation required')
    length=float(np.linalg.norm(direction))
    if not np.isfinite(length) or length<=0 or size[0]<=0:
        raise ValueError('Positive primitive radius/size and nonzero direction required')
    unit=direction/length;local=rotation.T@unit
    if kind==mujoco.mjtGeom.mjGEOM_SPHERE:
        return centre+size[0]*unit
    if kind==mujoco.mjtGeom.mjGEOM_BOX:
        if np.any(size<=0):raise ValueError('Positive box halfsizes required')
        point=size*np.sign(local)
    elif kind==mujoco.mjtGeom.mjGEOM_CYLINDER:
        if size[1]<=0:raise ValueError('Positive cylinder halfheight required')
        radius=float(np.linalg.norm(local[:2]));point=np.array([0.,0.,size[1]*np.sign(local[2])])
        if radius>0:point[:2]=size[0]*local[:2]/radius
    elif kind==mujoco.mjtGeom.mjGEOM_CAPSULE:
        if size[1]<0:raise ValueError('Nonnegative capsule halfheight required')
        return centre+rotation[:,2]*size[1]*np.sign(local[2])+size[0]*unit
    else:
        raise ValueError('Unsupported collision primitive')
    return centre+rotation@point


@dataclass(frozen=True)
class CollisionVisualAudit:
    _json: bytes=field(repr=False)

    def snapshot(self):
        return json.loads(self._json)


def audit_collision_visual_correspondence(xml,assets,cameras,*,width,height,
        expected_configuration_sha256,robot_roots=('robot_a_base','robot_b_base')):
    """Account for every excluded candidate using a fixed same-body association."""
    import mujoco
    source=audit_free_space_source(xml,assets,cameras,width=width,height=height,
        expected_configuration_sha256=expected_configuration_sha256).snapshot()
    if (not isinstance(robot_roots,(tuple,list)) or not robot_roots
            or any(not isinstance(v,str) or not v.strip() for v in robot_roots)
            or len(set(robot_roots))!=len(robot_roots)):
        raise ValueError('Distinct explicit robot body roots required')
    model=mujoco.MjModel.from_xml_string(xml,assets)
    roots={model.body(name).id:name for name in robot_roots}
    def owner(body):
        while body:
            if body in roots:return roots[body]
            body=int(model.body_parentid[body])
        return None
    mesh_files={m.get('name') or Path(m.get('file','')).stem:m.get('file')
                for m in ET.fromstring(xml).findall('asset/mesh')}
    candidates=source['collision_candidates_excluded_by_group'];facts={g['id']:g for g in source['geoms']}
    parts={};rows=[];directions=np.asarray(DIRECTIONS,dtype=float)
    for geom in candidates:
        body=int(model.geom_bodyid[geom]);root=owner(body)
        row=dict(geom_id=geom,geom_name=model.geom(geom).name,body_id=body,body_name=model.body(body).name,
            robot_root=root,primitive_type=int(model.geom_type[geom]),position_body_m=model.geom_pos[geom].tolist(),
            rotation_body=geom_rotation(model,geom).tolist(),size_m=model.geom_size[geom].tolist(),
            own_margin_m=float(model.geom_margin[geom]),gap_m=float(model.geom_gap[geom]),
            priority=int(model.geom_priority[geom]),status='unavailable',witnesses=[])
        rows.append(row)
        if root is None:
            row['reason']='excluded_candidate_outside_declared_robot_roots';continue
        if body not in parts:
            meshes=[];vertices=[];unsupported=False
            for visual in range(model.ngeom):
                material=int(model.geom_matid[visual])
                if (model.geom_bodyid[visual]!=body or not facts[visual]['render_group_enabled']
                        or model.geom_rgba[visual,3]<=0
                        or (material>=0 and model.mat_rgba[material,3]<=0)):
                    continue
                if model.geom_type[visual]!=mujoco.mjtGeom.mjGEOM_MESH:
                    unsupported=True;continue
                values=body_mesh_vertices(model,visual);mesh=int(model.geom_dataid[visual]);mesh_name=model.mesh(mesh).name
                meshes.append(dict(geom_id=visual,mesh_id=mesh,mesh_name=mesh_name,asset_file=mesh_files.get(mesh_name),
                    vertex_count=len(values),body_vertices_sha256=_sha(values.astype('<f8').tobytes())))
                vertices.append(values)
            if vertices and not unsupported:
                combined=np.concatenate(vertices)
                parts[body]=(dict(body_id=body,body_name=model.body(body).name,robot_root=root,
                    association='same_rigid_body_candidates_not_pixel_correspondence',meshes=meshes,
                    body_vertices_sha256=_sha(combined.astype('<f8').tobytes())),np.max(combined@directions.T,axis=0))
            else:parts[body]=None
        if parts[body] is None:
            row['reason']='missing_or_unsupported_same_body_rendered_geometry';continue
        part,support=parts[body];row['candidate_visual_geom_ids']=[m['geom_id'] for m in part['meshes']]
        margin=row['own_margin_m']
        if not np.isfinite(margin) or margin<0:
            row['reason']='unsupported_declared_margin';continue
        try:
            for index,direction in enumerate(DIRECTIONS):
                point=primitive_support_point(model.geom_type[geom],model.geom_size[geom],model.geom_pos[geom],
                    geom_rotation(model,geom),direction)
                normal=np.asarray(direction,dtype=float);norm=float(np.linalg.norm(normal));unit=normal/norm
                gap=float((point@normal-support[index])/norm)
                expanded=point+margin*unit
                row['witnesses'].append(dict(direction=list(direction),point_body_m=point.tolist(),
                    visual_vertex_support=float(support[index]),projected_gap_m=gap,
                    above_reporting_threshold=gap>REPORT_THRESHOLD_M,
                    own_margin_point_body_m=expanded.tolist(),own_margin_projected_gap_m=float((expanded@normal-support[index])/norm)))
        except ValueError as error:
            row['witnesses']=[];row['reason']=str(error);continue
        row['status']='nominal_directional_diagnostic'
        row['reason']='association_and_support_planes_do_not_certify_visibility_or_containment'
        row['max_tested_raw_gap_m']=max(w['projected_gap_m'] for w in row['witnesses'])
        row['max_tested_own_margin_gap_m']=max(w['own_margin_projected_gap_m'] for w in row['witnesses'])
        row['raw_protrusion_witness']=row['max_tested_raw_gap_m']>REPORT_THRESHOLD_M
        row['own_margin_protrusion_diagnostic']=row['max_tested_own_margin_gap_m']>REPORT_THRESHOLD_M
    document=dict(version='nominal_collision_visual_correspondence_v1',kind='offline_nominal_rigid_part_diagnostic',
        configuration_sha256=expected_configuration_sha256,source_audit_sha256=source['audit_sha256'],
        source_audit=source,robot_roots=list(robot_roots),directions=[list(v) for v in DIRECTIONS],
        reporting_threshold_m=REPORT_THRESHOLD_M,parts=[value[0] for value in parts.values() if value is not None],
        excluded_candidate_count=len(candidates),associated_candidate_count=sum(r['status']=='nominal_directional_diagnostic' for r in rows),
        candidates=rows,raw_protrusion_candidate_count=sum(r.get('raw_protrusion_witness',False) for r in rows),
        own_margin_protrusion_candidate_count=sum(r.get('own_margin_protrusion_diagnostic',False) for r in rows),
        rigidity_scope='same_body_common_rigid_transform_all_configurations_not_stability_or_visibility',
        own_margin_scope='single_geom_expansion_not_complete_pair_contact_envelope',
        status='unavailable',representation_error_upper_m=None,solid_visual_containment_verified=False,
        first_visible_surface_verified=False,sensing_to_collision_coverage_verified=False,empty_space_verified=False,
        collision_clearance_verified=False,operational_updates_allowed=False,
        historical_map_bound_m=None,future_motion_bound_m=None)
    document['audit_sha256']=_sha(_payload(document))
    return CollisionVisualAudit(_payload(document))
