"""E26 restricted recipe and genuine same-transaction boundary checks."""
import hashlib
import json
from types import SimpleNamespace
import xml.etree.ElementTree as ET

import cv2
import mujoco
import numpy as np
import pytest

from src.bridge.capture_session import CaptureBindingError,OwnedCaptureSession
from src.bridge.sensor_types import CameraIntrinsics
from src.slam.scene_rgbd_reference import (
    CAMERAS,CONSISTENCY_M,HEIGHT,WIDTH,SceneRGBDReference,audit_scene_recipe,
)
from tests.bridge.test_capture_session import fake_renderer
from tests.slam.test_owned_rgb_reference import fake_estimator
from tests.slam.test_owned_rgb_reference_campaign import CASES,fixture


@pytest.fixture(scope='module')
def recipe():return fixture(CASES[0][1],CASES[0][2])


def config(xml,assets):
    value=dict(version='owned_capture_configuration_v1',xml_sha256=hashlib.sha256(xml.encode()).hexdigest(),
        assets={k:hashlib.sha256(v).hexdigest() for k,v in sorted(assets.items())},cameras=CAMERAS,
        width=WIDTH,height=HEIGHT,mujoco=mujoco.__version__,numpy=np.__version__)
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def audit(xml,assets):
    return audit_scene_recipe(xml,assets,CAMERAS,expected_configuration_sha256=config(xml,assets),world_frame_id='authored-world')


def test_scene_derives_corners_and_rejects_demonstrated_six_metre_survey_bias(recipe):
    xml,assets,authored=recipe
    checked=audit(xml,assets)
    for key,corners in authored.items():np.testing.assert_allclose(checked.survey[key],corners,atol=1e-15,rtol=0)
    checked.validate_proposed_survey(authored)
    with pytest.raises(ValueError,match='differs'):
        checked.validate_proposed_survey({k:p+[6.,0.,0.] for k,p in authored.items()})
    snapshot=checked.snapshot()
    assert snapshot['scene_reference_consistency_verified'] and not snapshot['metrology_verified']
    assert not snapshot['global_reference_identity_verified'] and not snapshot['accuracy_bounds_available']
    changed=checked.survey;changed[20][:]=99.
    assert checked.survey[20][0,0]!=99.


def test_proposed_survey_float_boundary_and_missing_nonfinite_values(recipe):
    checked=audit(*recipe[:2]);original=checked.survey
    base=original[20][0,0];edge=base+CONSISTENCY_M
    while abs(edge-base)>CONSISTENCY_M:edge=np.nextafter(edge,base)
    allowed={k:v.copy() for k,v in original.items()};allowed[20][0,0]=edge
    checked.validate_proposed_survey(allowed)
    rejected={k:v.copy() for k,v in original.items()}
    beyond=np.nextafter(edge,np.inf)
    assert beyond-base>CONSISTENCY_M
    rejected[20][0,0]=beyond
    with pytest.raises(ValueError):checked.validate_proposed_survey(rejected)
    for bad in ({}, {k:np.full((4,3),np.nan) for k in original},
                {k:np.ones((4,3),dtype=bool) for k in original}):
        with pytest.raises(ValueError):checked.validate_proposed_survey(bad)


@pytest.mark.parametrize('fault',('missing','duplicate','nested','shifted','rotated','nonunit','wrong_type',
    'mesh_vertex','mesh_uv','mesh_face','mesh_scale','material','texture_file','camera_mount','camera_fov',
    'camera_projection','viewport','quality','clips','extent','inherited_camera','inherited_material','inherited_mesh'))
