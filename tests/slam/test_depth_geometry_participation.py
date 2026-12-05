"""Classic renderer geometry submission and label attribution, offline only."""

from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import time
import traceback
import xml.etree.ElementTree as ET

import mujoco
import numpy as np
import pytest

from src.bridge.depth import clean_metric_depth
from src.bridge.gl_readback_audit import inspect_classic_gl
from src.slam.scene_rgbd_reference import HEIGHT, WIDTH
from tests.slam.test_categorical_map_camera_replay import ARCHIVE_DIGEST
from tests.slam.test_second_depth_view import CAMERA_NAMES, SPHERE_NAME


SECOND_REPORT_DIGEST = 'e44a560b5d55892c67fcc592ac5d838342b418124ef7487066079f2e850123d9'
MATERIAL_NAME = 'depth_screen_material'
ALPHA_VARIANTS = {
    'transparent-material': ('0', None),
    'opaque-geom-override': ('0', '1 0 0 1'),
    'transparent-geom-override': ('1', '1 0 0 0'),
}
GEOM = mujoco.mjtObj.mjOBJ_GEOM.value


def verified_report(folder, digest, count):
    raw = (folder / 'report.json').read_bytes()
    assert sha256(raw).hexdigest() == digest
    report = json.loads(raw)
    hashes = report['artifact_sha256']
    assert report['complete'] and len(hashes) == count
    for name, expected in hashes.items():
        assert sha256((folder / name).read_bytes()).hexdigest() == expected, name
    return report


def alpha_variant(xml, material_alpha, geom_rgba):
    root = ET.fromstring(xml)
    sphere = root.find(f"worldbody/geom[@name='{SPHERE_NAME}']")
    material = root.find(f"asset/material[@name='{MATERIAL_NAME}']")
    assert sphere is not None and material is not None
    sphere.set('group', '2')
    material.set('rgba', f'1 0 0 {material_alpha}')
    if geom_rgba is not None:
        sphere.set('rgba', geom_rgba)
    return ET.tostring(root, encoding='unicode')


def submitted_inventory(scene, model, labels):
    if scene.status or scene.ngeom >= scene.maxgeom:
        raise ValueError('Renderer scene limit or update error')
    objects = {(-1, -1)}
    segids = set()
    geoms = {}
    for entry in scene.geoms[:scene.ngeom]:
        if entry.segid < 0:
            continue
        if entry.segid >= scene.ngeom or entry.segid in segids:
            raise ValueError('Invalid or duplicate render segmentation ID')
        segids.add(entry.segid)
        objects.add((entry.objtype, entry.objid))
        if entry.objtype == GEOM:
            if not 0 <= entry.objid < model.ngeom or entry.objid in geoms:
                raise ValueError('Invalid or ambiguous model geom ID in render scene')
            geoms[entry.objid] = float(entry.rgba[3])

    # The native output is (object ID, object type), with -1 in both fields
    # for the background. Reject labels outside the submitted scene.
    ids, types = labels[..., 0], labels[..., 1]
    unique = {(int(kind), int(obj)) for kind in np.unique(types) for obj in np.unique(ids[types == kind])}
    if not unique <= objects:
        raise ValueError('Reported label absent from render scene')
    counts = np.bincount(ids[types == GEOM], minlength=model.ngeom)
    group_options = mujoco.MjvOption().geomgroup
    explicit_pairs = set(map(int, model.pair_geom1)) | set(map(int, model.pair_geom2))
    inventory = []
    for geom in range(model.ngeom):
        group = int(model.geom_group[geom])
        mat_id = int(model.geom_matid[geom])
        body_id = int(model.geom_bodyid[geom])
        masked = bool(model.geom_contype[geom] or model.geom_conaffinity[geom])
        inventory.append(dict(
            id=geom, name=mujoco.mj_id2name(model, GEOM, geom), group=group, body_id=body_id,
            body_geom_ordinal=geom - int(model.body_geomadr[body_id]),
            group_enabled=bool(group_options[min(max(0, group), len(group_options) - 1)]),
            mask_candidate=masked, explicit_pair_candidate=geom in explicit_pairs,
            collision_candidate=masked or geom in explicit_pairs,
            compiled_geom_rgba=model.geom_rgba[geom].tolist(),
            compiled_material_alpha=None if mat_id < 0 else float(model.mat_rgba[mat_id, 3]),
            in_render_list=geom in geoms, submitted_alpha=geoms.get(geom), label_pixels=int(counts[geom]),
        ))
    return inventory


