"""Opt-in RGB pose candidates computed inside genuine owned capture decisions.

Independent of ICP/seed inputs; authored survey/intrinsics remain assumptions.
Cooperative capture binding is not accuracy, global identity or GPU attestation.
No production provider, map or motion permission is implemented here.
"""
from dataclasses import dataclass, field
import hashlib
import json
import math
import time

import numpy as np

from src.bridge.capture_session import CaptureBindingError, CaptureDecisionBinding, OwnedCaptureSession
from src.bridge.sensor_types import CameraIntrinsics
from src.slam.landmark_reference import LandmarkCandidate, camera_matrix, estimate_rgb


def _json_bytes(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')


def _text(value):
    return isinstance(value,str) and bool(value.strip())


@dataclass(frozen=True)
class OwnedReferenceResult:
    status: str
    reason: str
    _context_json: bytes = field(repr=False)
    _diagnostics_json: bytes = field(repr=False)
    candidate_pose: tuple | None = None
    binding: CaptureDecisionBinding | None = None
    elapsed_wall_s: float = 0.

    def __post_init__(self):
        if (self.status not in ('candidate','unavailable','invalid') or not _text(self.reason)
                or not isinstance(self._context_json,bytes) or not isinstance(self._diagnostics_json,bytes)
                or type(self.elapsed_wall_s) not in (int,float)
                or not math.isfinite(self.elapsed_wall_s) or self.elapsed_wall_s<0
                or (self.binding is not None and not isinstance(self.binding,CaptureDecisionBinding))
                or (self.status=='candidate' and (self.candidate_pose is None or self.binding is None))
                or (self.status!='candidate' and self.candidate_pose is not None)):
            raise ValueError('Bound candidate or explicit unavailable/invalid result required')

    def snapshot(self):
        return dict(version='owned_rgb_reference_v1',kind='empirical_candidate',
            status=self.status,reason=self.reason,elapsed_wall_s=self.elapsed_wall_s,
            reference_context=json.loads(self._context_json),diagnostics=json.loads(self._diagnostics_json),
            candidate_world_from_camera=None if self.candidate_pose is None else [list(row) for row in self.candidate_pose],
            capture_binding=None if self.binding is None else self.binding.snapshot(),
            metric_status='unavailable',translation_bound_m=None,attitude_bound_rad=None,
            point_measurement_bound_m=None,operational_updates_allowed=False,
            seed_input_used=False,global_reference_identity_verified=False,
            image_error_envelope_established=False,gpu_pixel_freshness_verified=False,
            production_writer_domain_integrated=False,provider_to_map_integrated=False,
            historical_map_owner='issue_13',future_motion_owner='issue_13')


class OwnedRGBReference:
    """Freeze nominal reference context and consume exact source capabilities.

    A digest checks context identity, not survey/metrology truth. No pose or
    projected-corner input, numerical enclosure or global association claim.
    The source owns consumption, locking, writer invalidation and clock checks.
    """
    def __init__(self,source,survey,intrinsics,*,robot_id,camera_id,world_frame_id,
                 reference_artifact_id,expected_configuration_sha256,permitted_marker_sets=None):
        if (not isinstance(source,OwnedCaptureSession)
                or not all(_text(v) for v in (robot_id,camera_id,world_frame_id,reference_artifact_id))
                or expected_configuration_sha256!=source.configuration_sha256):
            raise ValueError('Owned source and matching named configuration/reference context required')
        if not isinstance(intrinsics,CameraIntrinsics):
            raise ValueError('Nominal camera intrinsics required')
        camera_matrix(intrinsics,(intrinsics.height,intrinsics.width,3))
        if (not isinstance(survey,dict) or len(survey)<3
                or any(type(k) is not int or not 0<=k<50 for k in survey)):
            raise ValueError('At least three known DICT_4X4_50 reference IDs required')
        points={}
        for key,value in sorted(survey.items()):
            p=np.asarray(value,dtype=np.float64)
            if p.shape!=(4,3) or not np.isfinite(p).all():
                raise ValueError('Four finite authored corners per reference ID required')
            points[key]=tuple(tuple(float(v) for v in row) for row in p)
        self._permitted_sets = None
        if permitted_marker_sets is not None:
            if not isinstance(permitted_marker_sets, (list, tuple)) or not permitted_marker_sets:
                raise ValueError('Explicit permitted landmark sets must be nonempty')
            groups = []
            for group in permitted_marker_sets:
                if (not isinstance(group, (list, tuple)) or len(group) < 4
                        or any(type(key) is not int or key not in points for key in group)
                        or len(set(group)) != len(group)):
                    raise ValueError('Each permitted landmark set must contain four or more distinct surveyed IDs')
                groups.append(tuple(sorted(group)))
            if len(set(groups)) != len(groups):
                raise ValueError('Duplicate permitted landmark sets')
            self._permitted_sets = tuple(sorted(groups))
        self._source=source
        self._robot_id,self._camera_id=robot_id,camera_id
        self._survey=tuple(points.items())
        self._intrinsics=tuple((name,getattr(intrinsics,name)) for name in (
            'fx','fy','cx','cy','width','height'))
        self._configuration_sha256=expected_configuration_sha256
        context=dict(version='authored_owned_rgb_context_v1',
            source_configuration_sha256=expected_configuration_sha256,
            robot_id=robot_id,camera_id=camera_id,world_frame_id=world_frame_id,
            reference_artifact_id=reference_artifact_id,reference_basis='authored_simulation_nominal',
            marker_corners_world_m={str(k):v for k,v in self._survey},
            intrinsics=dict(self._intrinsics),corner_method='edge_lines_half_tls',
            required_marker_ids=[k for k,_ in self._survey],
            globally_exhaustive=False,reference_metrology_verified=False)
        if self._permitted_sets is not None:
            context['required_marker_ids'] = None
            context['permitted_marker_sets'] = self._permitted_sets
        payload=_json_bytes(context)
        self._context_json=_json_bytes(dict(**context,context_sha256=hashlib.sha256(payload).hexdigest()))

    def context_snapshot(self):
        return json.loads(self._context_json)

    def _estimate_capture(self,exposure):
        """Internal pure computation; caller must obtain binding via decide()."""
        camera=CameraIntrinsics(**dict(self._intrinsics))
        if (exposure.configuration_sha256!=self._configuration_sha256
                or (exposure.width,exposure.height)!=(camera.width,camera.height)):
            raise ValueError('capture_configuration_or_dimensions_mismatch')
        candidate=estimate_rgb(exposure.rgb,{k:np.array(p) for k,p in self._survey},camera,
                               corner_method='edge_lines_half_tls')
        if not isinstance(candidate,LandmarkCandidate):
            raise ValueError('invalid_reference_estimator_output')
        diagnostics=_json_bytes(candidate.diagnostics)
        if candidate.pose is None:
            return 'unavailable',candidate.reason,None,diagnostics
        observed=candidate.diagnostics.get('observed_corners')
        permitted = ({str(k) for k, _ in self._survey},) if self._permitted_sets is None else tuple(
            {str(k) for k in group} for group in self._permitted_sets)
        if not isinstance(observed,dict) or not any(set(observed) == group for group in permitted):
            reason = 'required_landmarks_missing' if self._permitted_sets is None else 'landmark_set_not_permitted'
            return 'unavailable',reason,None,diagnostics
        for corners in observed.values():
            p=np.asarray(corners,dtype=np.float64)
            if (p.shape!=(4,2) or not np.isfinite(p).all() or (p<0).any()
                    or (p[:,0]>=camera.width).any() or (p[:,1]>=camera.height).any()):
                raise ValueError('invalid_reference_candidate_pixels')
        pose=np.asarray(candidate.pose,dtype=np.float64)
        if (pose.shape!=(4,4) or not np.isfinite(pose).all()
                or not np.allclose(pose[3],[0,0,0,1],atol=1e-8,rtol=0)
                or not np.allclose(pose[:3,:3].T@pose[:3,:3],np.eye(3),atol=1e-8,rtol=0)
                or not np.isclose(np.linalg.det(pose[:3,:3]),1.,atol=1e-8,rtol=0)):
            raise ValueError('invalid_reference_candidate_pose')
        frozen=tuple(tuple(float(v) for v in row) for row in pose)
        return 'candidate','capture_bound_empirical_pose_candidate',frozen,diagnostics

    def evaluate(self,capture):
        started=time.perf_counter()
        try:
            bound=self._source.decide(capture,robot_id=self._robot_id,camera_id=self._camera_id,consumer=self._estimate_capture)
            status,reason,pose,diagnostics=bound.value
            return OwnedReferenceResult(status,reason,self._context_json,diagnostics,
                                        pose,bound.binding,time.perf_counter()-started)
        except CaptureBindingError as error:
            reason='capture_binding_refused:'+str(error)
        except Exception as error:
            reason='reference_estimation_failed:'+type(error).__name__+':'+str(error)
        return OwnedReferenceResult('invalid',reason,self._context_json,_json_bytes({}),
                                    elapsed_wall_s=time.perf_counter()-started)
