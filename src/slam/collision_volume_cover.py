"""Complete conditional nominal volume-to-mesh-surface covers, offline only.

Exact rational affine geometry and outward Euclidean bounds cover every cell of
an enclosing primitive box, including interiors. A KD tree chooses real surface
witnesses only; its floating distances/nearest accuracy are never bound inputs.
This is not an observed-surface, renderer, contact-pair or free-space certificate.
"""
from dataclasses import dataclass, field
from fractions import Fraction as F
import hashlib
from itertools import product
import json

import numpy as np
from scipy.spatial import cKDTree

from src.slam.collision_visual_correspondence import audit_collision_visual_correspondence, geom_rotation
from src.slam.simulator_sensor_bounds import _norm_upper, _upper


CELL_SIDE_M=F(1,100)
MAX_CELLS=250000


def _payload(value):
    return json.dumps(value,sort_keys=True,separators=(',', ':'),allow_nan=False).encode()


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _pose(centre,rotation):
    c,r=np.asarray(centre,dtype=float),np.asarray(rotation,dtype=float)
    if (c.shape!=(3,) or r.shape!=(3,3) or not np.isfinite(c).all() or not np.isfinite(r).all()
            or not np.allclose(r.T@r,np.eye(3),atol=1e-12,rtol=0)
            or not np.isclose(np.linalg.det(r),1.,atol=1e-12,rtol=0)):
        raise ValueError('Finite nominal proper pose required')
    return c,r


def _exact_pose(c,r):
    return tuple(map(F,c)),tuple(tuple(map(F,row)) for row in r)


def _affine(c,r,point):
    return tuple(c[i]+sum(r[i][j]*point[j] for j in range(3)) for i in range(3))


def _norm(vector):
    return _norm_upper(sum(v*v for v in vector))


@dataclass(frozen=True)
class AffineMeshSurface:
    geom_id: int
    mesh_id: int
    centre: tuple
    rotation: tuple
    _vertices: bytes=field(repr=False)
    _faces: bytes=field(repr=False)

    def __post_init__(self):
        c,r=_pose(self.centre,self.rotation)
        object.__setattr__(self,'centre',tuple(map(float,c)))
        object.__setattr__(self,'rotation',tuple(tuple(map(float,row)) for row in r))
        if (any(type(x) is not int or x<0 for x in (self.geom_id,self.mesh_id))
                or type(self._vertices) is not bytes or not self._vertices or len(self._vertices)%24
                or type(self._faces) is not bytes or not self._faces or len(self._faces)%24):
            raise ValueError('Immutable complete mesh arrays and valid IDs required')
        if (not np.isfinite(self.vertices).all() or np.any(self.faces<0)
                or np.any(self.faces>=len(self.vertices))):
            raise ValueError('Finite vertices and in-range referenced triangle indices required')

    @classmethod
    def from_arrays(cls,vertices,faces,*,geom_id=0,mesh_id=0,centre=(0.,0.,0.),rotation=None):
        c,r=_pose(centre,np.eye(3) if rotation is None else rotation)
        v,f=np.asarray(vertices),np.asarray(faces)
        if (v.ndim!=2 or v.shape[1]!=3 or not len(v) or v.dtype.kind not in 'fiu' or not np.isfinite(v).all()
                or f.ndim!=2 or f.shape[1]!=3 or not len(f) or f.dtype.kind not in 'iu'
                or np.any(f<0) or np.any(f>=len(v))
                or any(type(x) is not int or x<0 for x in (geom_id,mesh_id))):
            raise ValueError('Finite indexed triangle surface and explicit nonnegative IDs required')
        return cls(geom_id,mesh_id,tuple(c),tuple(map(tuple,r)),np.asarray(v,dtype='<f8').tobytes(),np.asarray(f,dtype='<i8').tobytes())

    @property
    def vertices(self):
        return np.frombuffer(self._vertices,dtype='<f8').reshape(-1,3)

    @property
    def faces(self):
        return np.frombuffer(self._faces,dtype='<i8').reshape(-1,3)

    @property
    def referenced_indices(self):
        return np.unique(self.faces)

    def snapshot(self):
        return dict(geom_id=self.geom_id,mesh_id=self.mesh_id,centre_m=list(self.centre),rotation=[list(x) for x in self.rotation],
            vertices_sha256=_sha(self._vertices),faces_sha256=_sha(self._faces),
            vertex_count=len(self.vertices),referenced_vertex_count=len(self.referenced_indices))


@dataclass(frozen=True)
class NominalVolumeCover:
    _json: bytes=field(repr=False)
    _cell_indices: bytes=field(repr=False)
    _witness_indices: bytes=field(repr=False)
    _distance_upper: bytes=field(repr=False)
    _cell_upper: bytes=field(repr=False)

    def snapshot(self):
        return json.loads(self._json)

    def arrays(self):
        return dict(cell_indices=np.frombuffer(self._cell_indices,dtype='<u4').reshape(-1,3),
                    witness_indices=np.frombuffer(self._witness_indices,dtype='<i8'),
                    distance_upper_m=np.frombuffer(self._distance_upper,dtype='<f8'),
                    cell_upper_m=np.frombuffer(self._cell_upper,dtype='<f8'))


