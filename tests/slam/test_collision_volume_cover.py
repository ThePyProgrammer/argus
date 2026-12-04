"""Independent rational whole-volume controls, not source calibration."""
from dataclasses import FrozenInstanceError
from fractions import Fraction as F
from itertools import product

import mujoco
import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from src.bridge.capture_session import OwnedCaptureSession
from src.slam.collision_volume_cover import (
    AffineMeshSurface,build_nominal_volume_cover,enclosing_halfsize,audit_model_volume_covers,
)
from src.slam.empirical_map_contract import assess_empirical_map_request
from tests.slam.test_collision_visual_correspondence import recipe,CAMERAS


def affine(centre,rotation,point):
    return tuple(F(centre[i])+sum(F(rotation[i][j])*point[j] for j in range(3)) for i in range(3))


def verify_small(cover,surfaces):
    data=cover.snapshot();arrays=cover.arrays();half=tuple(map(F,data['exact_enclosing_halfsize_m']));counts=data['grid_counts']
    expected=list(product(*(range(n) for n in counts)))
    assert arrays['cell_indices'].tolist()==[list(v) for v in expected]
    assert len(expected)==data['cell_count'] and all(2*h/n<=F(1,100) for h,n in zip(half,counts))
    lookup=[(s,int(v)) for s in surfaces for v in s.referenced_indices]
    radius=F(data['cell_radius_upper_m']);rotation=data['rotation'];centre=data['centre_m']
    for row,index in enumerate(expected):
        lo=tuple(-h+2*h*F(k,n) for h,k,n in zip(half,index,counts))
        hi=tuple(-h+2*h*F(k+1,n) for h,k,n in zip(half,index,counts))
        middle=affine(centre,rotation,tuple((a+b)/2 for a,b in zip(lo,hi)))
        surf,vertex=lookup[int(arrays['witness_indices'][row])]
        witness=affine(surf.centre,surf.rotation,tuple(map(F,surf.vertices[vertex])))
        squared=sum((a-b)**2 for a,b in zip(middle,witness))
        assert F(arrays['distance_upper_m'][row])**2>=squared
        assert F(arrays['cell_upper_m'][row])>=radius+F(arrays['distance_upper_m'][row])
        # Independent exact corners verify both cell radius and the final
        # witness ball, without calling the implementation's norm helper.
        for corner in product(*zip(lo,hi)):
            actual=affine(centre,rotation,corner)
            assert sum((a-b)**2 for a,b in zip(actual,middle))<=radius**2
            assert sum((a-b)**2 for a,b in zip(actual,witness))<=F(arrays['cell_upper_m'][row])**2
    assert data['conditional_nominal_volume_surface_upper_m']==float(arrays['cell_upper_m'].max())
    assert F(data['conditional_nominal_own_margin_upper_m'])>=F(data['conditional_nominal_volume_surface_upper_m'])+F(data['own_declared_margin_m'])


def triangle(offset=.02):
    return AffineMeshSurface.from_arrays(np.array([[offset,0.,0.],[offset,.003,0.],[offset,0.,.003]]),np.array([[0,1,2]]))


@pytest.mark.parametrize('kind', (mujoco.mjtGeom.mjGEOM_SPHERE,mujoco.mjtGeom.mjGEOM_BOX,
    mujoco.mjtGeom.mjGEOM_CYLINDER,mujoco.mjtGeom.mjGEOM_CAPSULE))
@pytest.mark.parametrize('rotated', (False,True))
def test_complete_exact_cells_corners_and_outward_distances(kind,rotated):
    rotation=Rotation.from_rotvec((.2,-.3,.1)).as_matrix() if rotated else np.eye(3)
    surfaces=(triangle(),)
    cover=build_nominal_volume_cover(kind,[.006,.004,.003],[.001,-.002,.001],rotation,surfaces,own_margin_m=.001)
    verify_small(cover,surfaces)
    data=cover.snapshot();assert data['representation_error_upper_m'] is None and not data['operational_updates_allowed']
    assert not data['selected_vertices_are_observed'] and not data['own_margin_is_complete_contact_envelope']


def test_volume_interior_cannot_be_replaced_by_boundary_distance():
    vertices=np.array(list(product((-.025,.025),repeat=3)))
    faces=np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],
                    [2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]])
    surface=AffineMeshSurface.from_arrays(vertices,faces)
    cover=build_nominal_volume_cover(mujoco.mjtGeom.mjGEOM_BOX,[.02]*3,[0.,0.,0.],np.eye(3),(surface,))
    verify_small(cover,(surface,))
    # Collider boundary has distance <=5mm from a surrounding25mm cube shell;
    # its centre has distance25mm. A boundary-only maximum is insufficient.
    assert cover.snapshot()['conditional_nominal_volume_surface_upper_m']>=.025


