"""E25 normal simulated Go2 camera, authored references and owned acquisition.

Static unit renders only. Scoring transforms never enter the owned estimator.
Software reporting success is distinct from the frozen empirical pose screens.
"""
import copy
from dataclasses import asdict
import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import time
import xml.etree.ElementTree as ET

import cv2
import mujoco
import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from src.bridge.capture_session import OwnedCaptureSession
from src.bridge.platforms.go2 import Go2Platform
from src.bridge.scene_builder import build_multi_robot_scene
from src.bridge.sensor_types import CameraIntrinsics
from src.exploration.evaluation.scenarios import load_scenario
from src.slam.owned_rgb_reference import OwnedRGBReference
from tests.slam.test_landmark_oblique_performance import cv_workers


K=CameraIntrinsics.from_fov(1920,1440)
ANCHOR_POSITION=np.array([-3.6,-2.,.35])
ANCHOR_ROTATION=np.array([[0.,0.,-1.],[-1.,0.,0.],[0.,1.,0.]])
CENTRES=((-.65,.65,-1.6),(.65,.65,-2.),(-.65,.10,-2.4),(.65,.10,-2.8))
CASES=(('o-left',(-4.025,-2.015,.305),.012),('o-right',(-3.970,-1.982,.292),-.016),
       ('o-forward',(-3.955,-2.012,.310),.021),('o-back',(-4.040,-1.975,.295),-.023),
       ('o-upper',(-4.010,-2.030,.322),.008),('o-lower',(-3.985,-1.990,.280),-.011))
CAMERAS={'A':('robot_a','robot_a_cam'),'B':('robot_b','robot_b_cam')}


def fixture(position,yaw,*,removed=()):
    """Real Go2 assets + unchanged benchmark geometry + authored test panels."""
    xml,assets=build_multi_robot_scene(Go2Platform(),{'robot_a':position,'robot_b':(-4.,2.,.3)})
    root=ET.fromstring(xml)
    environment=ET.fromstring(load_scenario('connected_rooms').mjcf_xml)
    world=root.find('worldbody')
    for element in list(world):
        if element.tag!='body':world.remove(element)
    defaults=environment.find('default/geom').attrib
    for element in environment.find('worldbody'):
        item=copy.deepcopy(element)
        if item.tag=='geom':item.attrib={**defaults,**item.attrib}
        world.append(item)
    for tag in ('option','statistic','visual'):
        element=environment.find(tag)
        if element is not None:
            previous=root.find(tag)
            if previous is not None:root.remove(previous)
            root.append(copy.deepcopy(element))
    for robot,angle in (('robot_a',yaw),('robot_b',math.pi)):
        world.find(f"body[@name='{robot}_base']").set('quat',f'{math.cos(angle/2)} 0 0 {math.sin(angle/2)}')
    visual=root.find('visual')
    ET.SubElement(visual,'global',offwidth='1920',offheight='1440')
    ET.SubElement(visual,'quality',numslices='112',numstacks='64',numquads='4',offsamples='4',shadowsize='0')
    asset=root.find('asset')
    ET.SubElement(asset,'mesh',name='reference_panel',
        vertex='-.3 -.3 0  .3 -.3 0  .3 .3 0  -.3 .3 0  0 0 -.002',
        texcoord='0 1  1 1  1 0  0 0  .5 .5',face='0 1 2  0 2 3  1 0 4  2 1 4  3 2 4  0 3 4')
    dictionary=cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    offsets=np.array([[-.2,.2,0.],[.2,.2,0.],[.2,-.2,0.],[-.2,-.2,0.]])
    survey={}
    q=Rotation.from_matrix(ANCHOR_ROTATION).as_quat()[[3,0,1,2]]
    for identity,centre in zip(range(20,24),CENTRES):
        marker=cv2.aruco.generateImageMarker(dictionary,identity,512)
        texture=np.pad(marker,128,constant_values=255)
        ok,png=cv2.imencode('.png',texture)
        assert ok
        name=f'reference{identity}'
        assets[name+'.png']=png.tobytes()
        ET.SubElement(asset,'texture',name=name,type='2d',file=name+'.png')
        ET.SubElement(asset,'material',name=name,texture=name,texuniform='false',emission='1',
                      reflectance='0',specular='0',shininess='0')
        centre=np.asarray(centre)
        survey[identity]=(offsets+centre)@ANCHOR_ROTATION.T+ANCHOR_POSITION
        if identity not in removed:
            ET.SubElement(world,'geom',name=name,type='mesh',mesh='reference_panel',material=name,
                group='2',contype='0',conaffinity='0',rgba='1 1 1 1',
                pos=' '.join(map(str,centre@ANCHOR_ROTATION.T+ANCHOR_POSITION)),quat=' '.join(map(str,q)))
    return ET.tostring(root,encoding='unicode'),assets,survey


