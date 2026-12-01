"""E24 frozen simulated-Go2 transfer and independent geometry oracles.

The campaign test asserts complete protocol reporting, not research acceptance.
All model/camera truth is used only in this offline unit harness.
"""
from dataclasses import asdict, dataclass
import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import time

import mujoco
import numpy as np
import pytest
from scipy.spatial.transform import Rotation
import trimesh

from src.bridge.gl_readback_audit import inspect_classic_gl
from src.bridge.multi_bridge import MultiRobotBridge
from src.bridge.multi_robot_config import MultiRobotConfig
from src.bridge.sensor_types import CameraIntrinsics
from src.exploration.evaluation.episode import _benchmark_model
from src.exploration.evaluation.scenarios import load_scenario
from src.slam.depth_to_cloud import depth_to_pointcloud
from src.slam.mesh_surface_diagnostic import (
    TriangleSurfaceIndex, box_triangles, compiled_sensing_reference,
    corresponding_triangle_distances,
)


K = CameraIntrinsics.from_fov(320, 240)
LIMIT_M = .0021002


@dataclass(frozen=True)
class TransferCase:
    name: str
    scene: str
    a: tuple
    b: tuple
    yaw_a: float
    yaw_b: float
    mesh_robots: tuple = ('robot_a', 'robot_b')
    frontal_a_m: float | None = None
    min_a_ceiling_m: float | None = None


RESERVED = (
    TransferCase('t-connected-east', 'connected_rooms', (-4.,-2.,.3), (-2.8,-2.,.3), 0., math.pi),
    TransferCase('t-connected-diagonal', 'connected_rooms', (-3.6,1.7,.3), (-2.6,2.7,.3), math.pi/4, -3*math.pi/4),
    TransferCase('t-connected-north', 'connected_rooms', (3.,-2.5,.3), (3.,-1.3,.3), math.pi/2, -math.pi/2),
    TransferCase('t-connected-near-wall', 'connected_rooms', (-5.55,-2.,.3), (-4.25,-2.,.3), math.pi, math.pi,
                 ('robot_b',), .05, .10),
    TransferCase('t-clutter-east', 'cluttered_room', (-4.4,0.,.3), (-3.1,0.,.3), 0., math.pi),
    TransferCase('t-clutter-west', 'cluttered_room', (4.2,.8,.3), (2.9,.8,.3), math.pi, 0.),
    TransferCase('t-clutter-diagonal', 'cluttered_room', (-1.5,-.8,.3), (-.55,.15,.3), math.pi/4, -3*math.pi/4),
    TransferCase('t-clutter-near-column', 'cluttered_room', (1.05,-2.,.3), (2.25,-.8,.3), math.pi, -3*math.pi/4,
                 ('robot_b',), .15, .20),
)


def _hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _boundary(segmentation):
    result = np.zeros(segmentation.shape[:2], dtype=bool)
    vertical = np.any(segmentation[1:] != segmentation[:-1], axis=2)
    horizontal = np.any(segmentation[:, 1:] != segmentation[:, :-1], axis=2)
    result[1:] |= vertical
    result[:-1] |= vertical
    result[:, 1:] |= horizontal
    result[:, :-1] |= horizontal
    return result


def test_triangle_projection_oracle_and_transform_including_degenerate_edges():
    triangle = np.array([[0.,0.,0.], [1.,0.,0.], [0.,1.,0.]])
    points = np.array([[.2,.2,.3], [.5,-.4,0.], [-.3,-.4,0.], [.8,.8,0.], [0.,0.,0.]])
    rotation = Rotation.from_rotvec((.2,-.1,.3)).as_matrix()
    offset = np.array([3.,-4.,.7])
    tri = np.tile(triangle, (len(points),1,1)) @ rotation.T+offset
    actual = corresponding_triangle_distances(points @ rotation.T+offset, tri)
    np.testing.assert_allclose(actual, [.3,.4,.5,.6/math.sqrt(2),0.], atol=1e-14)
    oracle = np.linalg.norm(points @ rotation.T+offset-trimesh.triangles.closest_point(
        tri, points @ rotation.T+offset), axis=1)
    np.testing.assert_allclose(actual, oracle, atol=1e-14)
    degenerate = np.array([[[0.,0.,0.], [1.,0.,0.], [2.,0.,0.]],
                           [[1.,1.,1.], [1.,1.,1.], [1.,1.,1.]]])
    np.testing.assert_allclose(corresponding_triangle_distances(
        np.array([[.5,1.,0.], [1.,1.,2.]]), degenerate), [1.,1.])


