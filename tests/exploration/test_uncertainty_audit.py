"""Independent truth-based audit stays separate from the live bound contract."""
import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from scripts.audit_pose_uncertainty import decompose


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
