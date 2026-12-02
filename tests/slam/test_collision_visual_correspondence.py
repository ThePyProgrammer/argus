"""Synthetic nominal geometry and claim-separation controls; no source accuracy."""
from dataclasses import FrozenInstanceError
from fractions import Fraction as F
from itertools import product

import mujoco
import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from src.bridge.capture_session import OwnedCaptureSession
from src.slam.collision_visual_correspondence import (
    DIRECTIONS, primitive_support_point, audit_collision_visual_correspondence,
)
from src.slam.empirical_map_contract import assess_empirical_map_request


@pytest.mark.parametrize('kind', (mujoco.mjtGeom.mjGEOM_SPHERE,mujoco.mjtGeom.mjGEOM_BOX,
                                mujoco.mjtGeom.mjGEOM_CYLINDER,mujoco.mjtGeom.mjGEOM_CAPSULE))
@pytest.mark.parametrize('rotvec', ((0.,0.,0.),(.2,-.4,.3)))
def test_primitive_support_membership_and_independent_oracles(kind,rotvec):
    size=np.array([.3,.4,.5]);centre=np.array([.6,-.8,.2]);rotation=Rotation.from_rotvec(rotvec).as_matrix()
    for direction in DIRECTIONS:
        normal=np.asarray(direction,dtype=float);unit=normal/np.linalg.norm(normal)
        point=primitive_support_point(kind,size,centre,rotation,direction)
        local=(point-centre)@rotation
        if kind==mujoco.mjtGeom.mjGEOM_SPHERE:
            assert np.linalg.norm(local)==pytest.approx(size[0],abs=1e-13)
            expected=centre@unit+size[0]
        elif kind==mujoco.mjtGeom.mjGEOM_BOX:
            corners=np.array(list(product((-1,1),repeat=3)))*size
            expected=np.max((corners@rotation.T+centre)@unit)
            assert np.all(np.abs(local)<=size+1e-13)
        elif kind==mujoco.mjtGeom.mjGEOM_CYLINDER:
            assert np.linalg.norm(local[:2])<=size[0]+1e-13 and abs(local[2])<=size[1]+1e-13
            # Dense independent circle/cap samples lower-bound the maximum.
            angles=np.linspace(0,2*np.pi,4096,endpoint=False)
            cloud=np.concatenate([np.column_stack((size[0]*np.cos(angles),size[0]*np.sin(angles),np.full(len(angles),z))) for z in (-size[1],size[1])])
            sampled=np.max((cloud@rotation.T+centre)@unit)
            assert point@unit>=sampled-1e-13 and point@unit-sampled<1e-6
            continue
        else:
            axial=np.clip(local[2],-size[1],size[1]);radial=local-np.array([0.,0.,axial])
            assert np.linalg.norm(radial)==pytest.approx(size[0],abs=1e-13)
            expected=max((centre+rotation[:,2]*z)@unit for z in (-size[1],size[1]))+size[0]
        assert point@unit==pytest.approx(expected,abs=1e-13)


@pytest.mark.parametrize('kwargs', ({'direction':[0.,0.,0.]},{'direction':[float('nan'),0.,0.]},
    {'size':[-1.,.1,.1]},{'rotation':np.zeros((3,3))},{'kind':mujoco.mjtGeom.mjGEOM_MESH}))
def test_invalid_or_unsupported_support_inputs_refuse(kwargs):
    params=dict(kind=mujoco.mjtGeom.mjGEOM_SPHERE,size=[1.,1.,1.],centre=[0.,0.,0.],rotation=np.eye(3),direction=[1.,0.,0.]);params.update(kwargs)
    with pytest.raises(ValueError):primitive_support_point(**params)


VERTICES=' '.join(str(v) for point in product((-1.,1.),repeat=3) for v in point)
CAMERAS={'A':('r','cam')}


def recipe(visual=True,sibling=False,collision='sphere',centre='1 0 0',margin='.001'):
    visual_geom='<geom type="mesh" mesh="visual" group="2" contype="0" conaffinity="0"/>' if visual else ''
    if sibling:visual_geom='<body pos="0 0 0"><joint type="hinge"/><inertial pos="0 0 0" mass="1" diaginertia="1 1 1"/>'+visual_geom+'</body>'
    return f'''<mujoco><visual><global offwidth="64" offheight="48"/></visual>
    <asset><mesh name="visual" vertex="{VERTICES}"/></asset><worldbody><body name="root"><freejoint/>
    <camera name="cam"/>{visual_geom}<geom name="collision" type="{collision}" pos="{centre}"
    size=".5 .2 .3" group="3" mass="1" margin="{margin}"/></body></worldbody></mujoco>'''


