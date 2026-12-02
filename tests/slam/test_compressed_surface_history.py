"""E31 storage conformance with E30's explicitly synthetic source/pose premises."""
from dataclasses import replace

import numpy as np
import pytest

from src.slam.empirical_surface_history import EmpiricalSurfaceMap, SurfaceHistoryUnavailable
from src.slam.surface_sample_storage import BLOCK_ENCODING, RAW_ENCODING, LosslessSampleStorage
from tests.bridge.test_capture_session import fake_renderer
from tests.slam.test_stepped_empirical_policy import direct, recipe, synthetic_pixels, evaluate, advance
from tests.slam.test_empirical_surface_history import WORLD, insert


def compressed():
    return EmpiricalSurfaceMap(map_frame_id=WORLD, storage_encoding=BLOCK_ENCODING)


def test_same_samples_stamps_and_retained_bias_without_raw_duplicate(direct):
    raw = EmpiricalSurfaceMap(map_frame_id=WORLD); packed = compressed(); source = direct[0]
    old_max = None; prefixes = [[], []]
    for stage in range(4):
        if stage:advance(source, stage)
        pose = np.eye(4); pose[0, 3] = .08 if stage != 1 else 0
        packet = evaluate(direct, stage, pose=pose)
        for index, store in enumerate((raw, packed)):
            assert insert(store, packet, source).status == 'committed'
            history = store.history_snapshot()
            assert history['entries'][:-1] == prefixes[index]
            prefixes[index] = history['entries']
        a, b = raw.retained_batches()[-1], packed.retained_batches()[-1]
        assert a.samples.tobytes() == b.samples.tobytes()
        assert a.samples_sha256 == b.samples_sha256 and b._samples_bytes == b''
        assert b._storage is not None and not b.samples.flags.writeable
        with pytest.raises(ValueError):b.samples.setflags(write=True)
        ah, bh = raw.history_snapshot(), packed.history_snapshot()
        assert ah['retained_observation_support_allowance_m'] == bh['retained_observation_support_allowance_m']
        old_max = bh['retained_observation_support_allowance_m'] if old_max is None else old_max
        assert bh['retained_observation_support_allowance_m'] == old_max
        assert bh['storage_bytes'] < bh['logical_sample_bytes'] == ah['storage_bytes']
        for key in ('current_environment_map_bound_m', 'historical_map_bound_m', 'future_motion_bound_m'):
            assert bh[key] is None
    assert all(len(c) <= 65536 and not c.flags.writeable for c in packed.iter_sample_blocks())
    packed.verify_storage()
    restart = packed.restart_empty()
    assert restart.map_id != packed.map_id and restart.predecessor_map_id == packed.map_id
    assert restart.storage_encoding == BLOCK_ENCODING and restart.history_snapshot()['retained_sample_count'] == 0
    with pytest.raises(AttributeError):packed.storage_encoding = RAW_ENCODING
    with pytest.raises(ValueError):EmpiricalSurfaceMap(map_frame_id=WORLD, storage_encoding='lossy')


@pytest.mark.parametrize('failure', ('encoding', 'write', 'corrupt_after_write', 'commit', 'source_postcheck'))
def test_compressed_failures_preserve_old_records_and_latch_only_after_write(direct, monkeypatch, failure):
    source = direct[0]; store = compressed()
    assert insert(store, evaluate(direct), source).status == 'committed'
    before = store.history_snapshot(); advance(source, 1); packet = evaluate(direct, 1)
    def fail(*args, **kwargs):raise RuntimeError('injected storage failure')
    if failure == 'encoding':monkeypatch.setattr(LosslessSampleStorage, 'encode', fail)
    elif failure == 'commit':monkeypatch.setattr(store, '_commit_entry', fail)
    else:
        original = store._write_batch
        def writer(batch):
            original(batch)
            if failure == 'write':raise RuntimeError('after actual compressed append')
            if failure == 'source_postcheck':source._fault = 'injected after storage'
            if failure == 'corrupt_after_write':
                object.__setattr__(batch._storage, 'manifest_sha256', '0' * 64)
        monkeypatch.setattr(store, '_write_batch', writer)
    result = insert(store, packet, source); after = store.history_snapshot()
    assert after['entries'] == before['entries']
    if failure == 'encoding':assert result.status == 'refused' and after == before
    else:
        assert result.status == after['status'] == 'unavailable'
        assert after['retained_observation_support_allowance_m'] is None
        assert after['uncommitted_batch_count'] == 1 and len(store.diagnostic_batches()) == 2
        assert insert(store, packet, source).status == 'unavailable'


@pytest.mark.parametrize('reader', ('verify', 'chunks', 'batches'))
def test_detected_retained_corruption_invalidates_map_owned_reads(direct, reader):
    store = compressed(); assert insert(store, evaluate(direct), direct[0]).status == 'committed'
    batch = store.diagnostic_batches()[0]
    # Fault injection bypasses frozen dataclasses; not an advertised mutation API.
    block = batch._storage.blocks[0]
    object.__setattr__(block, 'payload', b'!' + block.payload[1:])
    with pytest.raises(SurfaceHistoryUnavailable):
        if reader == 'verify':store.verify_storage()
        elif reader == 'chunks':list(store.iter_sample_blocks())
        else:store.retained_batches()
    assert store.history_snapshot()['status'] == 'unavailable'
    assert store.history_snapshot()['retained_observation_support_allowance_m'] is None
    assert store.diagnostic_batches()[0] is batch


@pytest.mark.parametrize('operation', ('free_sensing_volume', 'floor', 'trajectory', 'free_collision_volume',
                                       'motion_clearance', 'downsample'))
def test_compression_cannot_authorize_unsupported_map_claims(direct, operation):
    store = compressed(); packet = evaluate(direct); before = store.history_snapshot()
    assert insert(store, packet, direct[0], operation=operation).status == 'refused'
    assert store.history_snapshot() == before


def test_missing_stale_frame_lineage_and_rank_remain_unavailable(direct):
    source = direct[0]; packet = evaluate(direct); store = compressed()
    assert store.insert(None, source=source, expected_identity=packet.identity).status == 'refused'
    wrong = EmpiricalSurfaceMap(map_frame_id='wrong', storage_encoding=BLOCK_ENCODING)
    assert insert(wrong, packet, source).status == 'refused'
    assert insert(store, packet, source).status == 'committed'
    advance(source, 1)
    assert insert(store, packet, source).status == 'refused'
    next_packet = evaluate(direct, 1)
    lost = replace(next_packet, status='unavailable', reason='synthetic_rank_loss', history_lost=True,
                   translation_allowance_m=None, attitude_allowance_rad=None, surface_support_allowance_m=None,
                   estimated_world_from_camera=None, reference_world_from_camera=None, _points_bytes=b'')
    assert insert(store, lost, source).status == 'unavailable'
    assert insert(store, next_packet, source).status == 'unavailable'
    other = compressed(); assert insert(other, next_packet, source).status == 'committed'
    advance(source, 2); current = evaluate(direct, 2)
    changed = replace(current, identity=replace(current.identity, localization_lifecycle_id='other'),
                      provider_lifecycle_id='other')
    assert insert(other, changed, source).status == 'unavailable'
    imported = EmpiricalSurfaceMap.from_existing_samples(np.zeros((0, 3)), map_frame_id=WORLD)
    assert imported.history_snapshot()['status'] == 'unavailable'
