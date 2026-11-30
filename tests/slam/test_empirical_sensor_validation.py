"""E22 oracle/protocol checks and one frozen unit-render campaign.

The campaign test checks reporting/protocol integrity, not that a research
candidate passes. Read acceptance_passed and every failed case in its report.
"""
from dataclasses import asdict, dataclass, replace
import datetime
import hashlib
import json
import os
from pathlib import Path
import time

import mujoco
import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from src.bridge.sensor_types import CameraIntrinsics
from src.bridge.gl_readback_audit import inspect_classic_gl
from src.slam.depth_to_cloud import depth_to_pointcloud
from src.slam.empirical_sensor_validation import (
    ReferencePlane, ReferenceBox, ReferenceSphere, ReferenceTriangles,
    assess_surface_case,
)


IDENTITY = ((1.,0.,0.),(0.,1.,0.),(0.,0.,1.))
K = CameraIntrinsics.from_fov(320,240,70.)
EXPECTED = 320*240
PROFILES = {'default':(28,16), 'dense':(112,64)}
VERTICES = np.array([[-.3,-.25,-.2],[.3,-.25,-.2],[0.,.3,-.2],[0.,0.,.4]])
FACES = np.array([[0,2,1],[0,1,3],[1,2,3],[2,0,3]])


@dataclass(frozen=True)
class Fixture:
    name: str
    shape: str
    position: tuple
    rotvec: tuple = (0.,0.,0.)
    size: tuple = ()


DEVELOPMENT = (
    Fixture('d-plane-near','plane',(0.,0.,-.05)),
    Fixture('d-plane-low','plane',(0.,0.,-.2)),
    Fixture('d-plane-mid','plane',(0.,0.,-3.5)),
    Fixture('d-plane-far','plane',(0.,0.,-9.75)),
    Fixture('d-plane-oblique-a','plane',(0.,0.,-1.5),(.10,-.12,.05)),
    Fixture('d-plane-oblique-b','plane',(0.,0.,-5.5),(-.08,.10,-.03)),
    Fixture('d-box','box',(.10,-.05,-2.),(.15,-.20,.08),(.30,.18,.12)),
    Fixture('d-sphere-small','sphere',(0.,0.,-1.),size=(.04,)),
    Fixture('d-sphere-large','sphere',(.15,-.10,-3.2),size=(.8,)),
    Fixture('d-tetra','mesh',(-.20,.05,-2.4),(.08,-.10,.03)),
)
RESERVED = (
    Fixture('h-plane-near','plane',(0.,0.,-.075)),
    Fixture('h-plane-mid','plane',(0.,0.,-2.25)),
    Fixture('h-plane-far','plane',(0.,0.,-9.6)),
    Fixture('h-plane-oblique-a','plane',(0.,0.,-3.),(.09,.12,-.03)),
    Fixture('h-plane-oblique-b','plane',(0.,0.,-6.),(-.06,.08,.04)),
    Fixture('h-sphere-small','sphere',(.15,.05,-1.2),size=(.075,)),
    Fixture('h-sphere-mid','sphere',(-.20,.12,-2.7),size=(.30,)),
    Fixture('h-sphere-large','sphere',(.30,-.15,-4.5),size=(.60,)),
    Fixture('h-box-a','box',(-.15,.08,-2.8),(-.12,.18,.06),(.22,.35,.12)),
    Fixture('h-box-b','box',(.12,-.10,-1.7),(.18,-.08,-.05),(.18,.15,.42)),
    Fixture('h-tetra-a','mesh',(.18,.10,-3.),(-.12,.18,.04)),
    Fixture('h-tetra-b','mesh',(-.12,-.10,-1.5),(.20,-.10,.15)),
)


def _numbers(values):
    return ' '.join(format(float(v),'.17g') for v in np.asarray(values).flat)


