"""Actual qualified Go2/E29 -> retained grid -> real offline consumer checks.

One existing development sequence; no new source calibration or live motion.
"""
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

import numpy as np
import pytest

from src.bridge.capture_session import OwnedCaptureSession
from src.exploration.surface_navigation_preview import surface_navigation_preview
from src.slam.empirical_surface_history import EmpiricalSurfaceMap
from src.slam.owned_slam_reference import OwnedSLAMReference
from src.slam.scene_rgbd_reference import SceneRGBDReference, CAMERAS, WIDTH, HEIGHT
from src.slam.stepped_empirical_policy import POLICY_ID
from src.slam.surface_evidence_grid import SurfaceGridSpec, project_surface_history
from tests.slam.test_landmark_oblique_performance import cv_workers
from tests.slam.test_owned_rgb_reference_campaign import fixture
from tests.slam.test_stepped_owned_slam_campaign import CASES, nominal_biased_seed


def independently_check_boxes(batch, mask, spec):
    """Check every actual sample's intersecting candidates by direct cell tests.

    Different from the difference-accumulator algorithm. Exact-rational boundary
    conformance is tested separately; this is a float64 actual-data crosscheck.
    """
    checked = 0
    for samples in batch.iter_sample_blocks():
        xyz, radius = samples[:, :3], samples[:, 3]
        assert np.all(radius < spec.resolution_m)  # At most adjacent cells here.
        base = np.floor((xyz[:, :2]-spec.origin_xy_m)/spec.resolution_m).astype(int)
        slab = (xyz[:, 2]-radius <= spec.z_max_m) & (xyz[:, 2]+radius >= spec.z_min_m)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                col, row = base[:, 0]+dx, base[:, 1]+dy
                left = spec.origin_xy_m[0]+col*spec.resolution_m
                bottom = spec.origin_xy_m[1]+row*spec.resolution_m
                overlaps = (slab & (xyz[:, 0]-radius <= left+spec.resolution_m)
                    & (xyz[:, 0]+radius >= left) & (xyz[:, 1]-radius <= bottom+spec.resolution_m)
                    & (xyz[:, 1]+radius >= bottom) & (col >= 0) & (col < spec.width)
                    & (row >= 0) & (row < spec.height))
                assert np.all(mask[row[overlaps], col[overlaps]])
                checked += int(overlaps.sum())
    return checked


