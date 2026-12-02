"""Append-only historical surface observations with retained empirical support.

Actual batch writes precede source postchecks and ledger commit. Observation
placement support is not present-day occupancy, scene persistence or clearance.
"""
from dataclasses import asdict, dataclass, field
import hashlib
import json
from threading import RLock
from uuid import uuid4

import numpy as np

from src.bridge.capture_session import OwnedCaptureSession
from src.slam.empirical_map_contract import assess_empirical_map_request
from src.slam.empirical_rgbd_provider import EmpiricalRGBDEvidence, capture_identity
from src.slam.source_map_contract import ObservationIdentity
from src.slam.surface_sample_storage import (
    RAW_ENCODING, BLOCK_ENCODING, BLOCK_ROWS, ROW_BYTES, SAMPLE_HEADER,
    LosslessSampleStorage, SampleStorageError, sample_digest,
)


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _digest(header, payload):
    digest = hashlib.sha256(header)
    digest.update(payload)
    return digest.hexdigest()


def _native(value):
    return json.loads(json.dumps(value, allow_nan=False))


class SurfaceHistoryUnavailable(RuntimeError):
    pass


@dataclass(frozen=True)
class SurfaceHistoryEntry:
    map_id: str
    insertion_id: str
    revision: int
    identity: ObservationIdentity
    provider_lifecycle_id: str
    policy_id: str
    qualification_report_sha256: str
    qualification_stage: int | None
    scene_audit_sha256: str
    seed_provenance: str
    estimated_world_from_camera: tuple
    reference_world_from_camera: tuple
    source_points_sha256: str
    stored_samples_sha256: str
    point_count: int
    translation_allowance_m: float
    attitude_allowance_rad: float
    surface_support_allowance_m: float
    max_camera_range_m: float
    max_sample_support_radius_m: float
    storage_encoding: str = RAW_ENCODING
    storage_manifest_sha256: str | None = None
    encoded_sample_bytes: int = 0

    def snapshot(self):
        return dict(version='retained_empirical_surface_entry_v1', **_native(asdict(self)),
            support_scope='sensing_surface_observation_at_original_capture_time',
            scene_persistence_verified=False, historical_map_bound_m=None, operational_updates_allowed=False)


@dataclass(frozen=True)
class StoredSurfaceBatch:
    """Immutable diagnostic sample data; use the map's ledger/status for support."""
    insertion_id: str
    samples_sha256: str
    _samples_bytes: bytes = field(repr=False)
    _storage: LosslessSampleStorage | None = field(default=None, repr=False)

    @property
    def samples(self):
        """Explicit full materialization for compressed batches; never cached."""
        raw = self._samples_bytes if self._storage is None else self._storage.materialize()
        return np.frombuffer(raw, dtype='<f8').reshape(-1, 4)

    @property
    def point_count(self):
        return len(self._samples_bytes) // ROW_BYTES if self._storage is None else self._storage.point_count

    @property
    def storage_bytes(self):
        return len(self._samples_bytes) if self._storage is None else self._storage.storage_bytes

    def iter_sample_blocks(self):
        """Immutable blocks, at most65536 rows; exhaust for full digest checking."""
        if self._storage is not None:
            if self._samples_bytes or self._storage.samples_sha256 != self.samples_sha256:
                raise SampleStorageError('ambiguous_or_mismatched_batch_storage')
            blocks = self._storage.iter_raw_blocks()
        else:
            blocks = (self._samples_bytes[i:i + BLOCK_ROWS * ROW_BYTES]
                      for i in range(0, len(self._samples_bytes), BLOCK_ROWS * ROW_BYTES))
        digest = hashlib.sha256(SAMPLE_HEADER)
        for raw in blocks:
            if len(raw) % ROW_BYTES:
                raise SampleStorageError('incomplete_sample_rows')
            digest.update(raw)
            yield np.frombuffer(raw, dtype='<f8').reshape(-1, 4)
        if digest.hexdigest() != self.samples_sha256:
            raise SampleStorageError('batch_digest_mismatch')

    def verify(self):
        for _ in self.iter_sample_blocks():
            pass


