"""Restrict the E35 nominal witnesses using actual camera-pixel matches."""

from datetime import datetime, timezone
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import subprocess
import time
import traceback

import mujoco
import numpy as np
import pytest
from scipy.spatial import cKDTree

from src.bridge.capture_session import OwnedCaptureSession
from src.bridge.depth import clean_metric_depth
from src.slam.collision_volume_cover import build_nominal_volume_cover, model_surface
from src.slam.collision_visual_correspondence import geom_rotation
from src.slam.empirical_map_contract import assess_empirical_map_request
from src.slam.scene_rgbd_reference import CAMERAS, HEIGHT, WIDTH
from tests.slam.test_collision_volume_model_audit import independent_certificate_checks
from tests.slam.test_depth_geometry_participation import GEOM, submitted_inventory, verified_report
from tests.slam.test_second_depth_view import camera_frame


COVER_REPORT_DIGEST = '1a7b1936891d87a7c28257328858190e541471e67d7e8fc62e0b7e30efeb8b0a'
MATCH_DISTANCE_M = .005
UNSUBMITTED, OUTSIDE, INVALID, WRONG_LABEL, TOO_FAR, MATCHED = range(6)
MATCH_REASONS = ('not_submitted', 'outside_view_or_clips', 'invalid_depth', 'other_label', 'distance_exceeded', 'matched')


def match_vertices(vertices_camera, depth, labels, *, geom_id, submitted, focal, near_m, far_m):
    """Screen nominal vertices at their nearest pixel centres; depth is axial."""
    vertices = np.asarray(vertices_camera, dtype=float)
    height, width = depth.shape
    principal = np.array([(width - 1) / 2, (height - 1) / 2])
    reasons = np.full(len(vertices), OUTSIDE if submitted else UNSUBMITTED, dtype=np.uint8)
    pixels = np.full((len(vertices), 2), -1, dtype=np.int32)
    residuals = np.full(len(vertices), np.nan, dtype=float)
    if not submitted:
        return reasons, pixels, residuals
    axial = -vertices[:, 2]
    in_depth = np.flatnonzero(np.isfinite(vertices).all(axis=1) & (axial > near_m) & (axial < far_m))
    projected = principal + focal * vertices[in_depth, :2] * [1, -1] / axial[in_depth, None]
    in_view = ((projected >= -.5) & (projected < np.array([width, height]) - .5)).all(axis=1)
    selected = in_depth[in_view]
    pixels[selected] = np.floor(projected[in_view] + .5).astype(np.int32)
    columns, rows = pixels[selected].T
    observed = depth[rows, columns]
    valid = np.isfinite(observed) & (observed > 0)
    correct = (labels[rows, columns, 0] == geom_id) & (labels[rows, columns, 1] == GEOM)
    reasons[selected] = INVALID
    reasons[selected[valid]] = WRONG_LABEL
    candidates = selected[valid & correct]
    reconstructed = np.column_stack(((pixels[candidates] - principal) * [1, -1]
                                     * observed[valid & correct, None] / focal, -observed[valid & correct]))
    residuals[candidates] = np.linalg.norm(reconstructed - vertices[candidates], axis=1)
    reasons[candidates] = TOO_FAR
    reasons[candidates[residuals[candidates] <= MATCH_DISTANCE_M]] = MATCHED
    return reasons, pixels, residuals


def test_camera_matching_requires_label_depth_and_metric_agreement():
    depth = np.ones((7, 7), dtype=np.float32)
    labels = np.tile(np.array([6, GEOM], dtype=np.int32), (7, 7, 1))
    labels[3, 4, 0] = 7
    depth[3, 2] = 0
    depth[2, 3] = 1.020
    vertices = np.array([[0., 0., -1.], [.1, 0., -1.], [-.1, 0., -1.], [0., .1, -1.],
                         [10., 0., -1.], [0., 0., 1.]])
    args = dict(geom_id=6, focal=10., near_m=.01, far_m=10.)
    reasons, _, residuals = match_vertices(vertices, depth, labels, submitted=True, **args)
    assert reasons.tolist() == [MATCHED, WRONG_LABEL, INVALID, TOO_FAR, OUTSIDE, OUTSIDE]
    assert residuals[0] == 0 and residuals[3] > MATCH_DISTANCE_M
    omitted, _, _ = match_vertices(vertices, depth, labels, submitted=False, **args)
    assert np.all(omitted == UNSUBMITTED)


