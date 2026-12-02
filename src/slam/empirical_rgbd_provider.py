"""Opt-in E27 experimental allowances, never certified bounds or motion permits.

Only four E26 static configurations are qualified. Finite empirical performance
is the declared experimental premise, not a deterministic or probabilistic bound.
"""
from dataclasses import asdict, dataclass, field
import hashlib
import math
from threading import RLock
from uuid import uuid4

import cv2
import numpy as np

from src.bridge.capture_session import CaptureBindingError, CaptureDecisionBinding, OwnedCapture
from src.slam.pose_support import PoseChainSupport, navigation_support_error
from src.slam.scene_rgbd_reference import SceneRGBDReference
from src.slam.source_map_contract import ObservationIdentity


POLICY_ID = 'e27_static_owned_rgbd_empirical_v1'
REPORT_SHA256 = 'ef80834ac4c1d29ba938a6951e84101c5f51573bf9b2d3f29645a6200f520734'
WORLD_FRAME = 'connected-left-authored-v1'
CAMERA_FRAME = 'robot_a/camera_A'
REFERENCE_TRANSLATION_M = .002
REFERENCE_ATTITUDE_RAD = .0005
SURFACE_WITNESS_M = .0021002
MIN_AXIAL_M = .4816175401210785
MAX_AXIAL_M = 9.677408218383789
VERSIONS = ('3.6.0', '5.0.0', '2.4.3')  # MuJoCo, OpenCV, NumPy in E26.
# Exact source configuration -> inspected scene audit, not learned pose/truth.
QUALIFICATIONS = (
    ('f5c8a787767c53f76261dd48d931dff474d715ead6f974b01e3d6519a0af33bb',
     '568ddf920bb89a8852ed4f18174e707a59ecc134082489c51c9b28fb8df2d143'),
    ('1276f83fa0bb870f752671d8c59483e846ea93b686d6477484389baa2470cfbd',
     'f416050a96492dd401c3ec3c185240c02f0c39b0f7b68ecf2b0bfdb86c6436d4'),
    ('212599aa5559af269c6a3f85e5b1f4d6aa1e19cf36dd59f1b69be498da9fb3bf',
     'dfedc0084b1d04b38dcf66daeed5c0a27e9f9ffe945286086661f143d608ff92'),
    ('c0d4fca5d387aa562596a7a8ae60700417682f7e05f67af70c4c6e0bcdf11e38',
     '8b8cb4db34e5181f0f6f78d4396090b60bfe6bedf99154ef3befd7bb3de1372c'),
)


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _pose(value):
    pose = np.asarray(value)
    if (pose.shape != (4, 4) or pose.dtype.kind not in 'fiu' or not np.isfinite(pose).all()
            or not np.allclose(pose[3], [0, 0, 0, 1], atol=1e-8, rtol=0)
            or not np.allclose(pose[:3, :3].T @ pose[:3, :3], np.eye(3), atol=1e-8, rtol=0)
            or not np.isclose(np.linalg.det(pose[:3, :3]), 1., atol=1e-8, rtol=0)):
        raise ValueError('Finite proper world-from-camera transform required')
    return tuple(tuple(float(v) for v in row) for row in pose)


def pose_discrepancy_allowances(estimate, reference):
    """Existing E27 conditional empirical composition, without bias averaging."""
    estimate, reference = np.asarray(_pose(estimate)), np.asarray(_pose(reference))
    translation = float(np.linalg.norm(estimate[:3, 3] - reference[:3, 3])) + REFERENCE_TRANSLATION_M
    relative = estimate[:3, :3].T @ reference[:3, :3]
    skew = np.array([relative[2, 1]-relative[1, 2], relative[0, 2]-relative[2, 0], relative[1, 0]-relative[0, 1]])
    angle = math.atan2(float(np.linalg.norm(skew))/2, float(np.clip((np.trace(relative)-1)/2, -1., 1.)))
    if not math.isfinite(translation):
        raise ValueError('Nonfinite pose discrepancy')
    return translation, min(math.pi, angle + REFERENCE_ATTITUDE_RAD)