def adapter(source,survey,*,label='authored-panels'):
    return OwnedRGBReference(source,survey,K,robot_id='robot_a',camera_id='A',
        world_frame_id='connected-left-authored-v1',reference_artifact_id=label,
        expected_configuration_sha256=source.configuration_sha256)


def test_reference_fixture_preserves_benchmark_obstacles_and_authored_survey():
    xml,assets,survey=fixture(CASES[0][1],CASES[0][2])
    root=ET.fromstring(xml)
    environment=ET.fromstring(load_scenario('connected_rooms').mjcf_xml)
    defaults=environment.find('default/geom').attrib
    for geom in environment.findall('worldbody/geom'):
        actual=root.find(f"worldbody/geom[@name='{geom.get('name')}']")
        assert actual.attrib=={**defaults,**geom.attrib}
    assert len(assets)==20 and set(survey)=={20,21,22,23}
    for identity,centre in zip(range(20,24),CENTRES):
        expected_centre=np.asarray(centre)@ANCHOR_ROTATION.T+ANCHOR_POSITION
        np.testing.assert_allclose(survey[identity].mean(axis=0),expected_centre,atol=1e-15)
    model=mujoco.MjModel.from_xml_string(xml,assets)
    assert model.ncam==2 and np.all(model.cam_fovy==70.)
    assert model.vis.global_.offwidth==1920 and model.vis.global_.offheight==1440


