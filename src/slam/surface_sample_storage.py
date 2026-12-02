"""Lossless, bounded blocks for retained observation samples, not map evidence.

Byte-plane transposition is a project-authored reversible permutation. Python's
zlib API supplies compression; hashes check cooperative integrity, not source
accuracy or authentication. No decoded sample cache is retained.
"""
from dataclasses import dataclass
import hashlib
import json
import zlib

import numpy as np


RAW_ENCODING = 'raw_float64_v1'
BLOCK_ENCODING = 'byte_shuffle_zlib_blocks_v1'
BLOCK_ROWS = 65536
ROW_BYTES = 32
SAMPLE_HEADER = b'world_xyz_support_radius_float64_v1\0'


class SampleStorageError(ValueError):
    pass


def sample_digest(raw):
    digest = hashlib.sha256(SAMPLE_HEADER)
    digest.update(raw)
    return digest.hexdigest()


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _valid_sha(value):
    return isinstance(value, str) and len(value) == 64 and all(c in '0123456789abcdef' for c in value)


@dataclass(frozen=True)
class SampleBlock:
    rows: int
    mode: str
    payload: bytes
    payload_sha256: str
    decoded_sha256: str

    def metadata(self):
        return dict(rows=self.rows, mode=self.mode, payload_bytes=len(self.payload),
                    payload_sha256=self.payload_sha256, decoded_sha256=self.decoded_sha256)

    def decode(self):
        if (type(self.rows) is not int or not 1 <= self.rows <= BLOCK_ROWS
                or self.mode not in ('raw', 'byte_shuffle_zlib_level1')
                or type(self.payload) is not bytes
                or not _valid_sha(self.payload_sha256) or not _valid_sha(self.decoded_sha256)):
            raise SampleStorageError('invalid_block_metadata')
        expected = self.rows * ROW_BYTES
        if (not 0 < len(self.payload) <= expected
                or (self.mode == 'raw' and len(self.payload) != expected)
                or (self.mode != 'raw' and len(self.payload) >= expected)
                or _sha(self.payload) != self.payload_sha256):
            raise SampleStorageError('invalid_block_payload')
        if self.mode == 'raw':
            raw = self.payload
        else:
            try:
                decoder = zlib.decompressobj()
                shuffled = decoder.decompress(self.payload, expected + 1)
            except zlib.error as error:
                raise SampleStorageError('invalid_zlib_stream') from error
            if (len(shuffled) != expected or not decoder.eof
                    or decoder.unused_data or decoder.unconsumed_tail):
                raise SampleStorageError('incomplete_trailing_or_oversized_stream')
            raw = np.frombuffer(shuffled, dtype=np.uint8).reshape(ROW_BYTES, self.rows).T.copy().tobytes()
        if _sha(raw) != self.decoded_sha256:
            raise SampleStorageError('decoded_block_digest_mismatch')
        return raw


@dataclass(frozen=True)
class LosslessSampleStorage:
    blocks: tuple
    point_count: int
    samples_sha256: str
    manifest_sha256: str

    def manifest(self):
        return dict(version=BLOCK_ENCODING, block_rows=BLOCK_ROWS, row_bytes=ROW_BYTES,
                    point_count=self.point_count, samples_sha256=self.samples_sha256,
                    blocks=[block.metadata() for block in self.blocks])

    def _manifest_digest(self):
        return _sha(json.dumps(self.manifest(), sort_keys=True, separators=(',', ':'),
                               allow_nan=False).encode('ascii'))

    @property
    def storage_bytes(self):
        return sum(len(block.payload) for block in self.blocks)

    def _check_manifest(self):
        if (type(self.point_count) is not int or self.point_count < 0 or type(self.blocks) is not tuple
                or not _valid_sha(self.samples_sha256) or not _valid_sha(self.manifest_sha256)
                or len(self.blocks) != (self.point_count + BLOCK_ROWS - 1) // BLOCK_ROWS):
            raise SampleStorageError('invalid_storage_metadata')
        for index, block in enumerate(self.blocks):
            expected = min(BLOCK_ROWS, self.point_count - index * BLOCK_ROWS)
            if (type(block) is not SampleBlock or type(block.rows) is not int or block.rows != expected
                    or type(block.payload) is not bytes or len(block.payload) > expected * ROW_BYTES):
                raise SampleStorageError('invalid_block_layout')
        if self._manifest_digest() != self.manifest_sha256:
            raise SampleStorageError('manifest_digest_mismatch')

    def iter_raw_blocks(self):
        """Yield verified immutable blocks; exhaust to verify the whole logical hash."""
        self._check_manifest()
        digest = hashlib.sha256(SAMPLE_HEADER)
        for block in self.blocks:
            raw = block.decode()
            digest.update(raw)
            yield raw
        if digest.hexdigest() != self.samples_sha256:
            raise SampleStorageError('logical_sample_digest_mismatch')

    def verify(self):
        for _ in self.iter_raw_blocks():
            pass

    def materialize(self):
        return b''.join(self.iter_raw_blocks())

    @classmethod
    def encode(cls, raw):
        if type(raw) is not bytes or len(raw) % ROW_BYTES:
            raise SampleStorageError('immutable_complete_sample_rows_required')
        blocks = []
        for offset in range(0, len(raw), BLOCK_ROWS * ROW_BYTES):
            part = raw[offset:offset + BLOCK_ROWS * ROW_BYTES]
            rows = len(part) // ROW_BYTES
            shuffled = np.frombuffer(part, dtype=np.uint8).reshape(rows, ROW_BYTES).T.copy().tobytes()
            compressed = zlib.compress(shuffled, level=1)
            payload, mode = ((compressed, 'byte_shuffle_zlib_level1') if len(compressed) < len(part)
                             else (part, 'raw'))
            blocks.append(SampleBlock(rows, mode, payload, _sha(payload), _sha(part)))
        provisional = cls(tuple(blocks), len(raw) // ROW_BYTES, sample_digest(raw), '')
        result = cls(provisional.blocks, provisional.point_count, provisional.samples_sha256,
                     provisional._manifest_digest())
        result.verify()  # Encoding failure is detected before a destination write.
        return result
