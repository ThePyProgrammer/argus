"""Missing accuracy evidence cannot be manufactured by registration quality."""
import json

import numpy as np
import pytest

from src.slam.uncertainty import DepthOnlyEvidenceProvider
from src.exploration.pose_uncertainty import PoseMapUncertainty


def observe(provider, time=0., accepted=True, seeded=True, state='seeded'):
    return provider.observe(time, accepted=accepted, seeded=seeded, support_state=state)


def test_seed_rejection_recovery_and_reset_preserve_provenance_without_bounds():
    provider = DepthOnlyEvidenceProvider()
    seed = observe(provider)
    rejected = observe(provider, .1, False, False, 'unavailable')
    recovered = observe(provider, .2, True, False, 'observable')
    assert seed.reference_at_s == rejected.reference_at_s == 0.
    assert recovered.reference_at_s == .2 and recovered.accepted_increments == 1
    assert recovered.frame_id == seed.frame_id
    assert observe(DepthOnlyEvidenceProvider()).frame_id != seed.frame_id
    for record in (seed, rejected, recovered):
        assert record.kind == record.status == 'unavailable'
        assert record.translation_bound_m is record.attitude_bound_rad is None
        assert record.point_measurement_bound_m is None
        assert 'without_error_certificate' in record.seed_provenance
        assert 'historical_map_bound_m' not in record.snapshot()
        assert record.unavailable_map_contract()['historical_map_bound_m'] is None
        json.dumps(record.snapshot(), allow_nan=False)


@pytest.mark.parametrize('timestamp', [None, True, -1., float('inf'), float('nan'), 0.])
def test_invalid_time_is_json_safe_and_cannot_recover_from_later_good_match(timestamp):
    provider = DepthOnlyEvidenceProvider()
    observe(provider)
    record = observe(provider, timestamp, True, False, 'unobservable_motion')
    assert record.status == 'invalid' and record.history_lost
    json.dumps(record.snapshot(), allow_nan=False)
    later = observe(provider, 1., True, False, 'observable')
    assert later.status == 'invalid' and later.history_lost
    assert later.reference_at_s == 0.


def test_rank_loss_and_correlated_repetitions_never_create_accuracy_evidence():
    provider = DepthOnlyEvidenceProvider()
    observe(provider)
    for step in range(1, 101):
        record = observe(provider, step * .1, True, False,
                         'unobservable_motion' if step == 2 else 'observable')
        assert record.kind == 'unavailable'
        assert record.history_lost == (step >= 2)
        assert record.translation_bound_m is None
    assert record.accepted_increments == 100


def test_provider_adapter_is_rejected_by_map_consumer():
    record = observe(DepthOnlyEvidenceProvider())
    gate = PoseMapUncertainty()
    assert gate.check(record.unavailable_map_contract(), now=0., max_age=.15,
        pose=np.eye(4), points=np.empty((0, 3)), camera_offset=.4,
        budget=.05, body_xy=np.zeros(2)) == 'pose_uncertainty_unavailable'
    assert gate.navigation is None and gate.frame_id is None


def test_unseeded_accepted_transform_does_not_create_absolute_reference():
    record = observe(DepthOnlyEvidenceProvider(), seeded=False, state='observable')
    assert record.status == 'invalid' and record.reference_at_s is None


def test_pipeline_tracks_real_rejection_and_reset_without_reading_live_truth():
    from src.bridge.sensor_types import CameraIntrinsics
    from src.slam.slam_pipeline import SLAMPipeline
    from tests.slam.test_icp_motion import room_frame
    intrinsics = CameraIntrinsics.from_fov(96, 72)
    pipeline = SLAMPipeline(intrinsics, cloud_config_key='1')
    def process(time, missing=False):
        frame = room_frame(np.eye(4), intrinsics, time, np.eye(4))
        if time:
            frame.ground_truth_pose = None  # Later diagnostic truth must never be read.
        if missing:
            frame.depth = None
        pipeline.process_frame(frame)
        return pipeline.registration_metrics['pose_sensor_uncertainty']
    seed = process(0.)
    rejected = process(.1, missing=True)
    recovered = process(.2)
    assert rejected['reference_at_s'] == seed['reference_at_s'] == 0.
    assert recovered['reference_at_s'] == .2 and recovered['accepted_increments'] == 1
    assert recovered['kind'] == 'unavailable'
    pipeline.reset()
    assert process(0.)['frame_id'] != seed['frame_id']


def test_paired_world_counterexamples_and_real_solver():
    from scripts.pose_evidence_counterexamples import counterexamples
    report = counterexamples()
    cases = {r['name']: r for r in report['cases']}
    assert len(cases) == 13
    for name, row in cases.items():
        assert row['max_input_difference_m'] <= 1e-6
        assert max(row['discrepancy'].values()) >= .01
        solver = row['solver']
        if solver:
            assert solver['accepted'] and solver['fitness'] > .99
            assert solver['inlier_rmse'] < 1e-6
            assert solver['observable_rank'] == (3 if name in {'weak_wall_geometry', 'depth_offset'} else 6)
    drift = cases['correlated_chain_drift']
    assert drift['discrepancy']['translation_m'] == pytest.approx(.1)
    assert drift['discrepancy']['attitude_rad'] == pytest.approx(.1)
    assert drift['discrepancy']['translation_m'] > 9 * drift['invalid_independence_prediction_m']
    linear = cases['full_rank_coherent_linear_bias']
    assert linear['linear_rank'] == 6 and linear['condition_number'] < 3.
    assert linear['max_linear_residual'] < 1e-12
    json.dumps(report, allow_nan=False)