def fixture_xml_and_references(fixture, profile):
    rotation = Rotation.from_rotvec(fixture.rotvec)
    matrix = rotation.as_matrix()
    q = rotation.as_quat()
    attributes = f'pos="{_numbers(fixture.position)}" quat="{_numbers(q[[3,0,1,2]])}"'
    assets = ''
    if fixture.shape == 'plane':
        normal = matrix[:,2]
        target = ReferencePlane(normal,-float(normal @ fixture.position))
        geom = f'<geom name="target" type="plane" size="30 30 .1" {attributes}/>'
    elif fixture.shape == 'box':
        target = ReferenceBox(fixture.position,matrix,fixture.size)
        geom = f'<geom name="target" type="box" size="{_numbers(fixture.size)}" {attributes}/>'
    elif fixture.shape == 'sphere':
        target = ReferenceSphere(fixture.position,fixture.size[0])
        geom = f'<geom name="target" type="sphere" size="{_numbers(fixture.size)}" {attributes}/>'
    elif fixture.shape == 'mesh':
        transformed = VERTICES @ matrix.T + np.asarray(fixture.position)
        target = ReferenceTriangles(transformed[FACES])
        assets = f'<asset><mesh name="tetra" vertex="{_numbers(VERTICES)}" face="{_numbers(FACES)}"/></asset>'
        geom = f'<geom name="target" type="mesh" mesh="tetra" {attributes}/>'
    else:
        raise ValueError('Unsupported frozen fixture')
    refs = (target,)
    if fixture.shape != 'plane':
        geom += '<geom name="background" type="plane" pos="0 0 -8" size="30 30 .1"/>'
        refs += (ReferencePlane((0.,0.,1.),8.),)
    slices,stacks = PROFILES[profile]
    xml = f'''<mujoco><statistic extent="8"/><visual><map znear=".001" zfar="10"/>
      <quality numslices="{slices}" numstacks="{stacks}" numquads="4" offsamples="4"/>
      </visual>{assets}<worldbody><camera name="camera" fovy="70"/>{geom}</worldbody></mujoco>'''
    return xml,refs


def test_plane_and_sphere_oracles_at_known_surface_and_displacements():
    p = np.array([[0.,0.,-2.],[3.,4.,-2.25],[0.,0.,-1.]])
    np.testing.assert_allclose(ReferencePlane((0,0,2),4).distances(p),[0.,.25,1.],atol=1e-12)
    center = np.array([.1,-.2,-2.])
    p = center+np.array([[.4,0,0],[0,.3,.4],[0,0,0]])
    np.testing.assert_allclose(ReferenceSphere(center,.4).distances(p),[0.,.1,.4],atol=1e-12)


def test_rotated_box_oracle_uses_distance_to_boundary_inside_and_outside():
    rotation = Rotation.from_rotvec((.2,-.3,.1)).as_matrix()
    center = np.array([.3,-.1,-2.])
    local = np.array([[1.,0,0],[0.,0,0],[1.3,2.4,0],[.9,0,0]])
    world = local @ rotation.T + center
    np.testing.assert_allclose(ReferenceBox(center,rotation,(1.,2.,3.)).distances(world),
        [0.,1.,.5,.1],atol=1e-12)


def test_triangle_oracle_checks_interior_edges_vertices_and_transform():
    triangle = np.array([[0.,0,0],[1.,0,0],[0,1.,0]])
    points = np.array([[.2,.2,.3],[.5,-.4,0],[-.3,-.4,0],[.8,.8,0],[0,0,0]])
    rotation = Rotation.from_rotvec((-.2,.1,.3)).as_matrix()
    center = np.array([.1,.2,-2.])
    actual = ReferenceTriangles(((triangle @ rotation.T + center),)).distances(points @ rotation.T + center)
    np.testing.assert_allclose(actual,[.3,.4,.5,.6/np.sqrt(2),0.],atol=1e-12)


@pytest.mark.parametrize('surface', [
    lambda:ReferencePlane((0,0,0),1),lambda:ReferenceSphere((0,0,0),0),
    lambda:ReferenceBox((0,0,0),IDENTITY,(1,-1,1)),
    lambda:ReferenceBox((0,0,0),np.ones((3,3)),(1,1,1)),
    lambda:ReferenceTriangles(()),lambda:ReferenceTriangles((((0,0,0),(1,0,0),(2,0,0)),)),
])
def test_invalid_reference_geometry_is_rejected(surface):
    with pytest.raises(ValueError):surface()