@dataclass(frozen=True)
class SurfaceInsertion:
    status: str
    reason: str
    map_id: str
    committed_revision: int
    entry: SurfaceHistoryEntry | None = None

    def snapshot(self):
        return dict(version='empirical_surface_insertion_v1', status=self.status, reason=self.reason,
            map_id=self.map_id, committed_revision=self.committed_revision,
            entry=None if self.entry is None else self.entry.snapshot(),
            operational_updates_allowed=False, historical_map_bound_m=None)


@dataclass(frozen=True)
class _Ledger:
    entries: tuple = ()
    owner: tuple | None = None
    maximum_m: float | None = None


class EmpiricalSurfaceMap:
    """Own both stored samples and their capture-time insertion history.

    No voxelization, floor/free/trajectory classification, current occupancy,
    scene-persistence proof, physical collision or motion permission. The map
    exposes no in-place reset: a fresh map has a distinct UUID and empty store.
    """
    def __init__(self, *, map_frame_id, robot_id='robot_a', camera_id='A', predecessor_map_id=None,
                 storage_encoding=RAW_ENCODING):
        if (not all(_text(v) for v in (map_frame_id, robot_id, camera_id))
                or (predecessor_map_id is not None and not _text(predecessor_map_id))):
            raise ValueError('Explicit map frame and valid optional predecessor required')
        if storage_encoding not in (RAW_ENCODING, BLOCK_ENCODING):
            raise ValueError('Unsupported surface storage encoding')
        self._storage_encoding = storage_encoding
        self._map_id = 'empirical-surface-map:' + uuid4().hex
        self._map_frame_id = map_frame_id
        self._robot_id, self._camera_id = robot_id, camera_id
        self._predecessor_map_id = predecessor_map_id
        self._lock = RLock()
        self._batches = ()
        self._ledger = _Ledger()
        self._unknown = None
        self._blocked = None
        self._inserting = False
        self._reading = False
        self._imported_bytes = b''

    @property
    def map_id(self):
        return self._map_id

    @property
    def map_frame_id(self):
        return self._map_frame_id

    @property
    def predecessor_map_id(self):
        return self._predecessor_map_id

    @property
    def storage_encoding(self):
        return self._storage_encoding

    @property
    def capabilities(self):
        return dict(information_contract='retained_empirical_surface_observations_v1',
            append_only=True, per_observation_support=True, immutable_samples=True,
            storage_encoding=self.storage_encoding, lossless_sample_storage=True,
            bounded_sample_reads=True, geometric_compaction=False,
            verified_observation_read_transaction=True,
            voxelization=False, downsampling=False, floor_classification=False,
            current_occupancy=False, ray_free_space=False, scene_persistence=False,
            physical_collision_clearance=False, certified_map_history=False,
            persisted_history_import=False,
            production_exploration_backend_registered=False)

    @classmethod
    def from_existing_samples(cls, points, *, map_frame_id):
        values = np.asarray(points)
        if values.ndim != 2 or values.shape[1] != 3 or values.dtype.kind not in 'fiu' or not np.isfinite(values).all():
            raise ValueError('Finite imported world samples required; their support remains unknown')
        result = cls(map_frame_id=map_frame_id)
        result._imported_bytes = np.asarray(values, dtype='<f8').tobytes(order='C')
        result._unknown = 'imported_samples_without_history_evidence'
        return result

    def imported_samples(self):
        with self._lock:
            return np.frombuffer(self._imported_bytes, dtype='<f8').reshape(-1, 3)

    def restart_empty(self, *, map_frame_id=None):
        """Create new storage/identity; preserve this map and its unavailable state."""
        with self._lock:
            return type(self)(map_frame_id=self.map_frame_id if map_frame_id is None else map_frame_id,
                              robot_id=self._robot_id, camera_id=self._camera_id, predecessor_map_id=self.map_id,
                              storage_encoding=self.storage_encoding)

    def invalidate_history(self, reason):
        """Report an unsupported external mutation; never erase samples/receipts."""
        if not _text(reason):
            raise ValueError('Explicit untracked-change reason required')
        with self._lock:
            if self._unknown is None:
                self._unknown = 'untracked_change:' + reason

    def _reason(self):
        return self._unknown or self._blocked

    def history_snapshot(self):
        with self._lock:
            reason = self._reason()
            status = ('unavailable' if reason else 'transaction_in_progress' if self._inserting
                      else 'experimental_surface_history' if self._ledger.entries else 'unobserved')
            committed = {entry.insertion_id for entry in self._ledger.entries}
            return dict(version='retained_empirical_surface_history_v1', kind='experimental_empirical_history',
                status=status, reason=reason, map_id=self.map_id, map_frame_id=self.map_frame_id,
                robot_id=self._robot_id, camera_id=self._camera_id,
                predecessor_map_id=self.predecessor_map_id, committed_revision=len(self._ledger.entries),
                entries=[entry.snapshot() for entry in self._ledger.entries],
                retained_sample_count=sum(b.point_count for b in self._batches) + len(self._imported_bytes)//24,
                committed_sample_count=sum(e.point_count for e in self._ledger.entries),
                uncommitted_batch_count=sum(b.insertion_id not in committed for b in self._batches),
                storage_encoding=self.storage_encoding,
                storage_bytes=sum(b.storage_bytes for b in self._batches) + len(self._imported_bytes),
                logical_sample_bytes=sum(b.point_count * ROW_BYTES for b in self._batches) + len(self._imported_bytes),
                storage_metric_scope='sample_payload_only_excludes_metadata_and_peak_memory',
                retained_observation_support_allowance_m=self._ledger.maximum_m if status=='experimental_surface_history' else None,
                last_committed_max_support_radius_m=self._ledger.maximum_m,
                correlation_handling='retained_maximum_no_averaging_or_cancellation',
                scope='stored_sensing_surface_observations_at_original_capture_times_only',
                metric_status='unavailable', historical_map_bound_m=None, current_environment_map_bound_m=None,
                scene_persistence_verified=False, occupied_volume_verified=False, empty_space_verified=False,
                collision_clearance_verified=False, future_motion_bound_m=None, operational_updates_allowed=False,
                historical_map_owner='issue_13', map_update_model_owner='issue_19')

    def retained_batches(self):
        with self._lock:
            if self._reason() or self._inserting:
                raise SurfaceHistoryUnavailable(self._reason() or 'transaction_in_progress')
            self.verify_storage()
            return self._batches

    def iter_sample_blocks(self):
        """Verified immutable retained samples; exhaust for complete integrity.

        A partial iterator verifies only visited blocks, not whole-map integrity.
        This read never grants current-world or operational evidence.
        """
        with self._lock:
            if self._reason() or self._inserting:
                raise SurfaceHistoryUnavailable(self._reason() or 'transaction_in_progress')
            batches = self._batches
        try:
            for batch in batches:
                for samples in batch.iter_sample_blocks():
                    with self._lock:
                        if self._reason() or self._inserting:
                            raise SurfaceHistoryUnavailable(self._reason() or 'transaction_in_progress')
                    yield samples
        except SampleStorageError as error:
            with self._lock:
                self._unknown = self._unknown or 'retained_storage_corruption:' + str(error)
            raise SurfaceHistoryUnavailable(self._unknown) from error

    def verify_storage(self):
        with self._lock:
            for _ in self.iter_sample_blocks():
                pass

    def read_retained_observations(self, consumer):
        """Publish a derived candidate only after a complete consistent read.

        The callback gets immutable entries/batches, not simulator handles. A
        read error cannot repair or mutate history. Source time need not remain
        current: these are explicitly past observations, never current occupancy.
        """
        if not callable(consumer):
            raise ValueError('Observation consumer required')
        with self._lock:
            if self._reason() or self._inserting or self._reading:
                raise SurfaceHistoryUnavailable(self._reason() or 'nested_history_transaction')
            ledger, batches = self._ledger, self._batches
            self._reading = True
            def verify_read():
                if (self._reason() or self._ledger is not ledger or self._batches is not batches):
                    raise SurfaceHistoryUnavailable(self._reason() or 'history_changed_during_read')
                if len(ledger.entries) != len(batches):
                    raise SampleStorageError('data_ledger_count_mismatch')
                for entry, batch in zip(ledger.entries, batches):
                    if (entry.map_id != self.map_id or entry.identity.map_frame_id != self.map_frame_id
                            or entry.insertion_id != batch.insertion_id
                            or entry.stored_samples_sha256 != batch.samples_sha256
                            or entry.point_count != batch.point_count):
                        raise SampleStorageError('data_ledger_identity_mismatch')
                    batch.verify()
                if self._reason() or self._ledger is not ledger or self._batches is not batches:
                    raise SurfaceHistoryUnavailable(self._reason() or 'history_changed_during_read')
            try:
                verify_read()
                result = consumer(ledger.entries, batches)
                verify_read()
                return result
            except SampleStorageError as error:
                self._unknown = self._unknown or 'retained_storage_corruption:' + str(error)
                raise SurfaceHistoryUnavailable(self._unknown) from error
            finally:
                self._reading = False

    def diagnostic_batches(self):
        """Raw bytes even after partial failure; this getter supplies no support claim."""
        with self._lock:
            return self._batches

    @staticmethod
    def _owner(packet):
        i = packet.identity
        return (i.source_id, i.lifecycle_id, i.localization_lifecycle_id, i.robot_id, i.camera_id,
                i.clock_id, i.camera_frame_id, i.map_frame_id, i.configuration_sha256,
                packet.provider_lifecycle_id, packet.policy_id, packet.qualification_report_sha256)

    def _materialize(self, packet):
        world, radius = packet.sensing_surface_samples()
        n = len(packet.points_camera)
        if world.shape != (n, 3) or radius.shape != (n,) or not n or not np.isfinite(world).all() or not np.isfinite(radius).all() or np.any(radius < 0):
            raise ValueError('Complete finite surface samples/support required before writing')
        samples = np.column_stack((world, radius)).astype('<f8').tobytes(order='C')
        insertion_id = 'surface-insertion:' + uuid4().hex
        digest = sample_digest(samples)
        storage = LosslessSampleStorage.encode(samples) if self.storage_encoding == BLOCK_ENCODING else None
        batch = StoredSurfaceBatch(insertion_id, digest, samples if storage is None else b'', storage)
        entry = SurfaceHistoryEntry(self.map_id, insertion_id, len(self._ledger.entries)+1,
            packet.identity, packet.provider_lifecycle_id, packet.policy_id, packet.qualification_report_sha256,
            packet.qualification_stage, packet.scene_audit_sha256, packet.seed_provenance,
            packet.estimated_world_from_camera, packet.reference_world_from_camera,
            _digest(b'camera_xyz_float64_v1\0', packet._points_bytes), digest, n,
            packet.translation_allowance_m, packet.attitude_allowance_rad, packet.surface_support_allowance_m,
            float(np.linalg.norm(packet.points_camera, axis=1).max()), float(radius.max()),
            self.storage_encoding, None if storage is None else storage.manifest_sha256, batch.storage_bytes)
        return batch, entry

    def _write_batch(self, batch):
        self._batches = self._batches + (batch,)

    def _commit_entry(self, entry, owner):
        maximum = entry.max_sample_support_radius_m
        if self._ledger.maximum_m is not None:
            maximum = max(maximum, self._ledger.maximum_m)
        self._ledger = _Ledger(self._ledger.entries + (entry,), owner, maximum)

    def insert(self, packet, *, source, expected_identity, clock_uncertainty_s=0., operation='occupied_surface'):
        with self._lock:
            def outcome(status, reason, entry=None):
                return SurfaceInsertion(status, reason, self.map_id, len(self._ledger.entries), entry)

            if self._reason():
                return outcome('unavailable', self._reason())
            if self._inserting or self._reading:
                return outcome('refused', 'nested_map_transaction')
            if not isinstance(packet, EmpiricalRGBDEvidence) or not isinstance(source, OwnedCaptureSession):
                return outcome('refused', 'typed_packet_and_owned_source_required')
            wrote = False
            self._inserting = True

            def write_in_context(binding):
                nonlocal wrote
                if (packet.identity is None or packet.identity != capture_identity(binding.capture,
                        localization_lifecycle_id=packet.identity.localization_lifecycle_id,
                        map_frame_id=packet.identity.map_frame_id)):
                    return outcome('refused', 'packet_binding_identity_mismatch')
                check = assess_empirical_map_request(packet, expected_identity=expected_identity,
                    now_s=source.simulation_time(), operation=operation, clock_uncertainty_s=clock_uncertainty_s)
                if packet.identity != expected_identity or packet.identity.map_frame_id != self.map_frame_id:
                    return outcome('refused', 'map_or_current_observation_frame_mismatch')
                if (packet.identity.robot_id, packet.identity.camera_id) != (self._robot_id, self._camera_id):
                    return outcome('refused', 'map_robot_or_camera_mismatch')
                owner = self._owner(packet)
                if packet.history_lost:
                    if self._ledger.owner is not None and owner != self._ledger.owner:
                        return outcome('refused', 'foreign_lineage_history_loss')
                    self._blocked = 'pose_history_unobservable'
                    return outcome('unavailable', self._blocked)
                if check.status != 'experimental_surface_support':
                    return outcome('refused', ';'.join(check.refusal_reasons))
                if self._ledger.owner is not None and owner != self._ledger.owner:
                    self._blocked = 'source_localization_or_policy_lineage_changed'
                    return outcome('unavailable', self._blocked)
                if self._ledger.entries:
                    previous = self._ledger.entries[-1].identity
                    if any(entry.identity.capture_id==packet.identity.capture_id for entry in self._ledger.entries):
                        return outcome('refused', 'capture_already_inserted')
                    if (packet.identity.sequence <= previous.sequence or packet.identity.epoch < previous.epoch
                            or packet.identity.observed_at_s < previous.observed_at_s):
                        return outcome('refused', 'capture_order_or_clock_regressed')
                batch, entry = self._materialize(packet)
                before = self._batches
                wrote = True  # A throwing writer cannot be assumed to have left data unchanged.
                self._write_batch(batch)
                if (len(self._batches) != len(before)+1 or self._batches[-1] is not batch
                        or any(a is not b for a,b in zip(self._batches[:-1],before))):
                    raise SurfaceHistoryUnavailable('writer_did_not_retain_prepared_append')
                batch.verify()  # Actual retained representation, before source postchecks/ledger commit.
                return entry

            try:
                result = source.use_bound_decision(packet.binding, consumer=write_in_context)
                if isinstance(result, SurfaceInsertion):
                    return result
                if self._reason():
                    raise SurfaceHistoryUnavailable(self._reason())
                before = self._ledger
                owner = self._owner(packet)
                self._commit_entry(result, owner)  # Only after data write AND source postchecks.
                expected_max = result.max_sample_support_radius_m if before.maximum_m is None else max(before.maximum_m,result.max_sample_support_radius_m)
                if (len(self._ledger.entries) != len(before.entries)+1 or self._ledger.entries[-1] is not result
                        or any(a is not b for a,b in zip(self._ledger.entries[:-1],before.entries))
                        or self._ledger.owner != owner or self._ledger.maximum_m != expected_max):
                    raise SurfaceHistoryUnavailable('ledger_did_not_retain_prepared_commit')
                return outcome('committed', 'surface_samples_and_history_committed', result)
            except BaseException as error:
                if wrote:
                    if self._unknown is None:
                        self._unknown = 'insertion_not_committed:' + type(error).__name__
                if self._reason():
                    result = outcome('unavailable', self._reason())
                else:
                    result = outcome('refused', 'prewrite_or_source_context_refused:' + type(error).__name__ + ':' + str(error))
                if not isinstance(error, Exception):
                    raise
                return result
            finally:
                self._inserting = False