def label_identity_digest(labels, inventory):
    ids, types = labels[..., 0], labels[..., 1].astype(np.int64)
    geoms = types == GEOM
    # Existing bodies and their local geom order are retained by the variants.
    # The compiler can shift numeric global geom IDs when an object is added.
    ordinal_ids = np.array([(item['body_id'] << 32) + item['body_geom_ordinal'] + 1
                            for item in inventory], dtype=np.int64)
    keys = -((types + 1) << 32) - (ids + 2)
    keys[geoms] = ordinal_ids[ids[geoms]]
    return sha256(keys.astype('<i8', copy=False).tobytes()).hexdigest()


def render_view(renderer, model, data, camera):
    renderer.update_scene(data, camera=CAMERA_NAMES[camera])
    renderer.enable_depth_rendering()
    try:
        depth = clean_metric_depth(renderer.render(), float(model.vis.map.zfar * model.stat.extent))
    finally:
        renderer.disable_depth_rendering()
    renderer.enable_segmentation_rendering()
    try:
        labels = renderer.render()
        inventory = submitted_inventory(renderer.scene, model, labels)
        gl = inspect_classic_gl(renderer).snapshot()
    finally:
        renderer.disable_segmentation_rendering()
    return depth, labels, inventory, gl


def sphere_check(case, camera, sphere, labels, depth, empty_depth, original_view):
    if case.endswith('-empty'):
        return sphere is None
    if sphere is None or not sphere['collision_candidate']:
        return False
    if case == 'excluded-geometry-occupied':
        return not sphere['group_enabled'] and not sphere['in_render_list'] and sphere['label_pixels'] == 0
    if case in ('transparent-material', 'transparent-geom-override'):
        return sphere['group_enabled'] and not sphere['in_render_list'] and sphere['label_pixels'] == 0
    if case == 'opaque-geom-override':
        labelled = (labels[..., 0] == sphere['id']) & (labels[..., 1] == GEOM)
        return (sphere['group_enabled'] and sphere['in_render_list']
                and sphere['submitted_alpha'] == 1. and bool(np.any(labelled & (depth < empty_depth))))
    if camera == 'A' or case == 'double-occluder-occupied':
        return sphere['in_render_list'] and sphere['label_pixels'] == 0
    col0, row0, col1, row1 = original_view['bounds']
    patch = labels[row0:row1 + 1, col0:col1 + 1]
    return sphere['in_render_list'] and bool(np.any((patch[..., 0] == sphere['id']) & (patch[..., 1] == GEOM)))


