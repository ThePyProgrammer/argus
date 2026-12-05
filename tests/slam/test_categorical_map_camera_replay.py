"""Reacquire the frozen #14 camera archive through the owned #19 consumer path."""

from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import time

import cv2
import mujoco
import numpy as np
import pytest

from src.bridge.capture_session import OwnedCaptureSession
from src.exploration.surface_navigation_preview import surface_navigation_preview
from src.slam.empirical_surface_history import EmpiricalSurfaceMap
from src.slam.owned_slam_reference import OwnedSLAMReference
from src.slam.scene_rgbd_reference import CAMERAS, HEIGHT, WIDTH, SceneRGBDReference
from src.slam.stepped_empirical_policy import POLICY_ID
from src.slam.surface_evidence_grid import SurfaceGridSpec, project_surface_history
from tests.slam.test_landmark_oblique_performance import cv_workers
from tests.slam.test_stepped_owned_slam_campaign import CASES, nominal_biased_seed


ARCHIVE_DIGEST = 'c6c1f40c8e9fb86b1122706c0e4fefd2727f292656e8fbc9edebb154bbfce59d'
REPLAY_CASES = (
    'clear-baseline', 'clear-farther-return', 'occupied-centre', 'occupied-lower-corner',
    'occupied-lateral-edge', 'occupied-far-face', 'occupied-upper-corner', 'occluded-empty',
    'occluded-occupied', 'outside-small-feature', 'outside-render-excluded',
)


