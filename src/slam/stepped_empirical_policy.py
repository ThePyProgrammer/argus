"""Closed E29 policy for the eight E28 qualified source/protocol observations.

Preparation runs inside the owned decision; only its successful postcheck binding
may publish a packet. Finite empirical qualification is not a certified bound.
"""
import hashlib
import json
from uuid import uuid4

import cv2
import numpy as np

from src.slam.empirical_rgbd_provider import (
    CAMERA_FRAME, MAX_AXIAL_M, MIN_AXIAL_M, SURFACE_WITNESS_M, VERSIONS, WORLD_FRAME,
    TrackedCameraPose, capture_identity, pose_discrepancy_allowances,
)
from src.slam.pose_support import PoseChainSupport, navigation_support_error
from src.slam.scene_rgbd_reference import SceneRGBDReference
from src.slam.uncertainty import AUTHORED_SEED


POLICY_ID = 'e29_stepped_owned_rgbd_empirical_v1'
REPORT_SHA256 = 'f7510e72721e422e2b0ced268b01eed67dbbed235b12a5a99e784d27202f8489'
QUALIFICATIONS = (
    ('08a90ca357c21ccc3ebe2e26d841ea826730278a1f120190e0a4304d66c11a90',
     'ad40dc3093d9ca10cbe58adf5156e15c7433e6bbcfb73283802632208bc35871'),
    ('8cd972287f5ee52ac6efc912b53f39b897b7e1c0cf4e6b6e18ba44114fb3b178',
     '7018d1bdb2aa27bc205e3f40d9eb9b764092957d98ee8b47ce73edc9d4ff1427'),
)
# Epoch, exact represented time, capture sequence. No time tolerance widens scope.
STAGES = ((0, 0., 1), (2, .002, 2), (3, .008, 3), (4, .024000000000000007, 4))


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def qualified_writer_traces(configuration):
    """Frozen protocol inputs; no runtime report, pose or truth is read."""
    if configuration not in dict(QUALIFICATIONS):
        raise ValueError('Unqualified stepped configuration')
    chain = hashlib.sha256(_canonical(dict(version='owned_writer_trace_v1', configuration_sha256=configuration))).hexdigest()
    traces = [chain]
    commands = (
        (dict(operation='set_controls', values=[0., .9, -1.8]*8), dict(operation='step', count=1)),
        (dict(operation='step', count=3),), (dict(operation='step', count=8),),
    )
    for group in commands:
        for event in group:
            chain = hashlib.sha256(b'owned_writer_event_v1\0' + chain.encode('ascii') + b'\0' + _canonical(event)).hexdigest()
        traces.append(chain)
    return tuple(traces)


def validate_policy_identity(policy_id, report_sha256, stage):
    if (policy_id != POLICY_ID or report_sha256 != REPORT_SHA256
            or (stage is not None and (type(stage) is not int or not 0 <= stage < len(STAGES)))):
        raise ValueError('Known stepped policy/report/stage identity required')


def qualification_domain(stage):
    validate_policy_identity(POLICY_ID, REPORT_SHA256, stage)
    epoch, stamp, sequence = (None, None, None) if stage is None else STAGES[stage]
    return dict(width=1920, height=1440, cloud_config_key='1', min_axial_m=MIN_AXIAL_M,
        max_axial_m=MAX_AXIAL_M, source_max_axial_m=10., epoch=epoch, simulation_time_s=stamp,
        capture_sequence=sequence, writer_protocol='e28_two_go2_standing_0_1_4_12_steps_v1',
        scope='exact_qualified_configuration_and_writer_stages_only')


def _matches_capture(capture, audit, stage):
    return (type(stage) is int and 0 <= stage < len(STAGES)
        and dict(QUALIFICATIONS).get(capture.configuration_sha256) == audit
        and (capture.epoch, capture.simulation_time_s, capture.sequence) == STAGES[stage]
        and capture.writer_trace_sha256 == qualified_writer_traces(capture.configuration_sha256)[stage]
        and (capture.robot_id, capture.camera_id, capture.width, capture.height) == ('robot_a', 'A', 1920, 1440))


def validate_stepped_packet(packet):
    validate_policy_identity(packet.policy_id, packet.qualification_report_sha256, packet.qualification_stage)
    if (not _matches_capture(packet.binding.capture, packet.scene_audit_sha256, packet.qualification_stage)
            or packet.seed_provenance != AUTHORED_SEED
            or packet.identity.map_frame_id != WORLD_FRAME or packet.identity.camera_frame_id != CAMERA_FRAME):
        raise ValueError('Positive stepped packet must match its exact qualification')
    points = packet.points_camera
    depth = packet.binding.capture.depth
    count = int(np.count_nonzero(np.isfinite(depth) & (depth > 0) & (depth <= 10.)))
    if (len(points) < 400000 or len(points) != count or not np.isfinite(points).all()
            or np.any(-points[:, 2] < MIN_AXIAL_M) or np.any(-points[:, 2] > MAX_AXIAL_M)):
        raise ValueError('Complete finite qualified point domain required')
    translation, attitude = pose_discrepancy_allowances(
        packet.estimated_world_from_camera, packet.reference_world_from_camera)
    if packet.translation_allowance_m < translation or packet.attitude_allowance_rad < attitude:
        raise ValueError('Copied packet cannot erase the current reference discrepancy')