def capture_views(xml, assets, model, data, out, case):
    with OwnedCaptureSession(xml, CAMERAS, assets=assets, width=WIDTH, height=HEIGHT) as source:
        configuration = source.configuration_sha256
        captures = {tag: source.capture(tag) for tag in CAMERAS}
    near, far = (float(model.stat.extent * getattr(model.vis.map, name)) for name in ('znear', 'zfar'))
    views = {}
    with mujoco.Renderer(model, width=WIDTH, height=HEIGHT) as renderer:
        for sequence, (tag, (_, camera_name)) in enumerate(CAMERAS.items(), start=1):
            renderer.update_scene(data, camera=camera_name)
            renderer.enable_depth_rendering()
            try:
                depth = clean_metric_depth(renderer.render(), far)
            finally:
                renderer.disable_depth_rendering()
            renderer.enable_segmentation_rendering()
            try:
                labels = renderer.render()
            finally:
                renderer.disable_segmentation_rendering()
            capture = captures[tag]
            assert capture.configuration_sha256 == configuration and capture.sequence == sequence
            assert capture.simulation_time_s == 0 and capture.epoch == 0
            assert np.array_equal(depth, capture.depth), f'{case} {tag} independent depth mismatch'
            inventory = submitted_inventory(renderer.scene, model, labels)
            np.savez_compressed(out / f'{case}-{tag}.npz', rgb=capture.rgb, depth=depth, labels=labels)
            position, rotation, fovy = camera_frame(model, data, camera_name)
            assert fovy == 70
            views[tag] = dict(position=position, rotation=rotation, focal=HEIGHT / (2 * math.tan(math.radians(fovy / 2))),
                              near=near, far=far, depth=depth, labels=labels, inventory=inventory,
                              capture=capture.snapshot())
    return configuration, views


def evaluate_surface(surface, model, data, views, out, case):
    geom = surface.geom_id
    body = int(model.geom_bodyid[geom])
    refs = surface.referenced_indices
    vertices = surface.vertices[refs]
    body_vertices = vertices @ np.asarray(surface.rotation).T + surface.centre
    world = body_vertices @ data.xmat[body].reshape(3, 3).T + data.xpos[body]
    direct = vertices @ data.geom_xmat[geom].reshape(3, 3).T + data.geom_xpos[geom]
    assert np.allclose(world, direct, atol=1e-10, rtol=0)
    union = np.zeros(len(refs), dtype=bool)
    arrays, info = dict(referenced_indices=refs), {}
    for tag, view in views.items():
        item = view['inventory'][geom]
        assert item['id'] == geom
        vertices_camera = (world - view['position']) @ view['rotation']
        reasons, pixels, residuals = match_vertices(
            vertices_camera, view['depth'], view['labels'], geom_id=geom, submitted=item['in_render_list'],
            focal=view['focal'], near_m=view['near'], far_m=view['far'],
        )
        matched = reasons == MATCHED
        union |= matched
        info[tag] = dict(submitted=item['in_render_list'], label_pixels=item['label_pixels'],
                         reasons=dict(zip(MATCH_REASONS, np.bincount(reasons, minlength=len(MATCH_REASONS)).tolist())),
                         maximum_matched_discrepancy_m=float(residuals[matched].max()) if matched.any() else None)
        arrays.update({f'{tag}_reason': reasons, f'{tag}_pixel': pixels, f'{tag}_residual_m': residuals,
                       f'{tag}_vertices_camera': vertices_camera})
    arrays['matched_in_any_view'] = union
    np.savez_compressed(out / f'{case}-mesh-{geom}.npz', **arrays)
    return union, dict(geom_id=geom, body_id=body, referenced_vertices=len(refs), matched_vertices=int(union.sum()), views=info)