def capture_identity(capture, *, localization_lifecycle_id, map_frame_id=WORLD_FRAME):
    """Describe an estimate's claimed observation; redemption is inside decide()."""
    if not isinstance(capture, OwnedCapture):
        raise ValueError('Owned capture required; snapshots are not capabilities')
    return ObservationIdentity(capture.source_id, capture.lifecycle_id, localization_lifecycle_id,
        capture.capture_id, capture.sequence, capture.epoch, capture.robot_id, capture.camera_id,
        capture.configuration_sha256, capture.rgb_digest, capture.depth_digest, capture.clock_id,
        CAMERA_FRAME, map_frame_id, capture.simulation_time_s,
        writer_trace_sha256=capture.writer_trace_sha256)


@dataclass(frozen=True)
class TrackedCameraPose:
    identity: ObservationIdentity
    world_from_camera: tuple
    seed_provenance: str

    def __post_init__(self):
        if not isinstance(self.identity, ObservationIdentity) or not _text(self.seed_provenance):
            raise ValueError('Typed estimate identity and explicit uncertified seed provenance required')
        object.__setattr__(self, 'world_from_camera', _pose(self.world_from_camera))


@dataclass(frozen=True)
class EmpiricalRGBDEvidence:
    status: str
    reason: str
    provider_lifecycle_id: str
    history_lost: bool
    identity: ObservationIdentity | None = None
    seed_provenance: str | None = None
    scene_audit_sha256: str | None = None
    binding: CaptureDecisionBinding | None = None
    estimated_world_from_camera: tuple | None = None
    reference_world_from_camera: tuple | None = None
    translation_allowance_m: float | None = None
    attitude_allowance_rad: float | None = None
    surface_support_allowance_m: float | None = None
    _points_bytes: bytes = field(default=b'', repr=False)
    policy_id: str = POLICY_ID
    qualification_report_sha256: str = REPORT_SHA256
    qualification_stage: int | None = None

    def __post_init__(self):
        if self.policy_id == POLICY_ID:
            if self.qualification_report_sha256 != REPORT_SHA256 or self.qualification_stage is not None:
                raise ValueError('Static evidence must retain its original qualification identity')
        else:
            from src.slam.stepped_empirical_policy import validate_policy_identity
            validate_policy_identity(self.policy_id, self.qualification_report_sha256, self.qualification_stage)
        positive = self.status == 'experimental_support'
        if (self.status not in ('experimental_support', 'unavailable', 'invalid')
                or not _text(self.reason) or not _text(self.provider_lifecycle_id)
                or type(self.history_lost) is not bool or not isinstance(self._points_bytes, bytes)
                or len(self._points_bytes) % 24):
            raise ValueError('Explicit experimental support or refusal required')
        allowances = (self.translation_allowance_m, self.attitude_allowance_rad, self.surface_support_allowance_m)
        if positive:
            if (self.history_lost or not isinstance(self.identity, ObservationIdentity)
                    or not isinstance(self.binding, CaptureDecisionBinding) or not self._points_bytes
                    or not _text(self.scene_audit_sha256) or not _text(self.seed_provenance)
                    or any(type(v) not in (int, float) or not math.isfinite(v) or v < 0 for v in allowances)
                    or self.translation_allowance_m < REFERENCE_TRANSLATION_M
                    or not REFERENCE_ATTITUDE_RAD <= self.attitude_allowance_rad <= math.pi
                    or self.surface_support_allowance_m != SURFACE_WITNESS_M):
                raise ValueError('Complete capture-scoped experimental packet required')
            if (self.identity != capture_identity(self.binding.capture,
                    localization_lifecycle_id=self.identity.localization_lifecycle_id)
                    or self.binding.decision_simulation_time_s != self.identity.observed_at_s):
                raise ValueError('Packet identity must match its bound source capture')
            object.__setattr__(self, 'estimated_world_from_camera', _pose(self.estimated_world_from_camera))
            object.__setattr__(self, 'reference_world_from_camera', _pose(self.reference_world_from_camera))
            if self.policy_id == POLICY_ID:
                capture = self.binding.capture
                if (dict(QUALIFICATIONS).get(capture.configuration_sha256) != self.scene_audit_sha256
                        or capture.epoch != 0 or capture.simulation_time_s != 0.
                        or self.identity.map_frame_id != WORLD_FRAME or self.identity.camera_frame_id != CAMERA_FRAME):
                    raise ValueError('Static packet cannot relabel an unqualified stepped observation')
            else:
                from src.slam.stepped_empirical_policy import validate_stepped_packet
                validate_stepped_packet(self)
        elif (self._points_bytes or any(v is not None for v in (*allowances,
                self.estimated_world_from_camera, self.reference_world_from_camera))):
            raise ValueError('Refused evidence must not retain numeric support or old points')

    @property
    def points_camera(self):
        return np.frombuffer(self._points_bytes, dtype='<f8').reshape(-1, 3)

    def sensing_surface_samples(self):
        """Copy of sample centres/radii, not solid balls, voxels or empty rays."""
        if self.status != 'experimental_support':
            raise ValueError('No experimental sensing-surface support')
        pose = np.asarray(self.estimated_world_from_camera)
        points = self.points_camera
        world = points @ pose[:3, :3].T + pose[:3, 3]
        radius = (self.translation_allowance_m + self.surface_support_allowance_m
                  + 2 * np.linalg.norm(points, axis=1) * math.sin(self.attitude_allowance_rad / 2))
        if not np.isfinite(world).all() or not np.isfinite(radius).all():
            raise ValueError('Nonfinite experimental placement')
        return world, radius

    def snapshot(self):
        domain = dict(width=1920, height=1440, cloud_config_key='1', min_axial_m=MIN_AXIAL_M,
            max_axial_m=MAX_AXIAL_M, source_max_axial_m=10., epoch=0, simulation_time_s=0.)
        if self.policy_id != POLICY_ID:
            from src.slam.stepped_empirical_policy import qualification_domain
            domain = qualification_domain(self.qualification_stage)
        return dict(version='experimental_pose_surface_evidence_v1', kind='experimental_empirical_allowance',
            status=self.status, reason=self.reason, origin='actual_owned_capture', policy_id=self.policy_id,
            qualification_report_sha256=self.qualification_report_sha256, qualification_stage=self.qualification_stage,
            provider_lifecycle_id=self.provider_lifecycle_id,
            identity=None if self.identity is None else asdict(self.identity),
            seed_provenance=self.seed_provenance, seed_certified=False, history_lost=self.history_lost,
            scene_audit_sha256=self.scene_audit_sha256,
            capture_binding=None if self.binding is None else self.binding.snapshot(),
            estimated_world_from_camera=None if self.estimated_world_from_camera is None
                else [list(row) for row in self.estimated_world_from_camera],
            reference_world_from_camera=None if self.reference_world_from_camera is None
                else [list(row) for row in self.reference_world_from_camera],
            translation_allowance_m=self.translation_allowance_m, attitude_allowance_rad=self.attitude_allowance_rad,
            surface_support_allowance_m=self.surface_support_allowance_m, point_count=len(self._points_bytes)//24,
            points_sha256=hashlib.sha256(b'camera_xyz_float64_v1\0'+self._points_bytes).hexdigest(),
            domain=domain,
            metric_status='unavailable', translation_bound_m=None, attitude_bound_rad=None,
            point_measurement_bound_m=None, historical_map_bound_m=None,
            first_visible_surface_verified=False, empty_space_verified=False,
            collision_representation_verified=False, gpu_pixel_freshness_verified=False,
            global_reference_identity_verified=False, operational_updates_allowed=False,
            historical_map_owner='issue_13', future_motion_owner='issue_13', map_update_model_owner='issue_19')