class SteppedEmpiricalPolicy:
    """One closed qualification sequence tied to actual owned tracker lifecycle."""
    def __init__(self, reference):
        if not isinstance(reference, SceneRGBDReference):
            raise ValueError('Scene-checked owned reference required')
        self._source = reference._source
        self._audit = reference.audit_snapshot()
        self._provider_id = 'stepped-empirical:' + uuid4().hex
        self._localization = None
        self._acquisition = self._source.lifecycle_id
        self._next_stage = 0
        self._refusal = None
        self._history_lost = False

    def _base(self, tracked=None):
        return dict(provider_lifecycle_id=self._provider_id, history_lost=self._history_lost,
            identity=tracked.identity if isinstance(tracked, TrackedCameraPose) else None,
            seed_provenance=tracked.seed_provenance if isinstance(tracked, TrackedCameraPose) else None,
            scene_audit_sha256=self._audit['audit_sha256'], policy_id=POLICY_ID,
            qualification_report_sha256=REPORT_SHA256)

    def _note_support(self, support):
        if isinstance(support, PoseChainSupport) and support.state in ('unobservable_motion', 'unobservable_history'):
            self._history_lost = True

    def refusal(self, reason, *, status='unavailable', tracked=None, latch=False, support=None):
        self._note_support(support)
        if latch and self._refusal is None:
            self._refusal = reason
        return dict(**self._base(tracked), status=status, reason=reason)

    def _prepare(self, exposure, tracked, support, candidate):
        """Internal preparation only: caller must mint binding after postchecks."""
        import mujoco

        self._note_support(support)

        def fail(reason):
            return self.refusal(reason, tracked=tracked, latch=True)

        if self._history_lost:
            return fail('pose_history_unobservable')
        if self._refusal is not None:
            return fail('stepped_policy_latched:' + self._refusal)
        if not self._source._deciding:
            return fail('policy_preparation_outside_owned_decision')
        if not isinstance(tracked, TrackedCameraPose) or not isinstance(support, PoseChainSupport):
            return fail('missing_typed_tracking_or_rank')
        if self._localization is None:
            self._localization = tracked.identity.localization_lifecycle_id
        if (exposure.lifecycle_id != self._acquisition
                or tracked.identity != capture_identity(exposure, localization_lifecycle_id=self._localization)
                or tracked.seed_provenance != AUTHORED_SEED):
            return fail('tracking_capture_frame_seed_or_lifecycle_mismatch')
        if self._next_stage >= len(STAGES):
            return fail('qualified_stepped_protocol_exhausted')
        if (self._audit['world_frame_id'] != WORLD_FRAME
                or not _matches_capture(exposure, self._audit['audit_sha256'], self._next_stage)):
            return fail('unqualified_source_audit_or_writer_stage')
        if (mujoco.__version__, cv2.__version__, np.__version__) != VERSIONS:
            return fail('unqualified_software_versions')
        error = navigation_support_error(support.snapshot(), exposure.simulation_time_s, .010)
        expected_state = 'seeded' if self._next_stage == 0 else 'observable'
        if error is not None or support.state != expected_state or support.observed_at_s != exposure.simulation_time_s:
            return fail(error or 'tracking_support_wrong_stage_or_time')
        status, reason, reference_pose, _, points_bytes = candidate
        if status != 'candidate':
            return fail('independent_reference_unavailable:' + reason)
        points = np.frombuffer(points_bytes, dtype='<f8').reshape(-1, 3)
        valid = np.isfinite(exposure.depth) & (exposure.depth > 0) & (exposure.depth <= 10.)
        if (len(points) < 400000 or len(points) != int(np.count_nonzero(valid))
                or not np.isfinite(points).all() or np.any(-points[:, 2] < MIN_AXIAL_M)
                or np.any(-points[:, 2] > MAX_AXIAL_M)):
            return fail('outside_qualified_complete_cloud_domain')
        try:
            translation, attitude = pose_discrepancy_allowances(tracked.world_from_camera, reference_pose)
        except ValueError:
            return fail('invalid_or_nonfinite_pose_discrepancy')
        result = dict(**self._base(tracked), status='experimental_support', reason='qualified_stepped_empirical_policy',
            qualification_stage=self._next_stage, estimated_world_from_camera=tracked.world_from_camera,
            reference_world_from_camera=reference_pose, translation_allowance_m=translation,
            attitude_allowance_rad=attitude, surface_support_allowance_m=SURFACE_WITNESS_M, _points_bytes=points_bytes)
        self._next_stage += 1
        return result