def test_missing_points_and_foreground_cannot_be_hidden_by_background_fit():
    plane = ReferencePlane((0,0,1),8)
    points = np.array([[0.,0.,-8.],[.1,0,-8.]])
    assert assess_surface_case(points,(plane,),expected_points=2).status=='passed'
    partial = assess_surface_case(points[:1],(plane,),expected_points=2)
    assert partial.status=='failed' and 'incomplete_fixture' in partial.reason
    missing = assess_surface_case(np.empty((0,3)),(plane,),expected_points=2)
    assert missing.status=='failed' and missing.metrics['max_surface_distance_m'] is None
    unused = assess_surface_case(points,(ReferenceSphere((0,0,-2),.5),plane),expected_points=2,foreground_references=1)
    assert unused.status=='failed' and 'foreground_not_exercised' in unused.reason


def test_outliers_are_counted_and_nearest_surface_does_not_prove_association():
    refs = (ReferencePlane((0,0,1),1),ReferencePlane((0,0,1),1.001))
    points = np.array([[0.,0.,-1.],[0.,0.,-1.0005],[0.,0.,-1.01]])
    result = assess_surface_case(points,refs,expected_points=3)
    assert result.status=='failed' and result.metrics['n_surface_exceedances']==1
    assert result.metrics['n_multiple_reference_surfaces_within_limit']==2
    assert not result.snapshot()['selected_surface_association_verified']


@pytest.mark.parametrize('points,refs,expected', [
    (np.array([[0.,0,np.nan]]),(ReferencePlane((0,0,1),1),),1),
    (np.array([[0.,0,np.inf]]),(ReferencePlane((0,0,1),1),),1),
    (np.zeros((1,2)),(ReferencePlane((0,0,1),1),),1),
    (np.zeros((1,3)),(),1), (np.zeros((1,3)),(ReferencePlane((0,0,1),1),),True),
])
def test_invalid_fixture_inputs_do_not_emit_success(points,refs,expected):
    assert assess_surface_case(points,refs,expected_points=expected).status=='invalid'


def test_zero_empirical_error_cannot_authorize_or_become_certified():
    result = assess_surface_case(np.array([[0.,0.,-1.]]),(ReferencePlane((0,0,1),1),),expected_points=1)
    assert result.status=='passed' and result.metrics['max_surface_distance_m']==0
    with pytest.raises(ValueError):replace(result,point_measurement_bound_m=0.)
    with pytest.raises(ValueError):replace(result,kind='certified_upper_bound')
    snapshot = result.snapshot()
    assert snapshot['population_confidence_claim'] is snapshot['independent_trial_count'] is None
    from src.exploration.pose_uncertainty import PoseMapUncertainty
    assert PoseMapUncertainty().check(snapshot,now=0.,max_age=.010,pose=np.eye(4),points=np.empty((0,3)),
        camera_offset=.4,budget=.05,body_xy=np.zeros(2))=='pose_uncertainty_unavailable'


def test_surface_consistency_does_not_detect_tangential_or_common_reference_bias():
    # Different rays/room coordinates can lie on the same plane. Reusing those
    # points can also fit: this scorer does not attest capture or absolute pose.
    points=np.array([[.1,.2,-1.],[.3,.4,-1.]])
    plane=ReferencePlane((0,0,1),1)
    biased=points+np.array([6.,0.,0.])
    for observation in (points,biased):
        result=assess_surface_case(observation,(plane,),expected_points=2)
        assert result.status=='passed' and not result.snapshot()['operational_evidence_ready']


def test_frozen_fixture_models_compile_and_reference_rays_are_in_range():
    assert len(DEVELOPMENT)==10 and len(RESERVED)==12
    assert len({c.name for c in (*DEVELOPMENT,*RESERVED)})==22
    for case in (*DEVELOPMENT,*RESERVED):
        xml,refs = fixture_xml_and_references(case,'default')
        model = mujoco.MjModel.from_xml_string(xml)
        assert model.ncam==1 and len(refs)==(1 if case.shape=='plane' else 2)
        if case.shape=='plane':
            normal=np.asarray(refs[0].normal)
            for u,v in ((0,0),(319,0),(0,239),(319,239)):
                q=np.array([(u-K.cx)/K.fx,-(v-K.cy)/K.fy,-1.])
                depth=-refs[0].offset_m/(normal @ q)
                assert .008 < depth < 10