def test_unsupported_or_ambiguous_scene_recipe_is_refused(recipe,fault):
    xml,assets,_=recipe;root=ET.fromstring(xml);world=root.find('worldbody')
    geom=world.find("geom[@name='reference20']");mesh=root.find("asset/mesh[@name='reference_panel']")
    cam=root.find("worldbody/body[@name='robot_a_base']/camera")
    if fault=='missing':world.remove(geom)
    elif fault=='duplicate':world.append(ET.fromstring(ET.tostring(geom)))
    elif fault=='nested':world.remove(geom);world.find('body').append(geom)
    elif fault=='shifted':geom.set('pos','6 0 0')
    elif fault=='rotated':geom.set('quat','1 0 0 0')
    elif fault=='nonunit':geom.set('quat','1 1 1 1')
    elif fault=='wrong_type':geom.set('type','box')
    elif fault=='mesh_vertex':mesh.set('vertex',mesh.get('vertex').replace('-.3','-.31',1))
    elif fault=='mesh_uv':mesh.set('texcoord',mesh.get('texcoord').replace('0 1','1 1',1))
    elif fault=='mesh_face':mesh.set('face',mesh.get('face').replace('0 1 2','0 2 1',1))
    elif fault=='mesh_scale':mesh.set('scale','2 2 2')
    elif fault=='material':root.find("asset/material[@name='reference20']").set('texrepeat','2 2')
    elif fault=='texture_file':root.find("asset/texture[@name='reference20']").set('file','reference21.png')
    elif fault=='camera_mount':cam.set('pos','0.41 0 0.05')
    elif fault=='camera_fov':cam.set('fovy','71')
    elif fault=='camera_projection':cam.set('orthographic','true')
    elif fault=='viewport':root.find('visual/global').set('offwidth','320')
    elif fault=='quality':root.find('visual/quality').set('offsamples','0')
    elif fault=='clips':root.find('visual/map').set('zfar','9')
    elif fault=='extent':root.find('statistic').set('extent','9')
    elif fault.startswith('inherited_'):ET.SubElement(root.find('default'),fault.split('_')[1])
    with pytest.raises(ValueError):audit(ET.tostring(root,encoding='unicode'),assets)


def test_actual_texture_id_pixels_and_asset_presence_are_checked(recipe):
    xml,assets,_=recipe
    for altered in ({k:v for k,v in assets.items() if k!='reference20.png'},
                    {**assets,'reference20.png':assets['reference21.png']},
                    {**assets,'reference20.png':b'not PNG'}):
        with pytest.raises(ValueError):audit(xml,altered)
    image=np.full((768,768),255,np.uint8);ok,png=cv2.imencode('.png',image);assert ok
    with pytest.raises(ValueError):audit(xml,{**assets,'reference20.png':png.tobytes()})


def test_wrong_source_inputs_cannot_authorise_reference_context(recipe,fake_renderer,fake_estimator):
    xml,assets,survey=recipe
    with OwnedCaptureSession(xml,CAMERAS,assets=assets,width=WIDTH,height=HEIGHT) as source:
        frame=source.capture('A')
        with pytest.raises(ValueError,match='configuration'):
            SceneRGBDReference(source,xml+' ',assets,CAMERAS,world_frame_id='world')
        with pytest.raises(ValueError,match='differs'):
            SceneRGBDReference(source,xml,assets,CAMERAS,world_frame_id='world',proposed_survey={k:v+[6,0,0] for k,v in survey.items()})
        assert not fake_estimator  # No decoding for bad supplied context.
        # Rejecting a constructor/context does not consume an unrelated capture.
        assert source.decide(frame,robot_id='robot_a',camera_id='A',consumer=lambda _: 'untouched').value=='untouched'


@pytest.fixture
def sparse_depth(fake_renderer,monkeypatch):
    previous=fake_renderer.render
    def render(renderer):
        if renderer.depth:
            z=np.zeros((renderer.height,renderer.width),np.float32)
            z[0,0]=2.;z[-1,-1]=3.
            return z
        return previous(renderer)
    monkeypatch.setattr(fake_renderer,'render',render)
    return fake_renderer


