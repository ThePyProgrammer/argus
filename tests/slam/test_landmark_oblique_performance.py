"""D14-6 oblique textures and scoped OpenCV worker-budget diagnosis.

Worker settings are changed only in this isolated test process and restored on
every exit. Neither the reference library nor production navigation configures
global OpenCV workers. All images are unit-test renders; truth is scoring-only.
"""
from contextlib import contextmanager
import cProfile
import hashlib
import json
import os
from pathlib import Path
import pstats
import time

import cv2
import mujoco
import numpy as np
import pytest

from src.slam.landmark_reference import estimate_rgb
from tests.slam.test_landmark_reference import POSES, panel_model, pose_errors, survey
from tests.slam.test_landmark_error_model import HIGH_INTRINSICS, NEW_RESERVED
from tests.slam.test_landmark_edges import EDGE_RESERVED, score_method
from tests.slam.test_landmark_image_response import FAST_RESERVED, rendered_frames, save_image, save_report


OBLIQUE_RESERVED = [
    ('reserved-oblique-a', (.045, .020, .025), (.028, -.035, .021)),
    ('reserved-oblique-b', (-.040, -.030, -.050), (-.025, .032, -.017)),
]


@contextmanager
def cv_workers(requested):
    """Test-only global scope: no per-call policy change inside the library."""
    original = cv2.getNumThreads()
    try:
        cv2.setNumThreads(requested)
        yield cv2.getNumThreads()
    finally:
        cv2.setNumThreads(original)


def test_worker_scope_restores_on_normal_and_exceptional_exit():
    initial = cv2.getNumThreads()
    with cv_workers(1) as actual:
        assert actual == 1
        assert cv2.getNumThreads() == 1
    assert cv2.getNumThreads() == initial
    with pytest.raises(RuntimeError):
        with cv_workers(1):
            raise RuntimeError('Deliberate restoration test')
    assert cv2.getNumThreads() == initial


@pytest.fixture(scope='module')
def oblique_artifacts():
    path = os.environ.get('ARGUS_LANDMARK_OBLIQUE_ARTIFACTS')
    folder = None if path is None else Path(path)
    if folder is not None:
        folder.mkdir(parents=True, exist_ok=False)
    return folder


@pytest.fixture(scope='module')
def development_profile(oblique_artifacts):
    folder = None if oblique_artifacts is None else oblique_artifacts/'development-profile'
    if folder is not None:
        folder.mkdir()
    model, xml, assets = panel_model(1920, 1440)
    _, rgb, _, msaa = list(rendered_frames(model, [POSES[0]]))[0]
    save_image(folder, 'known-origin', rgb)
    world = survey()
    profiles = []
    startup_workers = cv2.getNumThreads()
    for requested in (16, 1):
        with cv_workers(requested) as actual:
            profiler = cProfile.Profile()
            results = []
            started = time.perf_counter()
            profiler.enable()
            for _ in range(20):
                results.append(estimate_rgb(rgb, world, HIGH_INTRINSICS, corner_method='edge_lines_half'))
            profiler.disable()
            wall = time.perf_counter() - started
            snapshots = [result.snapshot() for result in results]
            assert all(snapshot == snapshots[0] for snapshot in snapshots)
            stats = pstats.Stats(profiler)
            functions = []
            for (filename, line, name), (primitive, calls, own, cumulative, _) in stats.stats.items():
                functions.append(dict(filename=filename, line=line, function=name,
                                      primitive_calls=primitive, calls=calls,
                                      self_s=own, cumulative_s=cumulative))
            functions.sort(key=lambda row: row['cumulative_s'], reverse=True)
            components = [row for row in functions if any(key in row['function'] for key in (
                'detectMarkers', 'cvtColor', 'resize', 'refine_marker_edges', '_bilinear',
                'solvePnPGeneric', 'svd', 'estimate_rgb'))]
            profiles.append(dict(requested_workers=requested, actual_workers=actual,
                                 instrumented_wall_s=wall, instrumented_calls=20,
                                 top_functions=functions[:30], components=components,
                                 repeated_candidate=snapshots[0], unprofiled_deadline_claim=False))
            if folder is not None:
                profiler.dump_stats(str(folder/f'workers-{requested}.prof'))
        assert cv2.getNumThreads() == startup_workers
    report = dict(kind='development_component_profile_only', criteria_revision='eff86c0',
                  development_case=POSES[0][0], physical_trials=0, requested_msaa=4, actual_msaa=msaa,
                  startup_workers=startup_workers, restored_workers=cv2.getNumThreads(), profiles=profiles,
                  rgb_sha256=hashlib.sha256(rgb.tobytes()).hexdigest(),
                  scene_sha256=hashlib.sha256(xml.encode()).hexdigest(),
                  texture_sha256={key: hashlib.sha256(value).hexdigest() for key, value in assets.items()},
                  versions=dict(opencv=cv2.__version__, mujoco=mujoco.__version__))
    save_report(folder, 'development-profile.json', report)
    return report


def test_profile_is_development_only_and_preserves_worker_state(development_profile):
    report = development_profile
    assert report['startup_workers'] == report['restored_workers']
    assert report['development_case'] == 'development-origin'
    assert len(report['profiles']) == 2
    for profile in report['profiles']:
        assert profile['instrumented_calls'] == 20
        assert profile['requested_workers'] == profile['actual_workers']
        assert not profile['unprofiled_deadline_claim']
        assert profile['repeated_candidate']['metric_status'] == 'unavailable'
        assert profile['components']