def audit(xml):
    with OwnedCaptureSession(xml,CAMERAS,width=64,height=48) as source:expected=source.configuration_sha256
    return audit_collision_visual_correspondence(xml,{},CAMERAS,width=64,height=48,
        expected_configuration_sha256=expected,robot_roots=('root',))


def test_actual_compiled_candidate_association_plane_and_own_margin_are_not_contact_permission():
    result=audit(recipe());data=result.snapshot();row=data['candidates'][0]
    assert data['associated_candidate_count']==data['excluded_candidate_count']==1
    assert row['raw_protrusion_witness'] and row['max_tested_raw_gap_m']==pytest.approx(.5,abs=2e-7)
    assert row['max_tested_own_margin_gap_m']-row['max_tested_raw_gap_m']==pytest.approx(.001,abs=1e-12)
    assert data['status']=='unavailable' and data['representation_error_upper_m'] is None
    assert not data['sensing_to_collision_coverage_verified'] and not data['solid_visual_containment_verified']
    model=mujoco.MjModel.from_xml_string(recipe());geom=model.geom('collision').id
    from src.slam.collision_visual_correspondence import body_mesh_vertices
    visual=model.geom(row['candidate_visual_geom_ids'][0]).id
    vertices=body_mesh_vertices(model,visual)
    for witness in row['witnesses']:
        direction=witness['direction'];point=witness['point_body_m']
        dot=sum(F(p)*F(d) for p,d in zip(point,direction))
        support=max(sum(F(p)*F(d) for p,d in zip(v,direction)) for v in vertices)
        assert float(dot-support)/np.linalg.norm(direction)==pytest.approx(witness['projected_gap_m'],abs=1e-12)
    with pytest.raises(FrozenInstanceError):result._json=b'{}'
    data['candidates'].clear();assert result.snapshot()['candidates']
    for value in (result,result.snapshot()):
        assert assess_empirical_map_request(value,expected_identity=None,now_s=0.,operation='free_collision_volume').status=='refused'


@pytest.mark.parametrize('kwargs', ({'visual':False},{'sibling':True}))
def test_missing_or_other_articulated_body_visuals_do_not_get_borrowed(kwargs):
    data=audit(recipe(**kwargs)).snapshot();row=data['candidates'][0]
    assert data['associated_candidate_count']==0 and row['status']=='unavailable'
    assert row['reason']=='missing_or_unsupported_same_body_rendered_geometry' and not row['witnesses']


def test_additional_unsupported_rendered_primitive_is_not_ignored_in_outer_cover():
    xml=recipe().replace('<camera name="cam"/>','<camera name="cam"/><geom type="sphere" size="3" group="2" contype="0" conaffinity="0"/>')
    data=audit(xml).snapshot()
    assert data['associated_candidate_count']==0 and data['candidates'][0]['status']=='unavailable'
    assert not data['candidates'][0]['witnesses']


def test_no_tested_plane_separation_is_not_solid_containment_or_visibility():
    data=audit(recipe(centre='0 0 0',margin='0')).snapshot();row=data['candidates'][0]
    assert not row['raw_protrusion_witness']
    assert data['representation_error_upper_m'] is None and not data['solid_visual_containment_verified']
    assert not data['first_visible_surface_verified'] and not data['empty_space_verified']
    # A disconnected/hollow point set can have a hull enclosing an empty gap.
    points=np.array([[-1.,y,z] for y,z in product((-1.,1.),repeat=2)]+[[1.,y,z] for y,z in product((-1.,1.),repeat=2)])
    for normal in DIRECTIONS:
        point=primitive_support_point(mujoco.mjtGeom.mjGEOM_SPHERE,[.1,0,0],[0,0,0],np.eye(3),normal)
        assert point@normal<=np.max(points@normal)
    # These eight points need not fill the centre at all; hull support alone
    # cannot prove an actual visual solid contains the collision primitive.
