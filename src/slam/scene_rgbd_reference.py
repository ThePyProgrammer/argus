"""Restricted authored-scene consistency and one owned RGB-D computation.

No live simulator state or camera truth is read here. Scene checks constrain
the nominal recipe; they do not establish metric accuracy/global metrology.
"""
from dataclasses import asdict, dataclass, field
import hashlib
import json
import time
import xml.etree.ElementTree as ET

import cv2
import numpy as np

from src.bridge.capture_session import CaptureBindingError, OwnedCaptureSession
from src.bridge.sensor_types import CameraIntrinsics, quat_to_rotation_matrix
from src.slam.depth_to_cloud import depth_to_pointcloud
from src.slam.owned_rgb_reference import OwnedRGBReference, OwnedReferenceResult


CAMERAS={'A':('robot_a','robot_a_cam'),'B':('robot_b','robot_b_cam')}
WIDTH,HEIGHT=1920,1440
CONSISTENCY_M=1e-12
PANEL_VERTICES=(-.3,-.3,0., .3,-.3,0., .3,.3,0., -.3,.3,0., 0.,0.,-.002)
PANEL_UV=(0.,1., 1.,1., 1.,0., 0.,0., .5,.5)
PANEL_FACES=(0,1,2, 0,2,3, 1,0,4, 2,1,4, 3,2,4, 0,3,4)
ANCHOR_R=np.array([[0.,0.,-1.],[-1.,0.,0.],[0.,1.,0.]])
ANCHOR_T=np.array([-3.6,-2.,.35])
CENTRES=((-.65,.65,-1.6),(.65,.65,-2.),(-.65,.10,-2.4),(.65,.10,-2.8))