@pytest.mark.timeout(420)
def test_actual_go2_history_projects_without_inventing_free_navigation():
    destination = os.environ.get('ARGUS_SURFACE_GRID_ARTIFACTS')
    folder = None if destination is None else Path(destination)
    if folder:folder.mkdir(parents=True, exist_ok=False)
    start = time.perf_counter()
    report = dict(version='e32_actual_surface_grid_handoff_v1', observed_revision=subprocess.check_output(
        ['git','rev-parse','HEAD'],text=True).strip(), insertions=[], controls=[],
        repeats_qualified_development_case=True, new_reserved_calibration=False,
        live_exploration_attempts=0, operational_evidence_ready=False, complete=False)
    def save():
        if folder:(folder/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    _, _, position, yaw = CASES[0]
    xml, assets, _ = fixture(position, yaw)
    if folder:(folder/'step-d.xml').write_text(xml,encoding='utf-8')
    grid_spec = SurfaceGridSpec('connected-left-authored-v1',(-16.,-16.),.125,256,256,0.,2.)
    save()
    with cv_workers(16), OwnedCaptureSession(xml,CAMERAS,assets=assets,width=WIDTH,height=HEIGHT) as source:
        reference = SceneRGBDReference(source,xml,assets,CAMERAS,world_frame_id=grid_spec.map_frame_id)
        adapter = OwnedSLAMReference(reference,initial_pose=nominal_biased_seed(position,yaw),empirical_policy=POLICY_ID)
        surface = EmpiricalSurfaceMap(map_frame_id=grid_spec.map_frame_id)
        previous = None
        for stage, steps in enumerate((0,1,3,8)):
            if stage == 1:source.set_controls([0.,.9,-1.8]*8)
            if steps:source.step(steps)
            begin=time.perf_counter();capture=source.capture('A');capture_wall=time.perf_counter()-begin
            result=adapter.process_capture(capture);packet=result.empirical
            assert result.status=='processed' and packet.status=='experimental_support'
            before=time.perf_counter();outcome=surface.insert(packet,source=source,expected_identity=packet.identity)
            insert_wall=time.perf_counter()-before
            assert outcome.status=='committed'
            begin=time.perf_counter();view=project_surface_history(surface,grid_spec,expected_map_id=surface.map_id)
            projection_wall=time.perf_counter()-begin
            begin=time.perf_counter();preview=surface_navigation_preview(surface,view,start_world=[-4.,-2.],goal_world=[-3.,-2.])
            consumer_wall=time.perf_counter()-begin
            row=dict(id=f'step-d-{stage}',capture=capture.snapshot(),observation=result.snapshot(),
                insertion=outcome.snapshot(),history=surface.history_snapshot(),projection=view.snapshot(),consumer=preview.snapshot(),
                capture_wall_s=capture_wall,processing_wall_s=result.elapsed_wall_s,insertion_wall_s=insert_wall,
                projection_wall_s=projection_wall,consumer_wall_s=consumer_wall)
            report['insertions'].append(row);save()
            assert view.snapshot()['support_cells']>=1 and view.snapshot()['unknown_cells']>=1
            assert view.snapshot()['free_cells']==0 and len(view.observations)==stage+1
            assert all(o.entry==entry for o,entry in zip(view.observations,surface._ledger.entries,strict=True))
            assert preview.frontier_count==preview.reachable_cells==0 and preview.candidate_route is None
            assert not preview.snapshot()['operational_updates_allowed']
            if previous is not None:
                assert previous.observations==view.observations[:-1]
                assert np.all(view.states[previous.states.astype(bool)])
            batch=surface.diagnostic_batches()[-1];mask=np.frombuffer(view.observations[-1]._mask_bytes,np.uint8).reshape(256,256)
            row['independent_sample_cell_checks']=independently_check_boxes(batch,mask,grid_spec)
            assert row['independent_sample_cell_checks']>0
            if folder:
                begin=time.perf_counter()
                np.savez_compressed(folder/(row['id']+'-capture.npz'),rgb=capture.rgb,depth=capture.depth)
                np.savez_compressed(folder/(row['id']+'-points.npz'),points_camera=packet.points_camera)
                np.savez_compressed(folder/(row['id']+'-samples.npz'),samples=batch.samples)
                np.savez_compressed(folder/(row['id']+'-grid.npz'),states=view.states,
                    observation_masks=np.stack([np.frombuffer(o._mask_bytes,np.uint8).reshape(256,256) for o in view.observations]))
                row['archive_wall_s']=time.perf_counter()-begin
            if previous is not None:
                stale=surface_navigation_preview(surface,previous,start_world=[-4.,-2.],goal_world=[-3.,-2.])
                assert stale.refusal_reasons==('stale_or_foreign_projection',)
                report['controls'].append(dict(id=row['id']+'-stale-view',result=stale.snapshot()))
            # A negative/free assertion from a genuine packet is still unsupported.
            before=surface.history_snapshot()
            refused=surface.insert(packet,source=source,expected_identity=packet.identity,operation='free_sensing_volume')
            assert refused.status=='refused' and surface.history_snapshot()==before
            report['controls'].append(dict(id=row['id']+'-free-request',result=refused.snapshot()))
            previous=view;save();print(row['id'],'support',view.snapshot()['support_cells'],'unknown',view.snapshot()['unknown_cells'],'route',preview.candidate_route,flush=True)
        surface.invalidate_history('unit_control_untracked_frame_change')
        unavailable=surface_navigation_preview(surface,previous,start_world=[-4.,-2.],goal_world=[-3.,-2.])
        assert unavailable.refusal_reasons[0].startswith('history_unavailable:')
        report['controls'].append(dict(id='invalidated-map',result=unavailable.snapshot(),history=surface.history_snapshot()))
        report['final_valid_projection']=previous.snapshot()
    report.update(complete=len(report['insertions'])==4 and len(report['controls'])==8,
        committed_points=sum(row['insertion']['entry']['point_count'] for row in report['insertions']),
        elapsed_wall_s=time.perf_counter()-start,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    if folder:report['artifact_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir() if p.name!='report.json'}
    save();assert report['complete']
