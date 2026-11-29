"""Synthetic evidence for tests of behavior conditional on metric bounds.

These are deliberately invented test inputs, never truth-derived calibration or
evidence that ICP supplies a real certificate. Production-default stopping is
tested separately. Numerical rank-loss checks remain active.
"""
from dataclasses import replace

from tests.exploration.test_pose_support_integration import certificate


def supply_test_bounds(run):
    for robot in run.coordinator.robots.values():
        original = robot.slam.process_frame

        def bounded(frame, original=original):
            result = original(frame)
            return replace(result, metrics={**result.metrics, 'pose_map_uncertainty': certificate(frame.sim_time)})

        robot.slam.process_frame = bounded