@pytest.mark.timeout(180)
def test_classic_depth_geometry_participation():
    original_path = os.environ.get('ARGUS_SECOND_DEPTH_ARCHIVE')
    previous_path = os.environ.get('ARGUS_GEOM_PARTICIPATION_INPUT')
    output_path = os.environ.get('ARGUS_GEOM_PARTICIPATION_ARTIFACTS')
    if not original_path or not previous_path or not output_path:
        pytest.skip('Set both input archive paths and a fresh geometry-participation output path')
    original, previous, folder = (Path(path).resolve() for path in (original_path, previous_path, output_path))
    folder.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    report = dict(revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                  mujoco=mujoco.__version__, numpy=np.__version__, cases={}, complete=False,
                  live_exploration_attempts=0, physics_steps=0, operational_updates_allowed=False)

    def save():
        (folder / 'report.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')

    save()
    source = verified_report(original, ARCHIVE_DIGEST, 42)
    replay = verified_report(previous, SECOND_REPORT_DIGEST, 18)
    assert mujoco.__version__ == '3.6.0'
    assets = {name.removeprefix('assets/'): (original / name).read_bytes()
              for name in source['artifact_sha256'] if name.startswith('assets/')}
    scenes = {name: (previous / f'{name}.xml').read_text(encoding='utf-8') for name in replay['cases']}
    affected = scenes['excluded-geometry-occupied']
    scenes.update({name: alpha_variant(affected, *variant) for name, variant in ALPHA_VARIANTS.items()})
    report.update(original_report_sha256=ARCHIVE_DIGEST, second_view_report_sha256=SECOND_REPORT_DIGEST)
    empty_scene = {}

    for case, xml in scenes.items():
        began = time.perf_counter()
        row = dict(views={}, checks={})
        report['cases'][case] = row
        (folder / f'{case}.xml').write_bytes(xml.encode('utf-8'))
        save()
        try:
            model = mujoco.MjModel.from_xml_string(xml, assets)
            data = mujoco.MjData(model)
            mujoco.mj_forward(model, data)
            row['configured_offsamples'] = int(model.vis.quality.offsamples)
            with mujoco.Renderer(model, width=WIDTH, height=HEIGHT) as renderer:
                for camera in CAMERA_NAMES:
                    depth, labels, geoms, gl = render_view(renderer, model, data, camera)
                    np.savez_compressed(folder / f'{case}-{camera}.npz', depth=depth, labels=labels)
                    sphere = next((geom for geom in geoms if geom['name'] == SPHERE_NAME), None)
                    absent = [geom for geom in geoms if geom['collision_candidate'] and not geom['in_render_list']]
                    view = dict(n_model_geoms=model.ngeom, n_render_entries=renderer.scene.ngeom,
                                simulation_time_s=float(data.time), nominal_geom_inventory=geoms,
                                absent_candidate_ids=[geom['id'] for geom in absent],
                                absent_group_disabled=sum(not geom['group_enabled'] for geom in absent),
                                absent_group_enabled=sum(geom['group_enabled'] for geom in absent),
                                depth_sha256=sha256(depth.tobytes()).hexdigest(),
                                labels_sha256=sha256(labels.tobytes()).hexdigest(),
                                label_identity_sha256=label_identity_digest(labels, geoms), gl=gl, sphere=sphere)
                    row['views'][camera] = view
                    archived = replay['cases'].get(case, {}).get('views', {}).get(camera)
                    if archived is not None:
                        with np.load(previous / f'{case}-{camera}.npz', allow_pickle=False) as captured:
                            row['checks'][f'{camera}_archived_depth'] = depth.tobytes() == captured['depth'].tobytes()
                    if case == 'excluded-geometry-empty':
                        empty_scene[camera] = (depth, view['depth_sha256'], view['label_identity_sha256'])
                    empty = empty_scene.get(camera)
                    row['checks'][f'{camera}_sphere_participation'] = sphere_check(
                        case, camera, sphere, labels, depth, None if empty is None else empty[0], archived,
                    )
                    if case in ('excluded-geometry-occupied', 'transparent-material', 'transparent-geom-override'):
                        row['checks'][f'{camera}_invisible_pair_equal'] = (
                            (view['depth_sha256'], view['label_identity_sha256']) == empty[1:]
                        )
                    row['checks'][f'{camera}_zero_time'] = data.time == 0
                    # GL inspection is a diagnostic and can be unavailable
                    # without changing the source/geometry checks.
                    save()
        except Exception:
            row['error'] = traceback.format_exc()
        row['wall_s'] = time.perf_counter() - began
        save()

    report['complete'] = all('error' not in row and len(row['views']) == 2 and all(row['checks'].values())
                             for row in report['cases'].values())
    report['elapsed_wall_s'] = time.perf_counter() - started
    report['finished_utc'] = datetime.now(timezone.utc).isoformat()
    report['artifact_sha256'] = {file.name: sha256(file.read_bytes()).hexdigest()
                                 for file in sorted(folder.iterdir()) if file.name != 'report.json'}
    save()
    assert report['complete'], f'Preserve remaining failed checks in {folder}'