def test_box_reference_index_matches_independent_analytic_distance_and_world_transform():
    vertices, faces = box_triangles((1.,2.,3.))
    rotation = Rotation.from_rotvec((.1,.3,-.2)).as_matrix()
    offset = np.array([-4.,.3,1.])
    index = TriangleSurfaceIndex(vertices @ rotation.T+offset, faces, np.zeros(len(faces), dtype=int))
    local = np.array([[0.,0.,0.], [1.,0.,0.], [1.3,2.4,0.], [.9,0.,0.], [0.,0.,3.5]])
    result = index.witnesses(local @ rotation.T+offset)
    np.testing.assert_allclose(result['distances_m'], [1.,0.,.5,.1,.5], atol=1e-12)
    mesh = trimesh.Trimesh(vertices=vertices @ rotation.T+offset, faces=faces, process=False)
    _, oracle, _ = trimesh.proximity.closest_point_naive(mesh, local @ rotation.T+offset)
    np.testing.assert_allclose(result['distances_m'], oracle, atol=1e-12)


@pytest.mark.parametrize('vertices,faces,owners', [
    (np.empty((0,3)), np.array([[0,1,2]]), np.array([0])),
    (np.zeros((3,3)), np.array([[0,1,3]]), np.array([0])),
    (np.zeros((3,3)), np.array([[0.,1.,2.]]), np.array([0])),
    (np.zeros((3,3)), np.array([[0,1,2]]), np.array([-1])),
    (np.full((3,3), np.nan), np.array([[0,1,2]]), np.array([0])),
])
def test_malformed_reference_is_refused(vertices, faces, owners):
    with pytest.raises(ValueError):
        TriangleSurfaceIndex(vertices, faces, owners)


def test_empty_and_nonfinite_observations_and_bad_corresponding_triangles_are_refused():
    vertices, faces = box_triangles((1.,1.,1.))
    index = TriangleSurfaceIndex(vertices, faces, np.zeros(len(faces), dtype=int))
    for points in (np.empty((0,3)), np.array([[0.,0.,np.nan]]), np.ones((1,2))):
        with pytest.raises(ValueError):
            index.witnesses(points)
    with pytest.raises(ValueError):
        corresponding_triangle_distances(np.zeros((2,3)), np.zeros((1,3,3)))


def test_compiled_mesh_transform_is_applied_once_against_authored_vertices():
    # Compiler principal-frame processing is nontrivial here. The expected
    # vertex SET is obtained independently from authored geometry/transforms.
    xml = '''<mujoco><asset><mesh name="t" vertex="0 0 0  .6 0 0  0 .4 0  0 0 .8"/>
      </asset><worldbody><geom type="mesh" mesh="t" pos="1 2 3" quat=".9238795325112867 0 0 .3826834323650898"/>
      <geom type="box" group="3" size=".2 .3 .4" pos="5 5 5"/></worldbody></mujoco>'''
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    vertices, faces, owners, geometry = compiled_sensing_reference(model, data)
    expected = np.array([[0.,0.,0.], [.6,0.,0.], [0.,.4,0.], [0.,0.,.8]]) @ Rotation.from_euler(
        'z', math.pi/4).as_matrix().T+np.array([1.,2.,3.])
    assert len(geometry) == 1 and set(owners) == {0}
    # Compilation stores Float32 mesh vertices; this checks the affine
    # convention, not an exact authored-to-compiled surface certificate.
    assert np.max(np.min(np.linalg.norm(vertices[:,None]-expected, axis=2), axis=1)) < 1e-6
    assert faces.max() < len(vertices)
    unsupported = mujoco.MjModel.from_xml_string('<mujoco><worldbody><geom size="1"/></worldbody></mujoco>')
    with pytest.raises(ValueError):
        compiled_sensing_reference(unsupported, mujoco.MjData(unsupported))