@pytest.mark.timeout(240)
def test_actual_camera_replay_keeps_unsupported_regions_unknown():
    archive_path = os.environ.get('ARGUS_CATEGORICAL_MAP_ARCHIVE')
    output_path = os.environ.get('ARGUS_CATEGORICAL_MAP_ARTIFACTS')
    if not archive_path or not output_path:
        pytest.skip('Point ARGUS_CATEGORICAL_MAP_ARCHIVE at the frozen #14 archive and set a fresh output path')
    archive = Path(archive_path).resolve()
    output = Path(output_path).resolve()
    output.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    report = dict(revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                  source_report_sha256=ARCHIVE_DIGEST, cases={}, complete=False,
                  mujoco=mujoco.__version__, opencv=cv2.__version__, numpy=np.__version__,
                  live_exploration_attempts=0, physics_steps=0)

    def save():
        (output / 'report.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n',
                                           encoding='utf-8')

    save()
    archived_report = (archive / 'report.json').read_bytes()
    assert sha256(archived_report).hexdigest() == ARCHIVE_DIGEST
    original = json.loads(archived_report)
    paths = original['artifact_sha256']
    actual_paths = {item.relative_to(archive).as_posix() for item in archive.rglob('*')
                    if item.is_file() and item != archive / 'report.json'}
    assert actual_paths == set(paths)
    for name, expected in paths.items():
        assert sha256((archive / name).read_bytes()).hexdigest() == expected, name
    report['source_artifact_count'] = len(paths)
    assert original['complete'] and tuple(original['cases']) == REPLAY_CASES
    assets = {name.removeprefix('assets/'): (archive / name).read_bytes()
              for name in paths if name.startswith('assets/')}
    _, _, position, yaw = CASES[0]
    grid_spec = SurfaceGridSpec('connected-left-authored-v1', (-16., -16.), .125, 256, 256, 0., 2.)
    with cv_workers(16):
        for name in REPLAY_CASES:
            case_start = time.perf_counter()
            checks = {}
            row = dict(checks=checks)
            report['cases'][name] = row
            save()
            xml = (archive / f'{name}.xml').read_text(encoding='utf-8')
            with OwnedCaptureSession(xml, CAMERAS, assets=assets, width=WIDTH, height=HEIGHT) as source:
                capture = source.capture('A')
                archived_capture = original['cases'][name]['capture']
                row['capture'] = capture.snapshot()
                with np.load(archive / f'{name}.npz', allow_pickle=False) as recorded:
                    old_depth, old_rgb = recorded['depth'], recorded['rgb']
                checks['depth_reproduced'] = capture.depth.tobytes() == old_depth.tobytes()
                row['rgb_reproduced'] = capture.rgb.tobytes() == old_rgb.tobytes()
                if not checks['depth_reproduced'] or not row['rgb_reproduced']:
                    np.savez_compressed(output / f'{name}-reacquired.npz', rgb=capture.rgb, depth=capture.depth)
                checks['original_configuration'] = capture.configuration_sha256 == archived_capture['configuration_sha256']
                checks['fresh_initial_capture'] = (capture.capture_id != archived_capture['capture_id']
                                                   and capture.sequence == 1 and capture.simulation_time_s == 0)
                surface = EmpiricalSurfaceMap(map_frame_id=grid_spec.map_frame_id)
                archive_attempts = [surface.insert(value, source=source, expected_identity=None)
                                    for value in (archived_capture, old_depth)]
                row['archive_insertion_attempts'] = [attempt.snapshot() for attempt in archive_attempts]
                checks['archive_only_refused'] = all(attempt.reason == 'typed_packet_and_owned_source_required'
                                                     for attempt in archive_attempts)
                reference = SceneRGBDReference(source, xml, assets, CAMERAS, world_frame_id=grid_spec.map_frame_id)
                tracker = OwnedSLAMReference(reference, initial_pose=nominal_biased_seed(position, yaw),
                                             empirical_policy=POLICY_ID)
                packet = tracker.process_capture(capture).empirical
                assert packet is not None
                inserted = surface.insert(packet, source=source, expected_identity=packet.identity)
                row['insertion'] = inserted.snapshot()
                is_baseline = name == 'clear-baseline'
                checks['expected_append'] = (inserted.status == ('committed' if is_baseline else 'refused')
                                             and inserted.committed_revision == int(is_baseline))
                before_projection = time.perf_counter()
                view = project_surface_history(surface, grid_spec, expected_map_id=surface.map_id)
                row['projection_wall_s'] = time.perf_counter() - before_projection
                before_preview = time.perf_counter()
                preview = surface_navigation_preview(surface, view, start_world=[-4., -2.], goal_world=[-3., -2.])
                row['preview_wall_s'] = time.perf_counter() - before_preview
                grid, navigation = view.snapshot(), preview.snapshot()
                row.update(grid=grid, navigation=navigation, wall_s=time.perf_counter() - case_start)
                checks['expected_support'] = (grid['support_cells'] > 0) == is_baseline and grid['unknown_cells'] > 0
                checks['no_free_route'] = (grid['free_cells'] == navigation['free_cells'] == 0
                                           and navigation['frontier_count'] == navigation['reachable_cells'] == 0
                                           and navigation['candidate_route'] is None
                                           and not navigation['operational_updates_allowed'])
                checks['verified_consumer_path'] = (
                    preview.refusal_reasons == ('supported_free_space_unavailable',
                                                'scene_persistence_unavailable',
                                                'collision_representation_unavailable')
                    and preview.support_blocker_cells == grid['support_cells']
                )
            save()
    depths = {name: row['capture']['depth_digest'] for name, row in report['cases'].items()}
    report['occluded_depths_equal'] = depths['occluded-empty'] == depths['occluded-occupied']
    report['outside_depths_equal_to_baseline'] = all(
        depths[name] == depths['clear-baseline'] for name in ('outside-small-feature', 'outside-render-excluded')
    )
    report['complete'] = (report['occluded_depths_equal'] and report['outside_depths_equal_to_baseline']
                          and all(all(row['checks'].values()) for row in report['cases'].values()))
    report['elapsed_wall_s'] = time.perf_counter() - started
    report['finished_utc'] = datetime.now(timezone.utc).isoformat()
    save()
    assert report['complete'], f'Preserve camera replay results in {output}'
