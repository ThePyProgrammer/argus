"""Contract checks for the opt-in offline RGB-D SLAM comparison."""

import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from scipy.spatial import cKDTree

from scripts.benchmark_slam_gpu import COUNT, CORRESPONDENCE_M, read_replay, rejection_cases, sha256, write_json


class ReplayContracts(unittest.TestCase):
    def test_rejects_changed_archive_and_out_of_order_clock(self):
        with TemporaryDirectory() as temporary:
            source = Path(temporary)
            archive = source / "rgbd.npz"
            np.savez_compressed(archive, depth=np.zeros((COUNT, 1, 2, 2), dtype=np.float32),
                rgb=np.zeros((COUNT, 1, 2, 2, 3), dtype=np.uint8), time_s=np.arange(COUNT)[::-1])
            manifest = dict(status="completed", archive_sha256="incorrect")
            write_json(source / "report.json", manifest)
            with self.assertRaisesRegex(ValueError, "digest"):
                read_replay(source, {})
            manifest["archive_sha256"] = sha256(archive)
            write_json(source / "report.json", manifest)
            with self.assertRaisesRegex(ValueError, "timestamp order"):
                read_replay(source, {})

    def test_cpu_refuses_invalid_overlap_and_rank_loss(self):
        outcomes = rejection_cases()
        for name, outcome in outcomes.items():
            with self.subTest(name=name):
                self.assertFalse(outcome["accepted"])
                np.testing.assert_array_equal(outcome["held_pose"], np.eye(4))
        self.assertEqual(outcomes["rank-one-prepared-line"]["observable_rank"], 1)
        self.assertEqual(outcomes["rank-one-prepared-line"]["rejection_reason"], "insufficient_rank")

    def test_cuda_resolves_ties_and_preserves_strict_cutoff(self):
        if importlib.util.find_spec("warp") is None:
            self.skipTest("Optional Warp package is unavailable")
        import warp as wp

        if not wp.is_cuda_available():
            self.skipTest("Optional CUDA device is unavailable")
        from scripts.slam_warp_correspondence import WarpCorrespondence

        cut = CORRESPONDENCE_M
        reference = np.array([[0., 0., 0.], [0., 0.02, 0.]])
        points = np.array([[0., 0.01, 0.], [np.nextafter(cut, 0.), 0., 0.], [cut, 0., 0.],
                           [np.nextafter(cut, 1.), 0., 0.], [10., 10., 10.]])
        counts = dict(cpu_ambiguous_queries=0, queried_points=0)
        candidate = WarpCorrespondence(reference, cut, wp.get_device("cuda:0"), counts)
        got_distance, got_index = candidate.query(points)
        distance, index = cKDTree(reference).query(points)
        inliers = distance < cut
        np.testing.assert_array_equal(got_distance < cut, inliers)
        np.testing.assert_array_equal(got_index[inliers], index[inliers])
        self.assertGreaterEqual(counts["cpu_ambiguous_queries"], 4)
        self.assertEqual(counts["queried_points"], len(points))


if __name__ == "__main__":
    unittest.main()