def compare_worker_outputs(first, second):
    a, b = first['candidate'], second['candidate']
    assert a['reason'] == b['reason']
    assert a['metric_status'] == b['metric_status'] == 'unavailable'
    observations_a = a['diagnostics'].get('observed_corners', {})
    observations_b = b['diagnostics'].get('observed_corners', {})
    assert observations_a.keys() == observations_b.keys()
    for identity in observations_a:
        np.testing.assert_allclose(observations_a[identity], observations_b[identity], atol=1e-9, rtol=0.)
    if a['candidate_world_from_camera'] is None:
        assert b['candidate_world_from_camera'] is None
    else:
        translation, attitude = pose_errors(np.asarray(a['candidate_world_from_camera']),
                                             np.asarray(b['candidate_world_from_camera']))
        assert translation <= 1e-10 and attitude <= 1e-10


@pytest.fixture(scope='module')
def oblique_report(oblique_artifacts, development_profile):
    folder = None if oblique_artifacts is None else oblique_artifacts/'oblique-comparison'
    if folder is not None:
        folder.mkdir()
    definitions = [*POSES, *NEW_RESERVED, *EDGE_RESERVED, *FAST_RESERVED, *OBLIQUE_RESERVED]
    configurations = [(16, 'edge_lines'), (1, 'edge_lines_half'),
                      (16, 'edge_lines_half'), (1, 'edge_lines')]
    settings = []
    startup_workers = cv2.getNumThreads()
    started = time.perf_counter()
    for setting_index, marker_pixels in enumerate((128, 512)):
        model, xml, assets = panel_model(1920, 1440, marker_pixels=marker_pixels)
        setting_folder = None if folder is None else folder/f'tex-{marker_pixels}'
        if setting_folder is not None:
            setting_folder.mkdir()
        cases = []
        for index, (name, rgb, truth, msaa) in enumerate(rendered_frames(model, definitions)):
            shift = (index + setting_index) % len(configurations)
            order = configurations[shift:] + configurations[:shift]
            results = []
            for workers, method in order:
                with cv_workers(workers) as actual:
                    rows = [score_method(rgb, survey(), truth, method) for _ in range(3)]
                    assert all(row['candidate'] == rows[0]['candidate'] for row in rows)
                    row = rows[0]
                    times = [item['estimator_wall_s'] for item in rows]
                    row.update(requested_workers=workers, actual_workers=actual,
                               estimator_calls_wall_s=times,
                               estimator_calls_over_10ms=sum(t > .010 for t in times))
                    results.append(row)
                assert cv2.getNumThreads() == startup_workers
            for method in ('edge_lines', 'edge_lines_half'):
                compare_worker_outputs(next(r for r in results if r['method'] == method and r['actual_workers'] == 16),
                                       next(r for r in results if r['method'] == method and r['actual_workers'] == 1))
            cases.append(dict(name=name, newly_reserved=name.startswith('reserved-oblique'),
                              configuration_order=order, actual_msaa=msaa,
                              rgb_sha256=hashlib.sha256(rgb.tobytes()).hexdigest(), configurations=results))
            save_image(setting_folder, name, rgb)
        setting = dict(marker_pixels=marker_pixels, texture_widths=model.tex_width.tolist(),
                       texture_heights=model.tex_height.tolist(), requested_msaa=4, cases=cases,
                       scene_sha256=hashlib.sha256(xml.encode()).hexdigest(),
                       texture_sha256={key: hashlib.sha256(value).hexdigest() for key, value in assets.items()})
        settings.append(setting)
        save_report(setting_folder, 'texture-oblique-report.json', setting)
    report = dict(kind='empirical_oblique_texture_worker_budget_comparison', criteria_revision='eff86c0',
                  physical_trials=0, settings=settings, certified_corner_bounds=None, certified_pose_bounds=None,
                  startup_workers=startup_workers, restored_workers=cv2.getNumThreads(),
                  worker_scope_setup_excluded_from_call_timing=True,
                  component_profile_case=development_profile['development_case'],
                  versions=dict(opencv=cv2.__version__, mujoco=mujoco.__version__),
                  elapsed_wall_s=time.perf_counter() - started)
    save_report(folder, 'oblique-worker-report.json', report)
    return report


def test_frozen_oblique_comparison_reports_all_configs_and_preserves_evidence(oblique_report):
    report = oblique_report
    assert report['startup_workers'] == report['restored_workers']
    assert len(report['settings']) == 2
    assert sum(len(s['cases']) for s in report['settings']) == 28
    for setting in report['settings']:
        assert sum(c['newly_reserved'] for c in setting['cases']) == 2
        for case in setting['cases']:
            assert len(case['configurations']) == 4
            for row in case['configurations']:
                assert len(row['estimator_calls_wall_s']) == 3
                assert row['requested_workers'] == row['actual_workers']
                assert row['candidate']['metric_status'] == 'unavailable'
                assert row['candidate']['translation_bound_m'] is None
                if row['candidate']['candidate_world_from_camera'] is not None:
                    assert row['smoke_passed'], row
                    assert row['scored_corner_count'] >= 12
                else:
                    assert row['scored_corner_count'] == 0