def enclosing_halfsize(kind,size):
    import mujoco
    s=np.asarray(size,dtype=float)
    if s.shape!=(3,) or not np.isfinite(s).all() or s[0]<=0:
        raise ValueError('Finite positive primitive size required')
    values=tuple(map(F,s))
    if kind==mujoco.mjtGeom.mjGEOM_SPHERE:return (values[0],)*3
    if kind==mujoco.mjtGeom.mjGEOM_BOX and np.all(s>0):return values
    if kind==mujoco.mjtGeom.mjGEOM_CYLINDER and s[1]>0:return values[0],values[0],values[1]
    if kind==mujoco.mjtGeom.mjGEOM_CAPSULE and s[1]>=0:return values[0],values[0],values[0]+values[1]
    raise ValueError('Unsupported primitive or halfheight')


def build_nominal_volume_cover(kind,size,centre,rotation,surfaces,*,own_margin_m=0.,choose_vertex=None):
    """Complete rational cover of the represented affine enclosing box.

    A selected vertex is on a declared triangle; no nearest or observed-surface
    assertion is required. ``choose_vertex`` is an explicit test/alternate
    selector receiving approximate centres/vertices; returned indices are checked.
    """
    c,r=_pose(centre,rotation);ec,er=_exact_pose(c,r);half=enclosing_halfsize(kind,size)
    if type(own_margin_m) not in (int,float) or not np.isfinite(own_margin_m) or own_margin_m<0:
        raise ValueError('Explicit finite nonnegative own margin required')
    counts=tuple(max(1,-(-(2*h/CELL_SIDE_M).numerator//(2*h/CELL_SIDE_M).denominator)) for h in half)
    total=int(np.prod(counts,dtype=object))
    if total>MAX_CELLS:raise ValueError('Complete cover work limit exceeded; no partial bound')
    surfaces=tuple(surfaces)
    if not surfaces or any(not isinstance(s,AffineMeshSurface) for s in surfaces):
        raise ValueError('Actual declared triangle surface witnesses required')
    approximate=[];lookup=[];exact_vertices=[]
    for surface_index,surface in enumerate(surfaces):
        vc,vr=_pose(surface.centre,surface.rotation)
        refs=surface.referenced_indices
        approximate.append(surface.vertices[refs]@vr.T+vc)
        lookup.extend((surface_index,int(index)) for index in refs)
        exact_vertices.append(_exact_pose(vc,vr))
    approximate=np.concatenate(approximate)
    indices=np.array(list(product(*(range(n) for n in counts))),dtype='<u4')
    local_float=np.array([float(h) for h in half])*(-1+2*(indices+.5)/np.array(counts))
    centres=local_float@r.T+c
    if not np.isfinite(centres).all() or not np.isfinite(approximate).all():
        raise ValueError('Nonfinite acceleration inputs')
    chosen=(cKDTree(approximate).query(centres,k=1,eps=0.,workers=1)[1]
            if choose_vertex is None else choose_vertex(centres,approximate))
    chosen=np.asarray(chosen)
    if chosen.shape!=(total,) or chosen.dtype.kind not in 'iu' or np.any(chosen<0) or np.any(chosen>=len(lookup)):
        raise ValueError('Invalid actual surface witness index; no bound')
    chosen=np.asarray(chosen,dtype='<i8')
    cell_half=tuple(h/n for h,n in zip(half,counts))
    radius=max(_norm(tuple(sum(er[i][j]*sign[j]*cell_half[j] for j in range(3)) for i in range(3)))
               for sign in product((-1,1),repeat=3))
    cached={};distances=np.empty(total,dtype='<f8');upper=np.empty(total,dtype='<f8')
    for index,(cell,witness) in enumerate(zip(indices,chosen,strict=True)):
        local=tuple(-h+2*h*F(2*int(k)+1,2*n) for h,k,n in zip(half,cell,counts))
        exact_centre=_affine(ec,er,local)
        if int(witness) not in cached:
            surf_id,vertex_id=lookup[int(witness)];surface=surfaces[surf_id];vc,vr=exact_vertices[surf_id]
            cached[int(witness)]=_affine(vc,vr,tuple(map(F,surface.vertices[vertex_id])))
        vertex=cached[int(witness)]
        distances[index]=_norm(tuple(a-b for a,b in zip(exact_centre,vertex)))
        upper[index]=_upper(F(radius)+F(distances[index]))
    bound=float(upper.max());expanded=_upper(F(bound)+F(own_margin_m))
    arrays=dict(cell_indices=_sha(indices.tobytes()),witness_indices=_sha(chosen.tobytes()),
                distance_upper_m=_sha(distances.tobytes()),cell_upper_m=_sha(upper.tobytes()))
    document=dict(version='conditional_nominal_volume_surface_cover_v1',kind='conditional_nominal_geometry_component',
        analysis_status='conditional',primitive_type=int(kind),size_m=list(map(float,size)),centre_m=c.tolist(),rotation=r.tolist(),
        exact_enclosing_halfsize_m=[str(v) for v in half],cell_max_side_m=float(CELL_SIDE_M),work_limit_cells=MAX_CELLS,
        grid_counts=list(counts),cell_count=total,cell_radius_upper_m=radius,surfaces=[s.snapshot() for s in surfaces],
        witness_index_order='surface_order_then_sorted_unique_face_vertex_indices',
        arrays_sha256=arrays,conditional_nominal_volume_surface_upper_m=bound,
        own_declared_margin_m=float(own_margin_m),conditional_nominal_own_margin_upper_m=expanded,
        coverage_scope='entire_enclosing_box_including_collision_volume_interior',
        geometry_definition='exact_affines_of_supplied_binary_coefficients_and_compiled_triangle_vertices',
        joint_scope='common_proper_rigid_motion_all_joint_angles_no_joint_measurement_needed',
        selected_vertices_are_observed=False,own_margin_is_complete_contact_envelope=False,
        representation_error_upper_m=None,first_visible_surface_verified=False,empty_space_verified=False,
        collision_clearance_verified=False,operational_updates_allowed=False,
        historical_map_bound_m=None,future_motion_bound_m=None)
    document['proof_sha256']=_sha(_payload(document))
    return NominalVolumeCover(_payload(document),indices.tobytes(),chosen.tobytes(),distances.tobytes(),upper.tobytes())


def model_surface(model,geom):
    import mujoco
    if model.geom_type[geom]!=mujoco.mjtGeom.mjGEOM_MESH:raise ValueError('Mesh counterpart required')
    mesh=int(model.geom_dataid[geom]);va=int(model.mesh_vertadr[mesh]);fa=int(model.mesh_faceadr[mesh])
    return AffineMeshSurface.from_arrays(model.mesh_vert[va:va+int(model.mesh_vertnum[mesh])],
        model.mesh_face[fa:fa+int(model.mesh_facenum[mesh])],geom_id=int(geom),mesh_id=mesh,
        centre=model.geom_pos[geom],rotation=geom_rotation(model,geom))


@dataclass(frozen=True)
class ModelVolumeCovers:
    _json: bytes=field(repr=False)
    covers: tuple=field(repr=False)

    def snapshot(self):return json.loads(self._json)


def audit_model_volume_covers(xml,assets,cameras,*,width,height,expected_configuration_sha256,
        robot_roots=('robot_a_base','robot_b_base')):
    import mujoco
    association=audit_collision_visual_correspondence(xml,assets,cameras,width=width,height=height,
        expected_configuration_sha256=expected_configuration_sha256,robot_roots=robot_roots).snapshot()
    model=mujoco.MjModel.from_xml_string(xml,assets);rows=[];covers=[]
    for row in association['candidates']:
        entry=dict(geom_id=row['geom_id'],body_id=row['body_id'],body_name=row['body_name'],status='unavailable',proof=None)
        rows.append(entry)
        if row['status']!='nominal_directional_diagnostic':entry['reason']=row['reason'];continue
        try:
            geom=row['geom_id'];surfaces=tuple(model_surface(model,g) for g in row['candidate_visual_geom_ids'])
            cover=build_nominal_volume_cover(model.geom_type[geom],model.geom_size[geom],model.geom_pos[geom],
                geom_rotation(model,geom),surfaces,own_margin_m=float(model.geom_margin[geom]))
            entry.update(status='conditional_complete_nominal_cover',reason='source_visibility_and_world_claims_still_unavailable',proof=cover.snapshot())
            covers.append((geom,cover))
        except (ValueError,OverflowError) as error:entry['reason']=str(error)
    complete=bool(rows) and len(covers)==len(rows)
    document=dict(version='conditional_model_volume_covers_v1',kind='conditional_nominal_geometry_component',
        configuration_sha256=expected_configuration_sha256,association_audit_sha256=association['audit_sha256'],
        analysis_status='conditional' if complete else 'unavailable',nominal_coverage_complete=complete,
        candidates=rows,excluded_candidate_count=len(rows),complete_cover_count=len(covers),
        conditional_nominal_volume_surface_upper_m=max(c.snapshot()['conditional_nominal_volume_surface_upper_m'] for _,c in covers) if complete else None,
        conditional_nominal_own_margin_upper_m=max(c.snapshot()['conditional_nominal_own_margin_upper_m'] for _,c in covers) if complete else None,
        representation_error_upper_m=None,first_visible_surface_verified=False,sensing_to_collision_coverage_verified=False,
        empty_space_verified=False,collision_clearance_verified=False,operational_updates_allowed=False,
        current_environment_map_bound_m=None,historical_map_bound_m=None,future_motion_bound_m=None)
    document['audit_sha256']=_sha(_payload(document))
    return ModelVolumeCovers(_payload(document),tuple(covers))
