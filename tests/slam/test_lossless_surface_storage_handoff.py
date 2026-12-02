"""Paired raw/compressed storage on actual already-qualified Go2 camera cases.

Unit-render integration, not a new sensor qualification or live exploration.
"""
import datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import time
import zlib

import numpy as np
import pytest

from src.bridge.capture_session import OwnedCaptureSession
from src.slam.empirical_surface_history import EmpiricalSurfaceMap, SurfaceHistoryUnavailable
from src.slam.surface_sample_storage import BLOCK_ENCODING, BLOCK_ROWS
from src.slam.owned_slam_reference import OwnedSLAMReference
from src.slam.scene_rgbd_reference import SceneRGBDReference, CAMERAS, WIDTH, HEIGHT
from src.slam.stepped_empirical_policy import POLICY_ID
from tests.slam.test_landmark_oblique_performance import cv_workers
from tests.slam.test_owned_rgb_reference_campaign import fixture
from tests.slam.test_stepped_owned_slam_campaign import CASES, nominal_biased_seed


def semantic_entry(entry):
    return {k:v for k,v in entry.items() if k not in (
        'map_id', 'insertion_id', 'storage_encoding', 'storage_manifest_sha256', 'encoded_sample_bytes')}


@pytest.mark.timeout(420)
def test_actual_go2_packets_have_identical_history_and_meet_frozen_storage_target():
    destination = os.environ.get('ARGUS_LOSSLESS_SURFACE_ARTIFACTS')
    folder = None if destination is None else Path(destination)
    if folder:folder.mkdir(parents=True, exist_ok=False)
    start = time.perf_counter()
    report = dict(version='e31_lossless_surface_storage_handoff_v1', observed_revision=subprocess.check_output(
        ['git','rev-parse','HEAD'], text=True).strip(), sequences=[], controls=[],
        python_version=platform.python_version(), zlib_build=zlib.ZLIB_VERSION, zlib_runtime=zlib.ZLIB_RUNTIME_VERSION,
        repeats_qualified_cases=True, new_reserved_calibration=False, live_exploration_attempts=0,
        operational_evidence_ready=False, frozen_max_payload_ratio=.75, complete=False)
    def save():
        if folder:(folder/'report.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    def archive_batch(label, batch):
        storage = batch._storage; metadata = storage.manifest()
        metadata['manifest_sha256'] = storage.manifest_sha256
        if folder:
            with (folder/(label+'-payload.bin')).open('wb') as output:
                for block in storage.blocks:output.write(block.payload)
            (folder/(label+'-manifest.json')).write_text(json.dumps(metadata, indent=2)+'\n', encoding='utf-8')
        return metadata
    save()
    with cv_workers(16):
        for name, _, position, yaw in CASES:
            xml, assets, _ = fixture(position, yaw)
            if folder:(folder/(name+'.xml')).write_text(xml, encoding='utf-8')
            sequence = dict(id=name, insertions=[]); report['sequences'].append(sequence)
            with OwnedCaptureSession(xml, CAMERAS, assets=assets, width=WIDTH, height=HEIGHT) as source:
                reference = SceneRGBDReference(source, xml, assets, CAMERAS, world_frame_id='connected-left-authored-v1')
                adapter = OwnedSLAMReference(reference, initial_pose=nominal_biased_seed(position,yaw), empirical_policy=POLICY_ID)
                raw = EmpiricalSurfaceMap(map_frame_id='connected-left-authored-v1')
                packed = EmpiricalSurfaceMap(map_frame_id='connected-left-authored-v1', storage_encoding=BLOCK_ENCODING)
                prefixes = [[], []]; total = 0; maximum = None
                for stage, count in enumerate((0,1,3,8)):
                    if stage == 1:source.set_controls([0.,.9,-1.8]*8)
                    if count:source.step(count)
                    before = time.perf_counter(); capture = source.capture('A'); capture_wall = time.perf_counter()-before
                    result = adapter.process_capture(capture); packet = result.empirical
                    assert result.status == 'processed' and packet.status == 'experimental_support'
                    row = dict(id=f'{name}-{stage}', capture=capture.snapshot(), observation=result.snapshot(),
                               capture_wall_s=capture_wall, owned_processing_wall_s=result.elapsed_wall_s, stores=[])
                    sequence['insertions'].append(row); save()
                    for index, store in enumerate((raw, packed)):
                        before = time.perf_counter()
                        outcome = store.insert(packet, source=source, expected_identity=packet.identity)
                        elapsed = time.perf_counter()-before; history = store.history_snapshot()
                        row['stores'].append(dict(outcome=outcome.snapshot(), history=history, insertion_wall_s=elapsed));save()
                        assert outcome.status == 'committed', outcome.reason
                        assert history['entries'][:-1] == prefixes[index]
                        prefixes[index] = history['entries']
                    a, b = raw.diagnostic_batches()[-1], packed.diagnostic_batches()[-1]
                    assert b._samples_bytes == b'' and b._storage is not None
                    assert a.samples_sha256 == b.samples_sha256 and a.point_count == b.point_count == len(packet.points_camera)
                    chunks = 0; verified_rows = 0; batch_max = 0.
                    for left, right in zip(a.iter_sample_blocks(), b.iter_sample_blocks(), strict=True):
                        assert left.tobytes() == right.tobytes()
                        assert len(right) <= BLOCK_ROWS and not right.flags.writeable
                        chunks += 1; verified_rows += len(right); batch_max = max(batch_max, float(right[:,3].max()))
                    assert verified_rows == a.point_count and chunks > 0
                    maximum = batch_max if maximum is None else max(maximum, batch_max)
                    total += verified_rows
                    ah, bh = raw.history_snapshot(), packed.history_snapshot()
                    assert semantic_entry(ah['entries'][-1]) == semantic_entry(bh['entries'][-1])
                    for history in (ah, bh):
                        assert history['retained_observation_support_allowance_m'] == maximum
                        assert history['committed_sample_count'] == history['retained_sample_count'] == total
                        assert history['historical_map_bound_m'] is history['current_environment_map_bound_m'] is None
                        assert not history['empty_space_verified'] and not history['collision_clearance_verified']
                        assert not history['operational_updates_allowed']
                    assert ah['storage_bytes'] == bh['logical_sample_bytes'] == total*32
                    row.update(verified_rows=verified_rows, verified_chunks=chunks,
                               encoded_manifest=archive_batch(row['id'], b))
                    if folder:
                        before = time.perf_counter()
                        np.savez_compressed(folder/(row['id']+'-capture.npz'), rgb=capture.rgb, depth=capture.depth)
                        np.savez_compressed(folder/(row['id']+'-points.npz'), points_camera=packet.points_camera)
                        row['archive_wall_s'] = time.perf_counter()-before
                    if stage == 0:
                        duplicate = packed.insert(packet, source=source, expected_identity=packet.identity)
                        assert duplicate.status == 'refused' and packed.history_snapshot() == bh
                        report['controls'].append(dict(id=name+'-duplicate', outcome=duplicate.snapshot(), history=bh))
                        broken = EmpiricalSurfaceMap(map_frame_id='connected-left-authored-v1', storage_encoding=BLOCK_ENCODING)
                        write = broken._write_batch
                        def fail(batch):write(batch);raise RuntimeError('injected after actual compressed append')
                        broken._write_batch = fail
                        failed = broken.insert(packet, source=source, expected_identity=packet.identity)
                        failure_history = broken.history_snapshot()
                        retry = broken.insert(packet, source=source, expected_identity=packet.identity)
                        report['controls'].append(dict(id=name+'-partial-write', outcome=failed.snapshot(),
                            retry=retry.snapshot(), history=failure_history,
                            encoded_manifest=archive_batch(name+'-partial-write', broken.diagnostic_batches()[0])))
                        assert failed.status == retry.status == 'unavailable'
                        assert failure_history['committed_revision'] == 0 and failure_history['uncommitted_batch_count'] == 1
                        assert failure_history['retained_sample_count'] == b.point_count
                        assert failure_history['retained_observation_support_allowance_m'] is None
                        assert broken.diagnostic_batches()[0].samples_sha256 == b.samples_sha256
                        with pytest.raises(SurfaceHistoryUnavailable):broken.verify_storage()
                        del broken
                    save();print(row['id'], 'paired exact rows', verified_rows, 'payload ratio', bh['storage_bytes']/ah['storage_bytes'], flush=True)
                raw.verify_storage();packed.verify_storage()
                sequence.update(raw_history=raw.history_snapshot(), compressed_history=packed.history_snapshot())
                sequence['payload_ratio'] = sequence['compressed_history']['storage_bytes']/sequence['raw_history']['storage_bytes']
                sequence['storage_target_passed'] = sequence['payload_ratio'] <= .75
                source.step();capture = source.capture('A');outside = adapter.process_capture(capture)
                before = packed.history_snapshot()
                refusal = packed.insert(outside.empirical, source=source, expected_identity=outside.tracked.identity)
                report['controls'].append(dict(id=name+'-outside-protocol', capture=capture.snapshot(),
                    observation=outside.snapshot(), outcome=refusal.snapshot(), history=packed.history_snapshot()))
                assert refusal.status == 'refused' and packed.history_snapshot() == before
                save()
    report.update(paired_insertions=sum(len(s['insertions']) for s in report['sequences']),
                  paired_points=sum(s['compressed_history']['committed_sample_count'] for s in report['sequences']),
                  elapsed_wall_s=time.perf_counter()-start,
                  finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    report['complete'] = report['paired_insertions'] == 8 and len(report['controls']) == 6 and all(
        s['storage_target_passed'] for s in report['sequences'])
    if folder:
        report['artifact_sha256'] = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir() if p.name != 'report.json'}
    save()
    assert report['complete'], 'Frozen storage target or paired validation failed; preserve outcomes without retuning'