def restrict_cover(old, model, cells, surfaces, eligible):
    geom = old['geom_id']
    if not eligible.any():
        return None
    permitted = np.flatnonzero(eligible)

    def select(centres, vertices):
        tree = cKDTree(vertices[permitted])
        return permitted[tree.query(centres, k=1, eps=0., workers=1)[1]]

    proof = old['proof']
    cover = build_nominal_volume_cover(
        model.geom_type[geom], model.geom_size[geom], proof['centre_m'], proof['rotation'],
        surfaces, own_margin_m=proof['own_declared_margin_m'], choose_vertex=select,
    )
    data = cover.arrays()
    assert np.array_equal(data['cell_indices'], cells) and eligible[data['witness_indices']].all()
    verified, _ = independent_certificate_checks(model, cover)
    assert verified['cells_verified'] == len(cells)
    return cover


def test_restricted_cover_uses_only_selected_referenced_vertices():
    xml = """<mujoco><asset><mesh name="proxy" vertex="0 0 0 .06 0 0 0 .06 0 0 0 .06"/></asset>
    <worldbody><geom name="collision" type="sphere" size=".011"/>
    <geom name="visual" type="mesh" mesh="proxy" contype="0" conaffinity="0"/></worldbody></mujoco>"""
    model = mujoco.MjModel.from_xml_string(xml)
    geom = model.geom('collision').id
    surface = model_surface(model, model.geom('visual').id)
    surfaces = (surface,)
    full = build_nominal_volume_cover(
        model.geom_type[geom], model.geom_size[geom], model.geom_pos[geom], geom_rotation(model, geom), surfaces,
    )
    old = dict(geom_id=geom, proof=full.snapshot())
    cells = full.arrays()['cell_indices']
    eligible = np.zeros(len(surface.referenced_indices), dtype=bool)
    assert restrict_cover(old, model, cells, surfaces, eligible) is None
    eligible[-1] = True
    restricted = restrict_cover(old, model, cells, surfaces, eligible)
    assert restricted is not None and np.all(restricted.arrays()['witness_indices'] == len(eligible) - 1)
    assert restricted.snapshot()['cell_count'] == full.snapshot()['cell_count']