@pytest.mark.parametrize('scale', (1e-6, 1e-3, 1., 1000.))
def test_checker_diagnosis_exact_rational_and_scale_without_source_changes(scale):
    from scripts.check_go2_transfer_archive import exact_squared_triangle_distance, zero_tolerance_distances
    triangle = np.array([[0.,0.,0.],[3.,0.,0.],[0.,.06,0.]])*scale
    # Known interior, edge and vertex projections on a slender triangle.
    points = np.array([[.8,.02,.005], [1.,-.03,0.], [-.03,-.04,0.]])*scale
    expected = np.array([.005,.03,.05])*scale
    triangles = np.tile(triangle,(len(points),1,1))
    old = trimesh.constants.tol.zero
    independent = zero_tolerance_distances(points,triangles)
    assert trimesh.constants.tol.zero == old
    actual = corresponding_triangle_distances(points,triangles)
    exact = np.array([math.sqrt(float(exact_squared_triangle_distance(p,t))) for p,t in zip(points,triangles)])
    np.testing.assert_allclose(actual,expected,rtol=1e-12,atol=1e-16)
    np.testing.assert_allclose(independent,exact,rtol=1e-12,atol=1e-16)
    np.testing.assert_allclose(actual,exact,rtol=1e-12,atol=1e-16)
    assert exact_squared_triangle_distance((.5,1.,0.),((0.,0.,0.),(1.,0.,0.),(2.,0.,0.))) == 1


