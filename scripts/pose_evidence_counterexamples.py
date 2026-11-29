"""Deterministic analytical counterexamples, not live exploration or calibration.

Paired worlds below produce indistinguishable available inputs under explicitly
stated missing assumptions. No simulator is used; truth is only an offline
scoring label. The production ICP solver is exercised without mocked metrics.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.bridge.sensor_types import CameraIntrinsics, SensorFrame
from src.slam.slam_pipeline import SLAMPipeline


def box_depth(camera, intrinsics, *, world_rotation=None, world_translation=None, scale=1.):
    """Ray/box exits in camera axial metres; box and camera may share a gauge."""
    rotation = np.eye(3) if world_rotation is None else world_rotation
    translation = np.zeros(3) if world_translation is None else world_translation
    local_camera = np.eye(4)
    local_camera[:3, :3] = rotation.T @ camera[:3, :3]
    local_camera[:3, 3] = rotation.T @ (camera[:3, 3] - translation)
    v, u = np.indices((intrinsics.height, intrinsics.width))
    rays = np.stack(((u - intrinsics.cx) / intrinsics.fx,
                     -(v - intrinsics.cy) / intrinsics.fy, -np.ones_like(u)), axis=-1)
    rays = rays @ local_camera[:3, :3].T
    lower = scale * np.array([-1.5, -1., -4.])
    upper = scale * np.array([2., 1., 1.])
    with np.errstate(divide='ignore', invalid='ignore'):
        distances = (np.where(rays > 0, upper, lower) - local_camera[:3, 3]) / rays
    return np.min(np.where(distances > 0, distances, np.inf), axis=-1)


def solve_identical(depth, intrinsics):
    """Seed and match the actual measured depth; never provide scoring truth."""
    pipeline = SLAMPipeline(intrinsics, cloud_config_key='1')
    rgb = np.zeros((*depth.shape, 3), np.uint8)
    for time in (0., .1):
        pipeline.process_frame(SensorFrame(rgb, depth.astype(np.float32), np.eye(4), time))
    metrics = pipeline.registration_metrics
    return {k: metrics[k] for k in ('accepted', 'observable_rank', 'fitness', 'inlier_rmse')}


def counterexamples():
    intrinsics = CameraIntrinsics.from_fov(96, 72)
    identity = np.eye(4)
    depth = box_depth(identity, intrinsics)
    full_rank = solve_identical(depth, intrinsics)
    rows = []

    def add(name, discrepancy, *, input_difference=0., assumption, solver=None, **details):
        rows.append(dict(name=name, max_input_difference_m=float(input_difference),
                         discrepancy=discrepancy, missing_assumption=assumption,
                         solver=solver, **details))

    moved = identity.copy()
    moved[:3, 3] = [3., -2., 1.]
    shifted = box_depth(moved, intrinsics, world_translation=moved[:3, 3])
    add('initial_translation_gauge', {'translation_m': float(np.linalg.norm(moved[:3, 3]))},
        input_difference=np.max(np.abs(depth - shifted)), solver=full_rank,
        assumption='Independently bounded initial camera/world translation; supplied seed is a nominal value.')

    turned = identity.copy()
    turned[:3, :3] = Rotation.from_rotvec([.1, -.05, .03]).as_matrix()
    rotated = box_depth(turned, intrinsics, world_rotation=turned[:3, :3])
    add('initial_attitude_gauge', {'attitude_rad': float(Rotation.from_matrix(turned[:3, :3]).magnitude())},
        input_difference=np.max(np.abs(depth - rotated)), solver=full_rank,
        assumption='Independently bounded initial attitude; rotate camera and scene together.')

    scale = 1.1
    physical = box_depth(identity, intrinsics, scale=scale)
    add('depth_scale', {'axial_point_m': float(np.max(physical - depth))},
        input_difference=np.max(np.abs(physical / scale - depth)), solver=full_rank,
        assumption='Known metric scale; world B is 1.1 times larger, sensor B underreports by 1/1.1.',
        scale=scale)

    # An offset cannot in general be absorbed by one rigid pose in a rich scene.
    # A fronto-parallel wall is enough to show non-identifiability of depth bias.
    wall = np.full_like(depth, 2.)
    add('depth_offset', {'axial_point_m': .1},
        input_difference=np.max(np.abs((wall + .1) - .1 - wall)),
        assumption='Calibrated axial offset; a wall 0.1 m farther plus -0.1 m sensor bias has identical depth.',
        solver=solve_identical(wall, intrinsics))

    edge_u = intrinsics.width - 1
    x_nominal = (edge_u - intrinsics.cx) * 2. / intrinsics.fx
    x_other = (edge_u - intrinsics.cx) * 2. / (1.1 * intrinsics.fx)
    add('intrinsic_focal_bias', {'lateral_point_m': abs(x_nominal - x_other)},
        assumption='Bounded focal calibration; a fronto-parallel wall has identical axial depth at either focal length.',
        nominal_fx_px=intrinsics.fx, alternative_fx_px=1.1 * intrinsics.fx)
    add('intrinsic_principal_point_bias', {'lateral_point_m': 2. / intrinsics.fx},
        assumption='Bounded principal point; a one-pixel shift changes unprojected points on the same uniform wall.')

    # Camera pose/observations are identical; different true mounts give different body poses.
    mount = identity.copy()
    mount[:3, 3] = [.1, 0., 0.]
    mount[:3, :3] = Rotation.from_rotvec([0., 0., .02]).as_matrix()
    body = np.linalg.inv(mount)
    add('body_camera_mount_bias', {'body_translation_m': float(np.linalg.norm(body[:3, 3])),
                                 'body_attitude_rad': .02},
        assumption='Independently bounded mounting calibration; nominal mount does not measure the actual one.')

    # The same fixed world contains two congruent rooms. Without an independent
    # displacement/domain bound, capture can occur in either room (6 m apart).
    duplicate = identity.copy()
    duplicate[0, 3] = 6.
    duplicate_depth = box_depth(duplicate, intrinsics, world_translation=np.array([6., 0., 0.]))
    add('repeated_geometry_wrong_branch', {'translation_m': 6.},
        input_difference=np.max(np.abs(depth - duplicate_depth)), solver=full_rank,
        assumption='A displacement/domain bound excluding the other room or independently identified landmarks.',
        exclusion='Discrete-capture ambiguity; no claim of a dynamically feasible 6 m jump in 0.1 s.')

    # A frozen packet can conceal translation AND attitude in an otherwise rich view.
    add('frozen_capture', {'translation_m': .2, 'attitude_rad': .03}, solver=full_rank,
        assumption='Independent capture freshness and bounded sensor faults; timestamps alone do not attest exposure.')
    add('weak_wall_geometry', {'translation_m': .2}, solver=solve_identical(wall, intrinsics),
        assumption='Tangential displacement prior; translating parallel to an infinite wall preserves depth.')

    # Exact rigid composition about one axis; no independence assumption.
    count, true_step, scale_bias, angle_bias = 100, .01, .1, .001
    estimated = identity.copy()
    actual = identity.copy()
    measured_step, physical_step = identity.copy(), identity.copy()
    measured_step[:3, 3] = [0., 0., (1 + scale_bias) * true_step]
    physical_step[:3, 3] = [0., 0., true_step]
    measured_step[:3, :3] = Rotation.from_rotvec([0., 0., angle_bias]).as_matrix()
    for _ in range(count):
        estimated = estimated @ measured_step
        actual = actual @ physical_step
    add('correlated_chain_drift',
        {'translation_m': float(np.linalg.norm(estimated[:3, 3] - actual[:3, 3])),
         'attitude_rad': float(Rotation.from_matrix(estimated[:3, :3]).magnitude())},
        assumption='Bound on systematic increment bias; this is transform algebra, not a claim ICP produces these increments.',
        increments=count, per_increment_translation_bias_m=scale_bias * true_step,
        per_increment_attitude_bias_rad=angle_bias,
        invalid_independence_prediction_m=np.sqrt(count) * scale_bias * true_step)
    add('correlated_repeated_measurements', {'axial_point_m': .1},
        assumption='Joint sensor error model; 100 copies of the same +0.1 m biased measurement keep +0.1 m bias.',
        repeats=100, actual_mean_bias_m=float(np.mean(np.full(100, .1))),
        invalid_independence_prediction_m=.1 / np.sqrt(100))
    # A well-conditioned local system can absorb a coherent bias exactly.
    points = np.array([[0., 1., 0.], [0., 0., 1.], [1., 0., 0.],
                       [0., 0., 0.], [0., 0., 0.], [0., 0., 0.]])
    normals = np.array([[0., 0., 1.], [1., 0., 0.], [0., 1., 0.],
                        [1., 0., 0.], [0., 1., 0.], [0., 0., 1.]])
    jacobian = np.column_stack((np.cross(points, normals), normals))
    biased_increment = np.array([.02, .01, -.01, .1, 0., 0.])
    biased_rhs = jacobian @ biased_increment
    fitted, _, rank, singular = np.linalg.lstsq(jacobian, biased_rhs, rcond=.01)
    add('full_rank_coherent_linear_bias',
        {'translation_m': float(np.linalg.norm(fitted[3:])),
         'rotation_vector_rad': float(np.linalg.norm(fitted[:3]))},
        assumption='Independent bound on coherent RHS/model bias; local linear algebra only, not nonlinear ICP execution.',
        linear_rank=int(rank), condition_number=float(singular[0] / singular[-1]),
        max_linear_residual=float(np.max(np.abs(jacobian @ fitted - biased_rhs))))
    return dict(version=1, scope='analytical counterexamples, not calibrated or certified bounds',
                intrinsics=asdict(intrinsics), cases=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = counterexamples()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(report, indent=2, allow_nan=False) + '\n')
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