def evaluate_model(old_model, archive, assets, out, row):
    case = old_model['id']
    xml = (archive / f'{case}.xml').read_bytes().decode('utf-8')
    model = mujoco.MjModel.from_xml_string(xml, assets)
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    (out / f'{case}.xml').write_bytes(xml.encode('utf-8'))
    config, views = capture_views(xml, assets, model, data, out, case)
    assert config == old_model['audit']['configuration_sha256']
    row['configuration_sha256'] = config
    row['captures'] = {tag: view['capture'] for tag, view in views.items()}
    row['diagnostic_geometry'] = {
        tag: dict(position=view['position'].tolist(), rotation=view['rotation'].tolist(),
                  focal_px=view['focal'], clips_m=[view['near'], view['far']],
                  independent_depth_matches_owned_capture=True)
        for tag, view in views.items()
    }
    masks, surfaces = {}, {}
    candidates = old_model['audit']['candidates']
    assert len(candidates) == 46 and all(part['status'] == 'conditional_complete_nominal_cover' for part in candidates)
    match_started = time.perf_counter()
    for part in candidates:
        for original in part['proof']['surfaces']:
            geom = original['geom_id']
            if geom not in surfaces:
                surfaces[geom] = model_surface(model, geom)
                assert surfaces[geom].snapshot() == original
                masks[geom], summary = evaluate_surface(surfaces[geom], model, data, views, out, case)
                row['surfaces'].append(summary)
            assert surfaces[geom].snapshot() == original
    row['matching_wall_s'] = time.perf_counter() - match_started
    covers_started = time.perf_counter()
    for part in candidates:
        geom = part['geom_id']
        original = part['proof']
        part_surfaces = tuple(surfaces[s['geom_id']] for s in original['surfaces'])
        eligible = np.concatenate([masks[s.geom_id] for s in part_surfaces])
        with np.load(archive / f'{case}-geom-{geom}-cover.npz', allow_pickle=False) as saved:
            arrays = {name: saved[name] for name in saved.files}
        assert all(sha256(array.tobytes()).hexdigest() == original['arrays_sha256'][name]
                   for name, array in arrays.items())
        cells, old_witnesses = arrays['cell_indices'], arrays['witness_indices']
        assert len(cells) == original['cell_count']
        cover = restrict_cover(part, model, cells, part_surfaces, eligible)
        entry = dict(geom_id=geom, body_name=part['body_name'], cells=len(cells), matched_vertices=int(eligible.sum()),
                     original_witness_cells_retained=int(eligible[old_witnesses].sum()),
                     original_full_mesh_upper_m=original['conditional_nominal_volume_surface_upper_m'],
                     restricted_proof=None if cover is None else cover.snapshot(),
                     status='unavailable_no_matched_vertex' if cover is None else 'conditional_pixel_matched_nominal_cover')
        row['parts'].append(entry)
        if cover is not None:
            np.savez_compressed(out / f'{case}-geom-{geom}-cover.npz', **cover.arrays())
    row['cover_wall_s'] = time.perf_counter() - covers_started
    restricted = [part['restricted_proof'] for part in row['parts'] if part['restricted_proof'] is not None]
    row['restricted_part_count'] = len(restricted)
    row['unmatched_part_count'] = 46 - len(restricted)
    row['whole_model_restricted_upper_m'] = (
        max(p['conditional_nominal_volume_surface_upper_m'] for p in restricted) if len(restricted) == 46 else None
    )
    row['preflight'] = {op: assess_empirical_map_request(None, expected_identity=None, now_s=0., operation=op,
                       representation='collision' if op == 'free_collision_volume' else 'sensing').snapshot()
                       for op in ('free_sensing_volume', 'free_collision_volume')}
    assert all(result['status'] == 'refused' for result in row['preflight'].values())
    assert len(row['parts']) == 46 and sum(part['cells'] for part in row['parts']) == 21778


@pytest.mark.timeout(300)
def test_camera_matched_collision_cover_on_both_archived_models():
    archive_path = os.environ.get('ARGUS_CAMERA_MATCH_COVER_INPUT')
    output_path = os.environ.get('ARGUS_CAMERA_MATCH_COVER_ARTIFACTS')
    if not archive_path or not output_path:
        pytest.skip('Set ARGUS_CAMERA_MATCH_COVER_INPUT and a fresh ARGUS_CAMERA_MATCH_COVER_ARTIFACTS directory')
    archive, out = (Path(path).resolve() for path in (archive_path, output_path))
    out.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    report = dict(revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                  source_report_sha256=COVER_REPORT_DIGEST, mujoco=mujoco.__version__, numpy=np.__version__,
                  match_distance_m=MATCH_DISTANCE_M, models=[], operational_updates_allowed=False,
                  representation_error_upper_m=None, physics_steps=0, live_exploration_attempts=0, complete=False)

    def save():
        (out / 'report.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')

    save()
    original = verified_report(archive, COVER_REPORT_DIGEST, 120)
    assert mujoco.__version__ == '3.6.0'
    assets = {name.removeprefix('assets/'): (archive / name).read_bytes()
              for name in original['artifact_sha256'] if name.startswith('assets/')}
    assert tuple(model['id'] for model in original['models']) == ('step-d', 'step-h')
    for old_model in original['models']:
        row = dict(id=old_model['id'], surfaces=[], parts=[])
        report['models'].append(row)
        save()
        try:
            evaluate_model(old_model, archive, assets, out, row)
        except Exception:
            row['error'] = traceback.format_exc()
        save()
    report['complete'] = all('error' not in row and len(row['parts']) == 46 for row in report['models'])
    report['elapsed_wall_s'] = time.perf_counter() - started
    report['finished_utc'] = datetime.now(timezone.utc).isoformat()
    report['artifact_sha256'] = {file.name: sha256(file.read_bytes()).hexdigest()
                                 for file in sorted(out.iterdir()) if file.name != 'report.json'}
    save()
    assert report['complete'], f'Preserve incomplete coverage results in {out}'