def _payload(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def _numbers(text,count):
    try:
        result=np.array([float(v) for v in text.split()])
    except (AttributeError,ValueError) as error:
        raise ValueError('Explicit numeric scene attribute required') from error
    if result.shape!=(count,) or not np.isfinite(result).all():
        raise ValueError('Finite scene attribute with correct shape required')
    return result


def _named(parent,tag,name):
    items=[item for item in parent.findall(tag) if item.get('name')==name]
    if len(items)!=1:raise ValueError('Missing or duplicate '+tag+':'+name)
    return items[0]


def _exact_attributes(element,expected):
    if element.attrib!=expected:raise ValueError('Unsupported '+element.tag+' attributes for '+element.get('name','camera'))


@dataclass(frozen=True)
class SceneSurveyAudit:
    _json: bytes = field(repr=False)

    def snapshot(self):return json.loads(self._json)

    @property
    def survey(self):
        return {int(k):np.array(v,dtype=float) for k,v in self.snapshot()['marker_corners_world_m'].items()}

    def validate_proposed_survey(self,proposed):
        actual=self.survey
        if not isinstance(proposed,dict) or set(proposed)!=set(actual):
            raise ValueError('Proposed survey IDs differ from inspected scene')
        for key,expected in actual.items():
            values=np.asarray(proposed[key])
            if (values.shape!=(4,3) or values.dtype.kind not in 'fiu' or not np.isfinite(values).all()
                    or np.max(np.abs(values-expected))>CONSISTENCY_M):
                raise ValueError('Proposed survey differs from inspected scene')


def audit_scene_recipe(xml,assets,cameras,*,expected_configuration_sha256,world_frame_id):
    """Check the restricted E25 authoring recipe and derive its static corners.

    Expected panel layout is an explicit nominal profile, not learned from an
    estimated camera or decoded capture. No mjModel/mjData truth is consulted.
    """
    import mujoco

    if (not isinstance(xml,str) or not isinstance(assets,dict) or cameras!=CAMERAS
            or not isinstance(world_frame_id,str) or not world_frame_id.strip()
            or any(not isinstance(k,str) or not isinstance(v,bytes) for k,v in assets.items())):
        raise ValueError('Explicit scene bytes, registry and world identity required')
    assets=dict(assets);cameras={k:tuple(v) for k,v in cameras.items()}
    config=dict(version='owned_capture_configuration_v1',xml_sha256=hashlib.sha256(xml.encode()).hexdigest(),
        assets={k:hashlib.sha256(v).hexdigest() for k,v in sorted(assets.items())},cameras=cameras,
        width=WIDTH,height=HEIGHT,mujoco=mujoco.__version__,numpy=np.__version__)
    if hashlib.sha256(_payload(config)).hexdigest()!=expected_configuration_sha256:
        raise ValueError('Scene inputs do not match owned source configuration')
    try:root=ET.fromstring(xml)
    except ET.ParseError as error:raise ValueError('Invalid scene XML') from error
    if root.tag!='mujoco' or len(root.findall('asset'))!=1 or len(root.findall('worldbody'))!=1:
        raise ValueError('Unsupported scene structure')
    if any(root.findall('.//default/'+tag) for tag in ('camera','material','mesh')):
        raise ValueError('Inherited camera/material/mesh changes outside supported recipe')
    world,asset=root.find('worldbody'),root.find('asset')
    camera=root.find("worldbody/body[@name='robot_a_base']/camera[@name='robot_a_cam']")
    if camera is None:raise ValueError('Supported root-mounted camera absent')
    _exact_attributes(camera,dict(name='robot_a_cam',pos='0.4 0 0.05',xyaxes='0 -1 0 0 0 1',fovy='70'))
    visual=root.find('visual')
    if (len(root.findall('visual'))!=1 or len(root.findall('statistic'))!=1
            or visual is None or len(visual.findall('global'))!=1 or len(visual.findall('quality'))!=1):
        raise ValueError('Explicit viewport and quality required')
    _exact_attributes(visual.find('global'),dict(offwidth='1920',offheight='1440'))
    _exact_attributes(visual.find('quality'),dict(numslices='112',numstacks='64',numquads='4',offsamples='4',shadowsize='0'))
    depth_map=visual.find('map')
    if (depth_map is None or set(depth_map.attrib)!={'znear','zfar'}
            or not np.array_equal(_numbers(depth_map.get('znear'),1),[.001])
            or not np.array_equal(_numbers(depth_map.get('zfar'),1),[10.])
            or not np.array_equal(_numbers(root.find('statistic').get('extent'),1),[8.])):
        raise ValueError('Supported .008/80 m clipping recipe required')
    mesh=_named(asset,'mesh','reference_panel')
    if set(mesh.attrib)!={'name','vertex','texcoord','face'}:
        raise ValueError('Unsupported panel mesh transform/attributes')
    for key,expected in (('vertex',PANEL_VERTICES),('texcoord',PANEL_UV),('face',PANEL_FACES)):
        if not np.array_equal(_numbers(mesh.get(key),len(expected)),expected):
            raise ValueError('Panel mesh/UV/face recipe mismatch')
    reference_geoms=[g for g in root.iter('geom') if g.get('mesh')=='reference_panel'
                     or g.get('name','').startswith('reference') or g.get('material','').startswith('reference')]
    if len(reference_geoms)!=4 or any(g not in list(world) for g in reference_geoms):
        raise ValueError('Exactly four direct-world static reference panels required')
    survey={}
    dictionary=cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    offsets=np.array([[-.2,.2,0.],[.2,.2,0.],[.2,-.2,0.],[-.2,-.2,0.]])
    for identity,centre in zip(range(20,24),CENTRES):
        name=f'reference{identity}'
        geom=_named(world,'geom',name)
        fixed=dict(name=name,type='mesh',mesh='reference_panel',material=name,group='2',contype='0',conaffinity='0',rgba='1 1 1 1')
        if set(geom.attrib)!=set(fixed)|{'pos','quat'} or any(geom.get(k)!=v for k,v in fixed.items()):
            raise ValueError('Unsupported reference geom '+name)
        position=_numbers(geom.get('pos'),3);quaternion=_numbers(geom.get('quat'),4)
        if abs(float(quaternion@quaternion)-1.)>1e-12:raise ValueError('Unit panel quaternion required')
        rotation=quat_to_rotation_matrix(quaternion)
        expected_position=np.asarray(centre)@ANCHOR_R.T+ANCHOR_T
        if (np.max(np.abs(position-expected_position))>CONSISTENCY_M
                or np.max(np.abs(rotation-ANCHOR_R))>1e-12):
            raise ValueError('Reference layout differs from declared nominal profile')
        material=_named(asset,'material',name)
        _exact_attributes(material,dict(name=name,texture=name,texuniform='false',emission='1',reflectance='0',specular='0',shininess='0'))
        texture=_named(asset,'texture',name)
        _exact_attributes(texture,dict(name=name,type='2d',file=name+'.png'))
        raw=assets.get(name+'.png')
        if raw is None:raise ValueError('Reference texture missing')
        image=cv2.imdecode(np.frombuffer(raw,dtype=np.uint8),cv2.IMREAD_UNCHANGED)
        expected=np.pad(cv2.aruco.generateImageMarker(dictionary,identity,512),128,constant_values=255)
        if image is None or image.dtype!=np.uint8 or not np.array_equal(image,expected):
            raise ValueError('Reference texture code/ID/layout mismatch')
        survey[str(identity)]=(offsets@rotation.T+position).tolist()
    camera_intrinsics=CameraIntrinsics.from_fov(WIDTH,HEIGHT,70.)
    document=dict(version='authored_scene_survey_consistency_v1',profile='owned_go2_reference_rgbd_v1',
        source_configuration_sha256=expected_configuration_sha256,world_frame_id=world_frame_id,
        intrinsics=asdict(camera_intrinsics),marker_corners_world_m=survey,
        scene_reference_consistency_verified=True,consistency_tolerance_m=CONSISTENCY_M,
        nominal_reference_basis='checked_static_xml_geometry_and_texture_recipe',
        global_reference_identity_verified=False,metrology_verified=False,gpu_freshness_verified=False,
        accuracy_bounds_available=False)
    document['audit_sha256']=hashlib.sha256(_payload(document)).hexdigest()
    return SceneSurveyAudit(_payload(document))


@dataclass(frozen=True)
class SceneRGBDResult:
    reference: OwnedReferenceResult
    audit: SceneSurveyAudit
    _points_bytes: bytes = field(repr=False)

    def __post_init__(self):
        if (not isinstance(self.reference,OwnedReferenceResult) or not isinstance(self.audit,SceneSurveyAudit)
                or not isinstance(self._points_bytes,bytes) or len(self._points_bytes)%24
                or (self.reference.status=='candidate')!=(len(self._points_bytes)>0)):
            raise ValueError('Immutable matching candidate/cloud or empty refused output required')

    @property
    def points_camera(self):return np.frombuffer(self._points_bytes,dtype='<f8').reshape(-1,3)

    def snapshot(self):
        return dict(version='scene_consistent_rgbd_candidate_v1',kind='empirical_rgbd_candidate',
            status=self.reference.status,reason=self.reference.reason,reference=self.reference.snapshot(),
            scene_audit=self.audit.snapshot(),point_count=len(self._points_bytes)//24,
            points_sha256=hashlib.sha256(b'camera_xyz_float64_v1\0'+self._points_bytes).hexdigest(),
            domain=dict(width=WIDTH,height=HEIGHT,cloud_config_key='1',max_axial_m=10.,depth_resized=False),
            same_owned_capture_for_pose_and_points=(self.reference.status=='candidate'
                and self.reference.binding is not None and bool(self._points_bytes)),metric_status='unavailable',
            translation_bound_m=None,attitude_bound_rad=None,point_measurement_bound_m=None,
            operational_updates_allowed=False,first_visible_surface_verified=False,
            empty_space_verified=False,collision_clearance_verified=False)


class SceneRGBDReference:
    def __init__(self,source,xml,assets,cameras,*,world_frame_id,proposed_survey=None):
        if not isinstance(source,OwnedCaptureSession) or not isinstance(assets,dict):raise ValueError('Owned source/assets required')
        self._audit=audit_scene_recipe(xml,dict(assets),cameras,
            expected_configuration_sha256=source.configuration_sha256,world_frame_id=world_frame_id)
        if proposed_survey is not None:self._audit.validate_proposed_survey(proposed_survey)
        self._source=source
        self._nominal=OwnedRGBReference(source,self._audit.survey,CameraIntrinsics.from_fov(WIDTH,HEIGHT,70.),
            robot_id='robot_a',camera_id='A',world_frame_id=world_frame_id,
            reference_artifact_id='scene-consistency:'+self._audit.snapshot()['audit_sha256'],
            expected_configuration_sha256=source.configuration_sha256)

    def audit_snapshot(self):return self._audit.snapshot()

    def evaluate(self,capture):
        started=time.perf_counter()
        def compute(exposure):
            status,reason,pose,diagnostics=self._nominal._estimate_capture(exposure)
            if status!='candidate':return status,reason,None,diagnostics,b''
            valid=np.isfinite(exposure.depth)&(exposure.depth>0)&(exposure.depth<=10.)
            expected=int(np.count_nonzero(valid))
            if not expected:return 'unavailable','no_admitted_depth',None,diagnostics,b''
            cloud=depth_to_pointcloud(exposure.depth,exposure.rgb,CameraIntrinsics.from_fov(WIDTH,HEIGHT,70.),cloud_config_key='1')
            points=np.asarray(cloud.points,dtype=np.float64)
            if points.shape!=(expected,3) or not np.isfinite(points).all():
                raise ValueError('Cloud/mask correspondence or coordinates invalid')
            return status,reason,pose,diagnostics,np.asarray(points,dtype='<f8').tobytes(order='C')
        try:
            bound=self._source.decide(capture,robot_id='robot_a',camera_id='A',consumer=compute)
            status,reason,pose,diagnostics,points=bound.value
            reference=OwnedReferenceResult(status,reason,self._nominal._context_json,diagnostics,
                pose,bound.binding,time.perf_counter()-started)
            return SceneRGBDResult(reference,self._audit,points)
        except CaptureBindingError as error:reason='capture_binding_refused:'+str(error)
        except Exception as error:reason='shared_rgbd_failed:'+type(error).__name__+':'+str(error)
        reference=OwnedReferenceResult('invalid',reason,self._nominal._context_json,_payload({}),
                                       elapsed_wall_s=time.perf_counter()-started)
        return SceneRGBDResult(reference,self._audit,b'')