def test_frozen_simulated_go2_camera_transfer():
    destination = os.environ.get('ARGUS_GO2_TRANSFER_ARTIFACTS')
    folder = None if destination is None else Path(destination)
    if folder:
        folder.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    from src.bridge.scene_builder import _collect_assets
    assets = _collect_assets(Path('models/unitree_go2'))
    source_files = ('src/bridge/multi_bridge.py', 'src/bridge/depth.py', 'src/bridge/sensor_types.py',
        'src/bridge/scene_builder.py', 'src/bridge/platforms/go2.py', 'src/slam/depth_to_cloud.py',
        'src/slam/mesh_surface_diagnostic.py', 'tests/slam/test_go2_camera_transfer.py',
        'src/exploration/evaluation/episode.py', 'models/unitree_go2/go2.xml')
    report = dict(version='simulated_go2_transfer_v1', criteria_revision='9e985b0',
        observed_revision=subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip(),
        artifact_complete=False, acceptance_passed=False, profile=dict(slices=112,stacks=64,quads=4,samples=4),
        limits=dict(surface_witness_m=LIMIT_M,frontal_axial_m=.001,min_admitted=4096,
                    min_mesh=64,min_boundary=64,manual_cloud_agreement_m=1e-12,oracle_agreement_m=1e-9),
        intrinsics=asdict(K), cases=[], views=[], source_sha256={p:_hash(p) for p in source_files},
        asset_sha256={name:hashlib.sha256(data).hexdigest() for name,data in sorted(assets.items())},
        versions=dict(mujoco=mujoco.__version__,numpy=np.__version__,trimesh=trimesh.__version__),
        physics_steps=0, live_exploration_attempts=0, physical_trials=0,
        operational_evidence_ready=False, capture_lifecycle_attested=False,
        claims=dict(surface_consistency='empirical_reserved_cases',first_visible_surface='unavailable',
                    empty_sensing_volume='unavailable',collision_clearance='unavailable',
                    independent_pose='unavailable',mount_error='unavailable'))

    def save():
        if folder:
            (folder/'campaign-report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    save()
    for case in RESERVED:
        case_start = time.perf_counter()
        scene = load_scenario(case.scene)
        positions = dict(robot_a=case.a,robot_b=case.b)
        def model_factory():
            model = _benchmark_model(scene, positions)
            model.vis.quality.numslices = 112
            model.vis.quality.numstacks = 64
            model.vis.quality.numquads = 4
            model.vis.quality.offsamples = 4
            return model
        bridge = MultiRobotBridge(MultiRobotConfig(spawn_positions=positions,
            spawn_headings=dict(robot_a=case.yaw_a,robot_b=case.yaw_b),
            resolution=(320,240),boot_phase_steps=0,launch_viewer=False),model_factory=model_factory)
        case_record = dict(case=asdict(case), acquisition_complete=False)
        report['cases'].append(case_record)
        save()
        try:
            frames = bridge.start()  # ACTUAL normal RGB/depth capture, no physics.
            acquired = time.perf_counter()
            model, data = bridge.mj_model, bridge.mj_data
            assert data.time == 0. and np.all(model.cam_fovy == 70.)
            vertices, faces, owners, geometry = compiled_sensing_reference(model,data)
            index = TriangleSurfaceIndex(vertices,faces,owners)
            full_mesh = trimesh.Trimesh(vertices=vertices,faces=faces,process=False)
            case_record.update(acquisition_complete=True,geometry=geometry,
                reference_vertices=len(vertices),reference_triangles=len(faces),
                near_clip_m=float(model.vis.map.znear*model.stat.extent),
                far_clip_m=float(model.vis.map.zfar*model.stat.extent),
                excluded_contact_mask_geoms=int(np.count_nonzero((model.geom_group==3) &
                    ((model.geom_contype!=0)|(model.geom_conaffinity!=0)))),
                acquire_setup_wall_s=acquired-case_start)
            if folder:
                mujoco.mj_saveModel(model,str(folder/(case.name+'.mjb')))
                (folder/(case.name+'.xml')).write_text(scene.mjcf_xml,encoding='utf-8')
                np.savez_compressed(folder/(case.name+'-reference.npz'),vertices=vertices,faces=faces,geom_ids=owners,
                    qpos=data.qpos.copy(),qvel=data.qvel.copy(),simulation_time_s=float(data.time))
            for robot, frame in frames.items():
                view_start = time.perf_counter()
                record = dict(case=case.name,robot=robot,status='invalid',reason='incomplete_scoring',
                    acquisition_complete=True,capture_lifecycle_attested=False,simulation_time_s=frame.sim_time)
                report['views'].append(record)
                save()
                try:
                    renderer = bridge._renderers[robot]
                    audit = inspect_classic_gl(renderer)
                    renderer.enable_segmentation_rendering()
                    try:
                        segmentation = renderer.render().copy()
                    finally:
                        renderer.disable_segmentation_rendering()
                    if folder:
                        np.savez_compressed(folder/(case.name+'-'+robot+'-capture.npz'),
                            rgb=frame.rgb,depth=frame.depth,segmentation=segmentation,
                            reference_world_from_camera=frame.ground_truth_pose,nominal_body_from_camera=frame.body_from_camera)
                    valid = np.isfinite(frame.depth) & (frame.depth>0) & (frame.depth<=10.)
                    rows, cols = np.nonzero(valid)
                    points = np.asarray(depth_to_pointcloud(frame.depth,frame.rgb,K,cloud_config_key='1').points)
                    z = frame.depth[valid].astype(np.float64)
                    manual = np.column_stack(((cols-K.cx)/K.fx*z,-(rows-K.cy)/K.fy*z,-z))
                    if len(points)!=len(z) or not len(points):
                        raise ValueError('Admitted mask/cloud correspondence missing')
                    manual_error = float(np.max(np.abs(points-manual)))
                    pose = frame.ground_truth_pose  # Offline reference placement ONLY.
                    world = points @ pose[:3,:3].T+pose[:3,3]
                    witness = index.witnesses(world)
                    distances = witness['distances_m']
                    labelled = segmentation[:,:,1] == int(mujoco.mjtObj.mjOBJ_GEOM)
                    label_ids = segmentation[:,:,0]
                    mesh_pixels = np.zeros(valid.shape,dtype=bool)
                    mesh_pixels[labelled] = model.geom_type[label_ids[labelled]] == int(mujoco.mjtGeom.mjGEOM_MESH)
                    mesh_mask, boundary_mask = mesh_pixels[valid], _boundary(segmentation)[valid]
                    # Separate region-classification oracle on ALL points and
                    # corresponding original triangles, with no BVH distance reuse.
                    selected = vertices[faces[witness['primitive_ids']]]
                    oracle = np.linalg.norm(world-trimesh.triangles.closest_point(selected,world),axis=1)
                    oracle_delta = float(np.max(np.abs(oracle-distances)))
                    nearest_indices = {0,len(points)//2,len(points)-1,int(np.argmax(distances))}
                    for mask in (mesh_mask,boundary_mask):
                        if np.any(mask):
                            locations = np.flatnonzero(mask)
                            nearest_indices.add(int(locations[np.argmax(distances[mask])]))
                    nearest = []
                    for i in sorted(nearest_indices):
                        _, distance, triangle = trimesh.proximity.closest_point_naive(full_mesh,world[i:i+1])
                        nearest.append(dict(point_index=i,full_union_distance_m=float(distance[0]),
                            witness_distance_m=float(distances[i]),oracle_triangle=int(triangle[0])))
                    failures = []
                    if len(points)<4096:failures.append('insufficient_admitted_points')
                    if manual_error>1e-12:failures.append('manual_unprojection_disagreement')
                    if not np.isfinite(oracle).all() or oracle_delta>1e-9:failures.append('triangle_oracle_disagreement')
                    if np.max(distances)>LIMIT_M:failures.append('surface_witness_limit_exceeded')
                    if robot in case.mesh_robots:
                        if np.count_nonzero(mesh_mask)<64:failures.append('mesh_not_exercised')
                        if np.count_nonzero(boundary_mask)<64:failures.append('occlusion_boundary_not_exercised')
                    axial_error = None
                    if robot=='robot_a' and case.frontal_a_m is not None:
                        axial_error = float(np.max(np.abs(z-case.frontal_a_m)))
                        if len(points)!=320*240:failures.append('incomplete_frontal_view')
                        if axial_error>.001:failures.append('frontal_axial_limit_exceeded')
                        if np.min(z)>case.min_a_ceiling_m:failures.append('near_range_not_exercised')
                    if audit.status!='observed':failures.append('source_audit_unavailable')
                    record.update(status='failed' if failures else 'passed',reason=','.join(failures) if failures else 'within_frozen_transfer_criteria',
                        kind='empirical_validation',operational_evidence_ready=False,
                        expected_admitted_points=int(np.count_nonzero(valid)),observed_points=len(points),
                        invalid_depth_pixels=int(np.count_nonzero(frame.depth==0)),
                        above_ten_m_pixels=int(np.count_nonzero(frame.depth>10.)),
                        min_axial_m=float(np.min(z)),max_axial_m=float(np.max(z)),
                        max_surface_witness_m=float(np.max(distances)),n_exceedances=int(np.count_nonzero(distances>LIMIT_M)),
                        p95_surface_witness_m=float(np.quantile(distances,.95)),p99_surface_witness_m=float(np.quantile(distances,.99)),
                        mesh_labelled_points=int(np.count_nonzero(mesh_mask)),boundary_labelled_points=int(np.count_nonzero(boundary_mask)),
                        max_mesh_labelled_witness_m=float(np.max(distances[mesh_mask])) if np.any(mesh_mask) else None,
                        max_boundary_labelled_witness_m=float(np.max(distances[boundary_mask])) if np.any(boundary_mask) else None,
                        manual_cloud_disagreement_m=manual_error,all_point_triangle_oracle_disagreement_m=oracle_delta,
                        independent_nearest_subset=nearest,max_frontal_axial_error_m=axial_error,
                        source_audit=audit.snapshot(),wall_score_diagnostic_s=time.perf_counter()-view_start)
                    if folder:
                        np.savez_compressed(folder/(case.name+'-'+robot+'-score.npz'),
                            points_camera=points,points_world_reference=world,distances_m=distances,
                            primitive_ids=witness['primitive_ids'],geom_ids=witness['geom_ids'],
                            oracle_distances_m=oracle,mesh_label_mask=mesh_mask,boundary_label_mask=boundary_mask)
                except Exception as error:
                    record.update(status='invalid',reason=type(error).__name__+':'+str(error))
                save()
        except Exception as error:
            case_record['error'] = type(error).__name__+':'+str(error)
            existing = {r['robot'] for r in report['views'] if r['case']==case.name}
            for robot in ('robot_a','robot_b'):
                if robot not in existing:
                    report['views'].append(dict(case=case.name,robot=robot,status='invalid',
                        reason=case_record['error'],acquisition_complete=False))
            save()
        finally:
            bridge.stop()
        case_record['elapsed_wall_s'] = time.perf_counter()-case_start
        save()
    report['artifact_complete'] = len(report['views'])==16 and all(r['status']!='invalid' for r in report['views'])
    report['acceptance_passed'] = report['artifact_complete'] and all(r['status']=='passed' for r in report['views'])
    report['elapsed_wall_s'] = time.perf_counter()-started
    report['finished_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    if folder:
        report['artifact_sha256'] = {p.name:_hash(p) for p in sorted(folder.iterdir()) if p.suffix in ('.npz','.mjb','.xml')}
    save()
    assert len(report['cases'])==8 and len(report['views'])==16
    assert report['artifact_complete'], [(r['case'],r['robot'],r['reason']) for r in report['views'] if r['status']=='invalid']
    assert not report['operational_evidence_ready'] and not report['capture_lifecycle_attested']
