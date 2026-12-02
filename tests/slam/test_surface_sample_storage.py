"""Byte-level codec controls: synthetic data, no sensor accuracy premises."""
from dataclasses import FrozenInstanceError, replace
import hashlib
import zlib

import numpy as np
import pytest

from src.slam.surface_sample_storage import (
    BLOCK_ROWS, ROW_BYTES, LosslessSampleStorage, SampleBlock, SampleStorageError, sample_digest,
)


def signed_manifest(storage, **changes):
    changed = replace(storage, **changes)
    return replace(changed, manifest_sha256=changed._manifest_digest())


@pytest.mark.parametrize('rows', (0, 1, 65535, 65536, 65537, 131077))
def test_exact_bits_and_bounded_blocks(rows):
    # Deliberately includes signed zero, NaNs, infinities and arbitrary IEEE bits.
    values = np.resize(np.array([0, 1 << 63, 0x7ff0000000000000, 0x7ff8123400000001,
                                0xffffffffffffffff, 0x123456789abcdef0], dtype='<u8'), rows * 4)
    raw = values.tobytes(); storage = LosslessSampleStorage.encode(raw)
    assert storage.point_count == rows and storage.samples_sha256 == sample_digest(raw)
    assert storage.materialize() == raw
    assert all(len(b) <= BLOCK_ROWS * ROW_BYTES for b in storage.iter_raw_blocks())
    assert storage.storage_bytes <= len(raw)
    # Independent byte-plane inverse, not the implementation's decoder.
    pieces = []
    for block in storage.blocks:
        if block.mode == 'raw':
            pieces.append(block.payload)
        else:
            planes = zlib.decompress(block.payload)
            inverse = bytes(planes[column * block.rows + row]
                            for row in range(block.rows) for column in range(ROW_BYTES))
            pieces.append(inverse)
    assert b''.join(pieces) == raw
    assert storage.__dict__.keys() == {'blocks', 'point_count', 'samples_sha256', 'manifest_sha256'}
    with pytest.raises(FrozenInstanceError):storage.point_count = 12


def test_raw_fallback_and_invalid_input():
    raw = np.random.default_rng(1234).bytes(BLOCK_ROWS * ROW_BYTES + ROW_BYTES)
    storage = LosslessSampleStorage.encode(raw)
    assert all(b.mode == 'raw' for b in storage.blocks)
    assert storage.storage_bytes == len(raw) and storage.materialize() == raw
    for bad in (bytearray(raw), b'x', np.zeros((2, 4))):
        with pytest.raises(SampleStorageError):LosslessSampleStorage.encode(bad)


@pytest.mark.parametrize('fault', ('payload', 'payload_hash', 'decoded_hash', 'mode', 'zero_rows',
                                 'bool_rows', 'oversize_rows', 'short_raw', 'oversize_payload'))
def test_block_metadata_and_corruption(fault):
    storage = LosslessSampleStorage.encode(bytes(4096 * ROW_BYTES)); block = storage.blocks[0]
    changes = {
        'payload':dict(payload=b'!' + block.payload[1:]),
        'payload_hash':dict(payload_sha256='0' * 64),
        'decoded_hash':dict(decoded_sha256='0' * 64),
        'mode':dict(mode='quantized'), 'zero_rows':dict(rows=0), 'bool_rows':dict(rows=True),
        'oversize_rows':dict(rows=BLOCK_ROWS + 1), 'short_raw':dict(mode='raw'),
        'oversize_payload':dict(payload=bytes(4096 * ROW_BYTES + 1)),
    }
    changed = replace(block, **changes[fault])
    with pytest.raises(SampleStorageError):changed.decode()


@pytest.mark.parametrize('fault', ('truncated', 'trailing', 'concatenated', 'overexpansion', 'invalid'))
def test_bounded_stream_rejects_even_when_payload_hash_is_consistent(fault):
    block = LosslessSampleStorage.encode(bytes(4096 * ROW_BYTES)).blocks[0]
    payload = {'truncated':block.payload[:-1], 'trailing':block.payload + b'trailing',
               'concatenated':block.payload + block.payload,
               'overexpansion':zlib.compress(bytes(8192 * ROW_BYTES), level=1),
               'invalid':b'not a zlib stream'}[fault]
    changed = replace(block, payload=payload, payload_sha256=hashlib.sha256(payload).hexdigest())
    with pytest.raises(SampleStorageError):changed.decode()


@pytest.mark.parametrize('fault', ('manifest', 'missing', 'order', 'count', 'bool_count', 'logical_hash', 'rows'))
def test_manifest_order_and_whole_logical_digest(fault):
    raw = bytes(BLOCK_ROWS * ROW_BYTES) + bytes([1]) * (BLOCK_ROWS * ROW_BYTES) + bytes(ROW_BYTES)
    storage = LosslessSampleStorage.encode(raw)
    if fault == 'manifest':changed = replace(storage, manifest_sha256='0' * 64)
    elif fault == 'missing':changed = signed_manifest(storage, blocks=storage.blocks[:-1])
    elif fault == 'order':changed = replace(storage, blocks=(storage.blocks[1], storage.blocks[0], storage.blocks[2]))
    elif fault == 'count':changed = signed_manifest(storage, point_count=storage.point_count + 1)
    elif fault == 'bool_count':changed = replace(storage, point_count=True)
    elif fault == 'logical_hash':changed = signed_manifest(storage, samples_sha256='0' * 64)
    else:changed = signed_manifest(storage, blocks=(replace(storage.blocks[0], rows=1),) + storage.blocks[1:])
    with pytest.raises(SampleStorageError):changed.verify()


def test_reordered_blocks_with_updated_manifest_still_fail_original_logical_digest():
    raw = bytes(BLOCK_ROWS * ROW_BYTES) + bytes([1]) * (BLOCK_ROWS * ROW_BYTES)
    storage = LosslessSampleStorage.encode(raw)
    changed = signed_manifest(storage, blocks=storage.blocks[::-1])
    with pytest.raises(SampleStorageError, match='logical_sample_digest_mismatch'):changed.verify()