@pytest.mark.timeout(180)
def test_frozen_owned_go2_rgb_reference_campaign():
    folder=os.environ.get('ARGUS_OWNED_RGB_ARTIFACTS')
    folder=None if folder is None else Path(folder)
    if folder:folder.mkdir(parents=True,exist_ok=False)
    started=time.perf_counter()
    report=dict(version='owned_go2_rgb_reference_campaign_v1',criteria_revision='c8e3090',
        observed_revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        artifact_complete=False,empirical_accuracy_passed=False,refusal_controls_passed=False,
        limits=dict(translation_m=.002,attitude_rad=.0005),intrinsics=asdict(K),
        cases=[],controls=[],physics_steps=0,live_exploration_attempts=0,
        operational_evidence_ready=False,reference_basis='authored_simulation_nominal',
        source_sha256={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (
            'src/bridge/capture_session.py','src/slam/owned_rgb_reference.py','src/slam/landmark_reference.py',
            'src/slam/landmark_edges.py','tests/slam/test_owned_rgb_reference_campaign.py')},
        versions=dict(mujoco=mujoco.__version__,opencv=cv2.__version__,numpy=np.__version__))
    def save():
        if folder:(folder/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    def archive(label,xml,assets,frame):
        if folder:
            (folder/(label+'.xml')).write_text(xml,encoding='utf-8')
            np.savez_compressed(folder/(label+'-capture.npz'),rgb=frame.rgb,depth=frame.depth)
        return dict(xml_sha256=hashlib.sha256(xml.encode()).hexdigest(),
            asset_sha256={k:hashlib.sha256(v).hexdigest() for k,v in sorted(assets.items())})
    save()
    initial_workers=cv2.getNumThreads()
    with cv_workers(16):
        for name,position,yaw in CASES:
            before=time.perf_counter()
            xml,assets,survey=fixture(position,yaw)
            row=dict(case=name,base_position_m=position,yaw_rad=yaw,status='incomplete',
                     translation_error_m=None,attitude_error_rad=None,accuracy_passed=False)
            report['cases'].append(row);save()
            try:
                with OwnedCaptureSession(xml,CAMERAS,assets=assets,width=1920,height=1440) as source:
                    reference=adapter(source,survey)
                    frame=source.capture('A')
                    result=reference.evaluate(frame)
                    row.update(status='complete',result=result.snapshot(),capture=frame.snapshot(),
                               archives=archive(name,xml,assets,frame))
                    # Scoring truth is read AFTER estimation from an independent
                    # model object; no session private data/renderer is inspected.
                    model=mujoco.MjModel.from_xml_string(xml,assets)
                    data=mujoco.MjData(model);mujoco.mj_forward(model,data)
                    cam=model.camera('robot_a_cam').id
                    truth=np.eye(4);truth[:3,3]=data.cam_xpos[cam];truth[:3,:3]=data.cam_xmat[cam].reshape(3,3)
                    if result.candidate_pose is not None:
                        estimate=np.asarray(result.candidate_pose)
                        row['translation_error_m']=float(np.linalg.norm(estimate[:3,3]-truth[:3,3]))
                        row['attitude_error_rad']=float(Rotation.from_matrix(estimate[:3,:3].T@truth[:3,:3]).magnitude())
                    row['accuracy_passed']=(result.status=='candidate' and row['translation_error_m']<=.002
                                            and row['attitude_error_rad']<=.0005 and result.binding is not None)
                    if folder:np.savez_compressed(folder/(name+'-scoring-only.npz'),world_from_camera_truth=truth)
                    if name==CASES[0][0]:
                        replay=reference.evaluate(frame)
                        report['controls'].append(dict(name='replay',result=replay.snapshot(),capture=frame.snapshot(),
                            capture_archive_label=name,archives=row['archives'],passed=replay.status=='invalid'))
                        b=source.capture('B');wrong=reference.evaluate(b)
                        report['controls'].append(dict(name='wrong_camera',result=wrong.snapshot(),capture=b.snapshot(),
                            capture_archive_label=name+'-wrong-camera',archives=archive(name+'-wrong-camera',xml,assets,b),
                            passed=wrong.status=='invalid'))
                        old=source.capture('A');source.reset();stale=reference.evaluate(old)
                        report['controls'].append(dict(name='pre_reset_capture',result=stale.snapshot(),capture=old.snapshot(),
                            capture_archive_label=name+'-pre-reset',archives=archive(name+'-pre-reset',xml,assets,old),
                            passed=stale.status=='invalid'))
                        current=source.capture('A');fresh=reference.evaluate(current)
                        report['controls'].append(dict(name='new_lifecycle',result=fresh.snapshot(),capture=current.snapshot(),
                            capture_archive_label=name+'-new-lifecycle',archives=archive(name+'-new-lifecycle',xml,assets,current),
                            passed=fresh.status=='candidate'))
                        wrong_survey={k:p+np.array([6.,0.,0.]) for k,p in survey.items()}
                        biased_frame=source.capture('A')
                        biased=adapter(source,wrong_survey,label='declared-biased-survey-control').evaluate(biased_frame)
                        shift=None if biased.candidate_pose is None else float(np.linalg.norm(
                            np.asarray(biased.candidate_pose)[:3,3]-truth[:3,3]))
                        report['controls'].append(dict(name='common_survey_bias_not_detected',result=biased.snapshot(),
                            capture=biased_frame.snapshot(),capture_archive_label=name+'-biased-reference',
                            archives=archive(name+'-biased-reference',xml,assets,biased_frame),
                            translation_error_m=shift,passed=biased.status=='candidate' and shift>=5.
                                and not biased.snapshot()['operational_updates_allowed']))
            except Exception as error:
                row.update(status='invalid',reason=type(error).__name__+':'+str(error))
            row['wall_s']=time.perf_counter()-before;save()
        for label,removed in (('one_marker_dropout',(23,)),('background_only',(20,21,22,23))):
            xml,assets,survey=fixture(CASES[0][1],CASES[0][2],removed=removed)
            with OwnedCaptureSession(xml,CAMERAS,assets=assets,width=1920,height=1440) as source:
                frame=source.capture('A');result=adapter(source,survey).evaluate(frame)
                report['controls'].append(dict(name=label,result=result.snapshot(),capture=frame.snapshot(),
                    capture_archive_label=label,
                    archives=archive(label,xml,assets,frame),passed=result.status=='unavailable' and result.binding is not None))
                save()
    report['opencv_workers_restored']=cv2.getNumThreads()==initial_workers
    report['artifact_complete']=len(report['cases'])==6 and all(r['status']=='complete' for r in report['cases'])
    report['empirical_accuracy_passed']=report['artifact_complete'] and all(r['accuracy_passed'] for r in report['cases'])
    report['refusal_controls_passed']=len(report['controls'])==7 and all(r['passed'] for r in report['controls'])
    report['elapsed_wall_s']=time.perf_counter()-started
    report['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    if folder:report['artifact_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(folder.iterdir()) if p.suffix in ('.npz','.xml')}
    save()
    assert report['artifact_complete'],report['cases']
    assert report['refusal_controls_passed'] and report['opencv_workers_restored'],report['controls']
    assert not report['operational_evidence_ready']