def test_unused_vertex_at_collider_centre_cannot_be_a_surface_witness():
    surface=AffineMeshSurface.from_arrays(np.array([[.02,0,0],[.02,.003,0],[.02,0,.003],[0.,0.,0.]]),np.array([[0,1,2]]))
    cover=build_nominal_volume_cover(mujoco.mjtGeom.mjGEOM_BOX,[.002]*3,[0.,0.,0.],np.eye(3),(surface,))
    assert surface.referenced_indices.tolist()==[0,1,2]
    assert set(cover.arrays()['witness_indices'])<={0,1,2}
    assert cover.snapshot()['conditional_nominal_volume_surface_upper_m']>=.018
    verify_small(cover,(surface,))


def test_valid_non_nearest_selector_can_only_change_component_tightness():
    surfaces=(triangle(.02),triangle(.2))
    args=(mujoco.mjtGeom.mjGEOM_SPHERE,[.003,0,0],[0.,0.,0.],np.eye(3),surfaces)
    good=build_nominal_volume_cover(*args)
    loose=build_nominal_volume_cover(*args,choose_vertex=lambda centres,vertices:np.full(len(centres),3))
    assert loose.snapshot()['conditional_nominal_volume_surface_upper_m']>good.snapshot()['conditional_nominal_volume_surface_upper_m']
    verify_small(loose,surfaces)


@pytest.mark.parametrize('choice', (lambda c,v:np.full(len(c),-1),lambda c,v:np.full(len(c),len(v)),
    lambda c,v:np.zeros(len(c),dtype=float),lambda c,v:np.zeros((len(c),2),dtype=int)))
def test_bad_vertex_selection_refuses_without_partial_bound(choice):
    with pytest.raises(ValueError,match='witness index'):
        build_nominal_volume_cover(mujoco.mjtGeom.mjGEOM_SPHERE,[.003,0,0],[0,0,0],np.eye(3),(triangle(),),choose_vertex=choice)


def test_kd_distances_are_not_bound_inputs(monkeypatch):
    import src.slam.collision_volume_cover as module
    class WrongDistanceTree:
        def __init__(self,vertices):pass
        def query(self,centres,**kwargs):return np.full(len(centres),-np.inf),np.zeros(len(centres),dtype=int)
    monkeypatch.setattr(module,'cKDTree',WrongDistanceTree)
    cover=build_nominal_volume_cover(mujoco.mjtGeom.mjGEOM_BOX,[.002]*3,[0,0,0],np.eye(3),(triangle(),))
    verify_small(cover,(triangle(),))


@pytest.mark.parametrize('change', ({'size':[2.,2.,2.]},{'size':[float('nan'),0,0]},
    {'kind':mujoco.mjtGeom.mjGEOM_MESH},{'surfaces':()},{'own_margin_m':-.001},{'rotation':np.zeros((3,3))}))
def test_unavailable_inputs_and_work_limit_do_not_produce_a_bound(change):
    args=dict(kind=mujoco.mjtGeom.mjGEOM_BOX,size=[.002]*3,centre=[0.,0.,0.],rotation=np.eye(3),surfaces=(triangle(),))
    args.update(change)
    with pytest.raises(ValueError):build_nominal_volume_cover(**args)


def test_direct_mesh_construction_cannot_bypass_referenced_vertex_validation():
    with pytest.raises(ValueError):
        AffineMeshSurface(0,0,(0.,0.,0.),tuple(map(tuple,np.eye(3))),np.zeros((1,3),dtype='<f8').tobytes(),np.array([[-1,0,0]],dtype='<i8').tobytes())


def test_cover_and_mesh_arrays_snapshots_remain_immutable_and_untrusted_by_consumer():
    surface=triangle();cover=build_nominal_volume_cover(mujoco.mjtGeom.mjGEOM_BOX,[.002]*3,[0,0,0],np.eye(3),(surface,))
    for array in [surface.vertices,surface.faces,*cover.arrays().values()]:
        with pytest.raises(ValueError):array.setflags(write=True)
    with pytest.raises(FrozenInstanceError):surface.centre=(0,0,0)
    snapshot=cover.snapshot();snapshot['grid_counts'].clear();assert cover.snapshot()['grid_counts']
    for value in (cover,cover.snapshot()):
        assert assess_empirical_map_request(value,expected_identity=None,now_s=0.,operation='free_collision_volume').status=='refused'


@pytest.mark.parametrize('missing', (False,True))
def test_model_component_aggregate_requires_every_candidate(missing):
    xml=recipe(visual=not missing).replace('size=".5 .2 .3"','size=".003 .002 .001"')
    with OwnedCaptureSession(xml,CAMERAS,width=64,height=48) as source:configuration=source.configuration_sha256
    result=audit_model_volume_covers(xml,{},CAMERAS,width=64,height=48,expected_configuration_sha256=configuration,robot_roots=('root',))
    data=result.snapshot();assert not data['operational_updates_allowed'] and data['representation_error_upper_m'] is None
    assert data['nominal_coverage_complete']==(not missing)
    if missing:assert data['conditional_nominal_volume_surface_upper_m'] is None and not result.covers
    else:assert data['complete_cover_count']==1 and data['conditional_nominal_volume_surface_upper_m']>0