def test_pose_and_full_cloud_share_transaction_and_high_resolution_rays(recipe,sparse_depth,fake_estimator,monkeypatch):
    from src.slam.depth_to_cloud import depth_to_pointcloud
    xml,assets,survey=recipe
    with OwnedCaptureSession(xml,CAMERAS,assets=assets,width=WIDTH,height=HEIGHT) as source:
        reference=SceneRGBDReference(source,xml,assets,CAMERAS,world_frame_id='world',proposed_survey=survey)
        checked=[]
        def extract(*args,**kwargs):
            with pytest.raises(CaptureBindingError,match='during_decision'):source.step()
            checked.append(True)
            return depth_to_pointcloud(*args,**kwargs)
        monkeypatch.setattr('src.slam.scene_rgbd_reference.depth_to_pointcloud',extract)
        frame=source.capture('A');result=reference.evaluate(frame)
        assert result.reference.status=='candidate' and result.reference.binding.capture is frame and checked
        k=CameraIntrinsics.from_fov(WIDTH,HEIGHT,70.)
        expected=np.array([[(0-k.cx)/k.fx*2.,-(0-k.cy)/k.fy*2.,-2.],
                           [(WIDTH-1-k.cx)/k.fx*3.,-(HEIGHT-1-k.cy)/k.fy*3.,-3.]])
        np.testing.assert_allclose(result.points_camera,expected,atol=1e-12,rtol=0)
        with pytest.raises(ValueError):result.points_camera.setflags(write=True)
        changed=result.points_camera;changed.shape=(6,)
        assert result.points_camera.shape==(2,3)
        snapshot=result.snapshot()
        assert snapshot['domain']['width']==1920 and not snapshot['domain']['depth_resized']
        assert snapshot['same_owned_capture_for_pose_and_points'] and not snapshot['operational_updates_allowed']
        assert snapshot['point_measurement_bound_m'] is None
        rejected=reference.evaluate(frame)
        assert rejected.reference.status=='invalid' and len(rejected.points_camera)==0
        assert not rejected.snapshot()['same_owned_capture_for_pose_and_points']


@pytest.mark.parametrize('fault',('empty_depth','nonfinite_cloud','partial_cloud','estimator_failure','wrong_camera','step','reset'))
def test_invalid_or_missing_shared_data_never_returns_old_pose_or_points(recipe,sparse_depth,fake_estimator,monkeypatch,fault):
    from src.slam.landmark_reference import LandmarkCandidate
    xml,assets,_=recipe
    with OwnedCaptureSession(xml,CAMERAS,assets=assets,width=WIDTH,height=HEIGHT) as source:
        reference=SceneRGBDReference(source,xml,assets,CAMERAS,world_frame_id='world')
        frame=source.capture('A')
        if fault=='empty_depth':
            sparse_depth.render=lambda r:np.zeros((HEIGHT,WIDTH),np.float32) if r.depth else np.zeros((HEIGHT,WIDTH,3),np.uint8)
            frame=source.capture('A')
        elif fault=='nonfinite_cloud':monkeypatch.setattr('src.slam.scene_rgbd_reference.depth_to_pointcloud',lambda *a,**k:SimpleNamespace(points=np.full((2,3),np.nan)))
        elif fault=='partial_cloud':monkeypatch.setattr('src.slam.scene_rgbd_reference.depth_to_pointcloud',lambda *a,**k:SimpleNamespace(points=np.zeros((1,3))))
        elif fault=='estimator_failure':monkeypatch.setattr('src.slam.owned_rgb_reference.estimate_rgb',lambda *a,**k:LandmarkCandidate(None,'missing_markers'))
        elif fault=='wrong_camera':frame=source.capture('B')
        elif fault=='step':source.step()
        elif fault=='reset':source.reset()
        result=reference.evaluate(frame)
        assert result.reference.status in ('invalid','unavailable') and not len(result.points_camera)
        assert result.reference.candidate_pose is None and not result.snapshot()['operational_updates_allowed']
        assert not result.snapshot()['same_owned_capture_for_pose_and_points']