class ExperimentalRGBDProvider:
    """Current-pose discrepancy under a frozen static empirical policy.

    No simulator handles, truth, ICP residual or diagnostic scoring input. The
    current tracked pose is compared, never replaced; common bias is not averaged.
    """
    def __init__(self, reference):
        if not isinstance(reference, SceneRGBDReference):
            raise ValueError('Scene-checked owned RGBD producer required')
        self._reference = reference
        self._source = reference._source
        self._audit = reference.audit_snapshot()
        self._id = 'empirical-provider:' + uuid4().hex
        self._lock = RLock()
        self._history_lost = False
        self._localization_id = None
        self._acquisition_id = None
        self._lifecycle_changed = False

    def evaluate(self, capture, tracked, support):
        with self._lock:
            if isinstance(support, PoseChainSupport) and support.state in (
                    'unobservable_motion', 'unobservable_history'):
                self._history_lost = True
            identity = tracked.identity if isinstance(tracked, TrackedCameraPose) else None
            seed = tracked.seed_provenance if identity is not None else None

            def refused(reason, status='unavailable'):
                return dict(status=status, reason=reason)

            def compute(exposure):
                import mujoco
                if identity is None or not isinstance(support, PoseChainSupport):
                    return refused('missing_typed_pose_or_rank_evidence')
                pair = (identity.localization_lifecycle_id, exposure.lifecycle_id)
                if self._localization_id is None:
                    self._localization_id, self._acquisition_id = pair
                elif pair != (self._localization_id, self._acquisition_id):
                    self._lifecycle_changed = True
                if self._history_lost:
                    return refused('pose_history_unobservable')
                if self._lifecycle_changed:
                    return refused('localization_or_acquisition_lifecycle_changed', 'invalid')
                expected = capture_identity(exposure, localization_lifecycle_id=self._localization_id)
                if identity != expected:
                    return refused('estimate_capture_frame_or_clock_mismatch', 'invalid')
                rank_error = navigation_support_error(support.snapshot(), exposure.simulation_time_s, .010)
                if rank_error is not None or support.observed_at_s != exposure.simulation_time_s:
                    return refused(rank_error or 'rank_evidence_wrong_capture_time')
                if (mujoco.__version__, cv2.__version__, np.__version__) != VERSIONS:
                    return refused('unqualified_software_versions')
                if (dict(QUALIFICATIONS).get(exposure.configuration_sha256) != self._audit['audit_sha256']
                        or self._audit['world_frame_id'] != WORLD_FRAME):
                    return refused('unqualified_source_or_reference_configuration')
                if exposure.epoch != 0 or exposure.simulation_time_s != 0.:
                    return refused('outside_unstepped_initial_domain')
                status, reason, reference_pose, _, points_bytes = self._reference._compute_capture(exposure)
                if status != 'candidate':
                    return refused('independent_reference_unavailable:' + reason)
                points = np.frombuffer(points_bytes, dtype='<f8').reshape(-1, 3)
                if (len(points) < 400000 or not np.isfinite(points).all() or np.any(-points[:, 2] < MIN_AXIAL_M)
                        or np.any(-points[:, 2] > MAX_AXIAL_M)):
                    return refused('outside_qualified_full_cloud_domain')
                try:
                    translation, attitude = pose_discrepancy_allowances(tracked.world_from_camera, reference_pose)
                except ValueError:
                    return refused('nonfinite_pose_discrepancy', 'invalid')
                return dict(status='experimental_support', reason='frozen_static_empirical_policy',
                    estimated_world_from_camera=tracked.world_from_camera, reference_world_from_camera=reference_pose,
                    translation_allowance_m=translation, attitude_allowance_rad=attitude,
                    surface_support_allowance_m=SURFACE_WITNESS_M, _points_bytes=points_bytes)

            try:
                bound = self._source.decide(capture, robot_id='robot_a', camera_id='A', consumer=compute)
                result = bound.value
                binding = bound.binding
            except CaptureBindingError as error:
                result, binding = refused('capture_binding_refused:' + str(error), 'invalid'), None
            except Exception as error:
                result, binding = refused('empirical_provider_failed:' + type(error).__name__ + ':' + str(error), 'invalid'), None
            return EmpiricalRGBDEvidence(provider_lifecycle_id=self._id, history_lost=self._history_lost,
                identity=identity, seed_provenance=seed, scene_audit_sha256=self._audit['audit_sha256'],
                binding=binding, **result)
