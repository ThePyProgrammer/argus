"""End-to-end integration tests for the --control explore CLI mode.

Validates that ExplorationLoop runs through the full exploration pipeline
with a mock MuJoCo bridge (no real MuJoCo required). Tests cover:
- CLI argument parsing for explore mode
- Explicit uncertainty failure before the frontier warmup ends
- Separation of diagnostic ICP cloud from the withheld navigation map
- run_explore_mode function existence and callability
"""


import sys
from unittest.mock import patch

import numpy as np
import pytest

from src.bridge.sensor_types import CameraIntrinsics, SensorFrame
from src.exploration.config import ExplorationConfig
from src.exploration.coverage_tracker import ExplorationResult
from src.exploration.exploration_loop import ExplorationLoop
from src.exploration.frontier_detector import FrontierCluster
from src.slam.octomap_builder import OctoMapBuilder
from src.slam.registry import SLAMRegistry
import src.slam.backends  # noqa: F401 -- triggers backend registration

# MockMuJoCoBridge was removed from this file -- the canonical version
# lives in tests/conftest.py and is auto-discovered as the
# mock_mujoco_bridge fixture.


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def mock_intrinsics() -> CameraIntrinsics:
    """Return CameraIntrinsics matching MuJoCo's 45-deg FOV at 320x240."""
    return CameraIntrinsics(
        fx=386.0, fy=386.0, cx=160.0, cy=120.0, width=320, height=240
    )


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestExploreModeParsing:
    """Test CLI argument parsing for explore mode."""

    def test_explore_mode_parse_args(self) -> None:
        """parse_args accepts --control explore and --explore-max-steps."""
        from src.main import parse_args

        original_argv = sys.argv
        try:
            sys.argv = ["main", "--control", "explore", "--explore-max-steps", "100"]
            args = parse_args()
            assert args.control == "explore"
            assert args.explore_max_steps == 100
        finally:
            sys.argv = original_argv

    def test_explore_rescan_distance_arg(self) -> None:
        """parse_args accepts --explore-rescan-distance."""
        from src.main import parse_args

        original_argv = sys.argv
        try:
            sys.argv = [
                "main", "--control", "explore",
                "--explore-rescan-distance", "3.5",
            ]
            args = parse_args()
            assert args.explore_rescan_distance == 3.5
        finally:
            sys.argv = original_argv


class TestExplorationLoopIntegration:
    """Integration tests running ExplorationLoop with mock bridge + real SLAM/OctoMap."""

    def test_uncertainty_failure_ends_loop_before_frontier_warmup(self, mock_mujoco_bridge, mock_intrinsics) -> None:
        """A missing certificate must not be reported as a successful warmup."""
        slam = SLAMRegistry.create("icp", intrinsics=mock_intrinsics)
        octomap = OctoMapBuilder(resolution=0.1)

        config = ExplorationConfig(
            max_steps=50,
            log_interval_steps=10,
            rescan_distance_m=0.5,
            rescan_voxel_delta=20,
            stuck_timeout_s=100,  # disable stuck detection
        )

        loop = ExplorationLoop(
            bridge=mock_mujoco_bridge,
            slam=slam,
            octomap=octomap,
            config=config,
        )

        # Even a nominally successful planner cannot authorize uncertain motion.
        def fake_plan(start, goal, grid):
            return [start, goal]

        with patch.object(loop._path_planner, "plan", side_effect=fake_plan):
            result = loop.run()

        assert isinstance(result, ExplorationResult)
        assert result.terminated_reason == "navigation_failed"
        assert result.total_steps == 1 and mock_mujoco_bridge.step_count == 0
        assert loop.measurement_state['navigation']['reason'] == 'pose_uncertainty_unavailable'
        assert not mock_mujoco_bridge._linear_vel.any() and mock_mujoco_bridge._angular_vel == 0.

    def test_uncertified_icp_cloud_does_not_populate_navigation_map(self, mock_mujoco_bridge, mock_intrinsics) -> None:
        """Raw diagnostic observations cannot bypass the metric consumer gate."""
        slam = SLAMRegistry.create("icp", intrinsics=mock_intrinsics)
        octomap = OctoMapBuilder(resolution=0.1)

        config = ExplorationConfig(
            max_steps=100,
            log_interval_steps=20,
            rescan_distance_m=0.5,
            rescan_voxel_delta=20,
            stuck_timeout_s=200,  # disable stuck detection
        )

        loop = ExplorationLoop(
            bridge=mock_mujoco_bridge,
            slam=slam,
            octomap=octomap,
            config=config,
        )

        loop.run()

        assert octomap.num_occupied == 0
        assert len(slam.get_global_cloud()[0]) > 0
        assert not loop._robot_positions and not loop._observed_floor_cells
        assert loop._floor_filter.plane is None
        assert loop.measurement_state['navigation']['reason'] == 'pose_uncertainty_unavailable'

    def test_exploration_result_has_valid_fields(self, mock_mujoco_bridge, mock_intrinsics) -> None:
        """ExplorationResult has all required fields populated."""
        slam = SLAMRegistry.create("icp", intrinsics=mock_intrinsics)
        octomap = OctoMapBuilder(resolution=0.1)

        config = ExplorationConfig(
            max_steps=30,
            log_interval_steps=10,
            rescan_distance_m=0.5,
            rescan_voxel_delta=20,
            stuck_timeout_s=100,
        )

        loop = ExplorationLoop(
            bridge=mock_mujoco_bridge,
            slam=slam,
            octomap=octomap,
            config=config,
        )

        result = loop.run()

        assert result.total_steps > 0
        assert isinstance(result.final_coverage_pct, float)
        assert isinstance(result.final_bbox_coverage_pct, float)
        assert isinstance(result.final_frontier_count, int)
        assert result.terminated_reason == 'navigation_failed'
        assert isinstance(result.history, list)


class TestRunExploreModeFunction:
    """Smoke tests for the run_explore_mode function."""

    def test_run_explore_mode_exists(self) -> None:
        """run_explore_mode is importable and callable."""
        from src.main import run_explore_mode

        assert callable(run_explore_mode)