def test_frozen_empirical_source_campaign():
    destination = os.environ.get('ARGUS_EMPIRICAL_ARTIFACTS')
    folder = None if destination is None else Path(destination)
    if folder:folder.mkdir(parents=True,exist_ok=False)
    started = time.perf_counter()
    report = dict(version='empirical_sensor_campaign_v1',criteria_revision='bcd6616',
        artifact_complete=False,acceptance_passed=False,selected_profile=None,
        interpretation='finite_fixture_performance_not_certified_bound_or_population_confidence',
        candidate_limits=dict(surface_m=.0021002,frontal_axial_m=.001,expected_points=EXPECTED,min_foreground_points=64),
        profiles=PROFILES,intrinsics=asdict(K),development=[],reserved=[],
        operational_evidence_ready=False,new_sensor_backend=False,physics_steps=0,live_exploration_attempts=0,physical_trials=0)
    def save():
        if folder:(folder/'campaign-report.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
    save()

    def evaluate(case,profile,partition):
        start = time.perf_counter()
        xml,refs = fixture_xml_and_references(case,profile)
        model = mujoco.MjModel.from_xml_string(xml)
        data = mujoco.MjData(model)
        mujoco.mj_forward(model,data)
        with mujoco.Renderer(model,width=320,height=240) as renderer:
            renderer.update_scene(data,camera='camera')
            renderer.enable_depth_rendering()
            depth=renderer.render().copy()
            audit=inspect_classic_gl(renderer)
            if folder:
                np.savez_compressed(folder/(profile+'-'+case.name+'.npz'),depth=depth)
                (folder/(profile+'-'+case.name+'.xml')).write_text(xml,encoding='utf-8')
        acquired=time.perf_counter()
        points=np.asarray(depth_to_pointcloud(depth,None,K,cloud_config_key='1').points).copy()
        plane_axial=-case.position[2] if case.shape=='plane' and case.rotvec==(0.,0.,0.) else None
        result=assess_surface_case(points,refs,expected_points=EXPECTED,
            foreground_references=0 if case.shape=='plane' else 1,axial_reference_m=plane_axial)
        record=dict(case=asdict(case),partition=partition,profile=profile,assessment=result.snapshot(),
            source_audit=audit.snapshot(),xml_sha256=hashlib.sha256(xml.encode()).hexdigest(),
            references=[dict(type=type(ref).__name__,parameters=asdict(ref)) for ref in refs],
            wall_acquire_setup_s=acquired-start,wall_unproject_score_s=time.perf_counter()-acquired,
            simulation_time_s=float(data.time),capture_binding_attested=False)
        report[partition].append(record);save()
        assert audit.status=='observed',audit.reason
        assert result.status in ('passed','failed'),result.reason
        return result.status=='passed'

    for profile in PROFILES:
        for case in DEVELOPMENT:evaluate(case,profile,'development')
    eligible=[profile for profile in PROFILES if all(r['assessment']['status']=='passed'
        for r in report['development'] if r['profile']==profile)]
    report['selected_profile']=eligible[0] if eligible else None;save()
    if report['selected_profile']:
        for case in RESERVED:evaluate(case,report['selected_profile'],'reserved')
        report['acceptance_passed']=all(r['assessment']['status']=='passed' for r in report['reserved'])
    else:report['reserved_not_run_reason']='no_development_profile_passed_frozen_limits'
    report['artifact_complete']=True
    report['elapsed_wall_s']=time.perf_counter()-started
    report['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    if folder:report['artifact_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.iterdir()) if p.suffix in ('.npz','.xml')}
    save()
    assert len(report['development'])==20
    assert len(report['reserved'])==(12 if report['selected_profile'] else 0)
    assert not report['operational_evidence_ready']
