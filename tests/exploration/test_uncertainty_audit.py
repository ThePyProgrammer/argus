"""Independent truth-based audit stays separate from the live bound contract."""
import numpy as np
import pytest
import json
from scipy.spatial.transform import Rotation

from scripts.audit_pose_uncertainty import decompose, audit_evidence_availability, audit


def test_audit_separates_height_attitude_range_and_actual_placement():
    truth = np.eye(4)
    estimated = np.eye(4)
    estimated[2, 3] = .02
    estimated[:3, :3] = Rotation.from_rotvec([0., .01, 0.]).as_matrix()
    local = np.array([[0., 0., 10.], [1., 0., 1.]])
    points = local @ estimated[:3, :3].T + estimated[:3, 3]
    row = decompose(dict(estimated=estimated, truth=truth, points=points, time_s=1.))
    assert row['translation_m'] == pytest.approx(.02)
    assert row['attitude_rad'] == pytest.approx(.01)
    assert row['range_m'] == pytest.approx(10.)
    assert row['pose_induced_envelope_m'] == pytest.approx(.02 + 20 * np.sin(.005))
    assert row['measured_max_placement_m'] == pytest.approx(np.linalg.norm(points - local, axis=1).max())
    assert row['pose_induced_envelope_m'] >= row['measured_max_placement_m']


def test_availability_replay_never_scores_missing_bounds_as_zero_exceedances():
    rows = [dict(time_s=0., registration=dict(accepted=True,
                    pose_map_support=dict(state='seeded'))),
            dict(time_s=.1, registration=dict(accepted=False,
                    pose_map_support=dict(state='unavailable'))),
            dict(time_s=.2, registration=dict(accepted=True,
                    pose_map_support=dict(state='observable')))]
    result = audit_evidence_availability(rows)
    assert result['observations'] == result['unavailable'] == 3
    assert result['certified'] == result['invalid'] == 0
    assert result['bound_exceedances'] is None
    assert result['unavailable_fraction'] == 1.
    assert result['numerical_support_not_recorded'] == 0
    # No truth/estimated pose/point labels were present in these inputs.
    assert audit_evidence_availability([])['unavailable_fraction'] is None


def test_empty_all_stop_archive_still_reports_observation_availability(tmp_path):
    (tmp_path / 'scans').mkdir()
    (tmp_path / 'scans/manifest.json').write_text(json.dumps(dict(
        version=1, complete=True, robots={}, chunks=[])))
    (tmp_path / 'diagnosis.json').write_text(json.dumps(dict(poses=[dict(
        robot='robot_a', time_s=0., registration=dict(accepted=True,
            pose_map_support=dict(state='seeded')))])))
    result = audit(tmp_path)['robots']['robot_a']
    assert result['scans'] == result['points'] == 0
    assert result['evidence_availability']['unavailable'] == 1
    assert all(value is None for value in result['maxima'].values())
