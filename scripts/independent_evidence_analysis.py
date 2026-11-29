"""Offline conditional analysis for #14; every positive input is SYNTHETIC.

No sensor is calibrated here, and no production certificate is emitted. The
report tests a proposed evidence bundle against the existing ambiguity fixtures.
See exploration-independent-evidence-design.md for the frozen premises/targets.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
import time

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.pose_evidence_counterexamples import counterexamples
from src.slam.uncertainty import DepthOnlyEvidenceProvider


def nonnegative(value):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError('Expected a finite nonnegative real number, excluding bool')
    return float(value)


def translation_enclosure(estimate, reference, reference_radius_m):
    """Conditional Euclidean triangle inequality; inputs are not attestations."""
    radius = nonnegative(reference_radius_m)
    estimate, reference = np.asarray(estimate), np.asarray(reference)
    if any(v.shape != (3,) or not np.isfinite(v).all() for v in (estimate, reference)):
        raise ValueError('Expected finite 3D translations')
    result = float(np.linalg.norm(estimate - reference)) + radius
    if not math.isfinite(result):
        raise ValueError('Translation enclosure overflow')
    return result


def attitude_enclosure(estimate, reference, reference_radius_rad):
    """SO(3) metric triangle inequality, capped at its diameter pi."""
    radius = nonnegative(reference_radius_rad)
    estimate, reference = np.asarray(estimate), np.asarray(reference)
    for rotation in (estimate, reference):
        if (rotation.shape != (3, 3) or not np.isfinite(rotation).all()
                or not np.allclose(rotation.T @ rotation, np.eye(3), atol=1e-12, rtol=0)
                or not np.isclose(np.linalg.det(rotation), 1., atol=1e-12, rtol=0)):
            raise ValueError('Expected proper rotations')
    if radius > math.pi:
        raise ValueError('Attitude radius must be <= pi')
    return min(math.pi, float(Rotation.from_matrix(reference.T @ estimate).magnitude()) + radius)


def disjoint_balls(center_separation, radius_a, radius_b):
    """Disjoint only for strict separation; touching closed sets are ambiguous."""
    return nonnegative(center_separation) > nonnegative(radius_a) + nonnegative(radius_b)


def point_enclosure(axial_m, ray_norm, axial_error_m, ray_error):
    z, q, ez, eq = map(nonnegative, (axial_m, ray_norm, axial_error_m, ray_error))
    result = ez * q + (z + ez) * eq
    if not math.isfinite(result):
        raise ValueError('Point enclosure overflow')
    return result


def capture_age_with_clock_error(decision_s, capture_s, clock_error_s):
    """Upper age under a supplied clock-error premise; does not verify exposure.

    Reject if any allowed clock offset makes capture future-dated. Callers must
    separately establish exposure identity, source integrity and clock bounds.
    """
    now, capture, error = map(nonnegative, (decision_s, capture_s, clock_error_s))
    if now - capture < error:
        raise ValueError('Capture may be in the future')
    return now - capture + error


def feasibility_budget():
    """Frozen targets only, not measured accuracy or production settings."""
    capture_t = translation_enclosure([.002, 0., 0.], np.zeros(3), .002)
    capture_a = attitude_enclosure(Rotation.from_rotvec([0., 0., .0005]).as_matrix(),
                                   np.eye(3), .0005)
    decision_t, decision_a = capture_t + .001, capture_a + .0002
    measurement = point_enclosure(3.5, 1.4, .001, .0002)
    # This is a one-scan screen, not a certificate for historical map contents.
    insertion = decision_t + 2 * 5. * math.sin(decision_a / 2) + measurement
    body = decision_t + 2 * .5 * math.sin(decision_a / 2) + .001
    return dict(kind='synthetic_conditional_feasibility_only',
                capture_translation_m=capture_t, capture_attitude_rad=capture_a,
                decision_translation_m=decision_t, decision_attitude_rad=decision_a,
                point_measurement_m=measurement, one_scan_placement_m=insertion,
                body_origin_m=body, combined_one_scan_m=body + insertion,
                screen_limit_m=.025, comparison_budget_m=.050,
                screen_passed=body + insertion <= .025,
                comparison_slack_m=.050 - body - insertion,
                body_heading_rad=decision_a + .0005,
                exclusions=['old maps', 'future motion', 'stopping', 'physical calibration',
                            'runtime availability', 'dynamic scene validity'])


def analyze():
    started = time.perf_counter()
    existing = counterexamples()
    # A hypothetical measurement in world A and one in world B, both with
    # independently justified radii, must have disjoint feasible sets. Values
    # come from the controlled worlds, not a second sensor or a runtime feed.
    witnesses = {
        'initial_translation_gauge': ('translation_m', .002, 'absolute_position'),
        'initial_attitude_gauge': ('attitude_rad', .0005, 'absolute_attitude'),
        'depth_scale': ('axial_point_m', .001, 'independent_metric_depth_calibration'),
        'depth_offset': ('axial_point_m', .001, 'independent_metric_depth_calibration'),
        'intrinsic_focal_bias': ('lateral_point_m', .0021002, 'surveyed_ray_calibration'),
        'intrinsic_principal_point_bias': ('lateral_point_m', .0021002, 'surveyed_ray_calibration'),
        'body_camera_mount_bias': ('body_translation_m', .001, 'inverse_mount_metrology'),
        'repeated_geometry_wrong_branch': ('translation_m', .002, 'unique_absolute_position'),
        'frozen_capture': (None, None, 'independently_bound_exposure_identity'),
        'weak_wall_geometry': ('translation_m', .002, 'absolute_position'),
        'correlated_chain_drift': ('translation_m', .002, 'per_capture_absolute_position'),
        'correlated_repeated_measurements': ('axial_point_m', .001, 'independent_metric_depth_calibration'),
        'full_rank_coherent_linear_bias': ('translation_m', .002, 'per_capture_absolute_position'),
    }
    rows = []
    for case in existing['cases']:
        name = case['name']
        quantity, radius, function = witnesses[name]
        if quantity is None:
            # A trusted exposure counter bound to image bytes differs. Merely
            # writing this number beside stale bytes would not be evidence.
            separation, radius, distinction = 1., 0., True
        else:
            separation = case['discrepancy'][quantity]
            distinction = disjoint_balls(separation, radius, radius)
        provider = DepthOnlyEvidenceProvider()
        provider.observe(0., accepted=True, seeded=True, support_state='seeded')
        state = ('unobservable_motion' if name == 'weak_wall_geometry' else 'observable')
        record = provider.observe(.1, accepted=True, seeded=False, support_state=state)
        rows.append(dict(name=name, proposed_function=function,
                         synthetic_separation=separation, quantity=quantity or 'exposure_counter',
                         synthetic_radius_each=radius, conditional_distinction=distinction,
                         actual_evidence_source='not_available',
                         production_status=record.status,
                         production_bounds=[record.translation_bound_m, record.attitude_bound_rad,
                                            record.point_measurement_bound_m],
                         production_history_lost=record.history_lost))
    budget = feasibility_budget()
    return dict(version=1, kind='offline_synthetic_conditional_analysis',
                certified_runtime_evidence=False,
                criteria='docs/notes/exploration-independent-evidence-design.md',
                cases=rows, feasibility=budget,
                conditional_distinctions=sum(r['conditional_distinction'] for r in rows),
                production_unavailable=sum(r['production_status'] == 'unavailable' for r in rows),
                physical_trials=0, physical_exceedances=None,
                independent_sensor_latency_s=None, operational_bounds=None,
                elapsed_wall_s=time.perf_counter() - started)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    report = analyze()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(report, indent=2, allow_nan=False) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'cases'}, allow_nan=False))
    if report['conditional_distinctions'] != 13 or not report['feasibility']['screen_passed']:
        raise SystemExit('Frozen analytical criteria failed; report preserved')


if __name__ == '__main__':
    main()
