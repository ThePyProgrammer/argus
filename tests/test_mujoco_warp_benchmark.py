"""Contracts of the offline harness without loading a GPU backend."""

import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import mujoco

from scripts.benchmark_mujoco_warp import contact_pairs, unpack_rgb, verify_frame, verify_gl
from src.bridge.depth import clean_metric_depth
from src.slam.empirical_map_contract import assess_empirical_map_request


class BenchmarkContracts(unittest.TestCase):
    def test_packed_rgb_order_and_axial_metres(self):
        rgb = unpack_rgb(np.array([[0xFF123456, 0xFFAABBDD]], dtype=np.uint32)).reshape(1, 2, 3)
        np.testing.assert_array_equal(rgb, [[[0x12, 0x34, 0x56], [0xAA, 0xBB, 0xDD]]])
        depth = clean_metric_depth(np.array([[0.249, 0.0]], dtype=np.float32), 25.)
        np.testing.assert_array_equal(depth, np.array([[0.249, 0.0]], dtype=np.float32))
        verify_frame(rgb, depth, 2, 1, 0.25, 0.25)
        with self.assertRaisesRegex(ValueError, "timestamp"):
            verify_frame(rgb, depth, 2, 1, 250.0, 0.25)
        with self.assertRaisesRegex(ValueError, "timestamp"):
            verify_frame(rgb, depth, 2, 1, float("nan"), 0.25)
        with self.assertRaisesRegex(ValueError, "shape"):
            verify_frame(rgb, depth.T, 2, 1, 0.25, 0.25)

    def test_contact_pairs_use_canonical_geom_fields(self):
        model = mujoco.MjModel.from_xml_string(
            '<mujoco><worldbody><geom type="plane" size="1 1 .1"/>'
            '<body pos="0 0 .04"><freejoint/><geom size=".1"/></body></worldbody></mujoco>'
        )
        data = mujoco.MjData(model)
        mujoco.mj_forward(model, data)
        self.assertGreater(data.ncon, 0)
        # Emulate a host conversion that updates geom but leaves legacy fields stale.
        for contact in data.contact:
            contact.geom1, contact.geom2 = 9, 10
        self.assertEqual(contact_pairs(data), [(0, 1)])

    def test_no_return_far_cutoff_and_free_space_refusal(self):
        raw = np.array([[0, np.nan, np.inf, -1, 0.2, 19.7, 19.81, 20]], dtype=np.float32)
        depth = clean_metric_depth(raw, 20.0)
        np.testing.assert_array_equal(depth, np.array([[0, 0, 0, 0, 0.2, 19.7, 0, 0]], dtype=np.float32))
        refusal = assess_empirical_map_request(depth, expected_identity=None, now_s=0.0,
                                               operation="free_sensing_volume")
        self.assertEqual(refusal.status, "refused")

    def test_requested_gl_adapter_fails_closed(self):
        report = {}
        audit = dict(status="observed", context_restored=True,
                     facts=dict(vendor="Integrated vendor", renderer="Default adapter", version="4.6"))
        with patch("scripts.benchmark_mujoco_warp.inspect_classic_gl",
                   return_value=SimpleNamespace(snapshot=lambda: audit)):
            with self.assertRaisesRegex(RuntimeError, "Requested OpenGL adapter"):
                verify_gl(object(), "discrete", report)
            self.assertEqual(report["opengl"], [audit])
        audit = dict(status="unavailable", context_restored=False, reason="missing context")
        with patch("scripts.benchmark_mujoco_warp.inspect_classic_gl",
                   return_value=SimpleNamespace(snapshot=lambda: audit)):
            with self.assertRaisesRegex(RuntimeError, "adapter unverified"):
                verify_gl(object(), "", report)

    def test_renderer_identity_independent_of_compatibility_audit(self):
        report = {}
        audit = dict(status="unavailable", context_restored=True, reason="profile unsupported")
        identity = dict(vendor="discrete vendor", renderer="GPU", version="4.6")
        with patch("scripts.benchmark_mujoco_warp.inspect_classic_gl",
                   return_value=SimpleNamespace(snapshot=lambda: audit)):
            with patch("scripts.benchmark_mujoco_warp.read_gl_identity", return_value=identity):
                verify_gl(object(), "discrete", report)
        self.assertEqual(report["opengl_identity"], [identity])
        self.assertEqual(report["opengl"], [audit])


if __name__ == "__main__":
    unittest.main()
