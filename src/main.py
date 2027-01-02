#!/usr/bin/env python3
# Suppress NNPACK C++ warnings before any imports
import os as _os
_os.environ["NNPACK_DISABLE"] = "1"
_os.environ["TORCH_CPP_LOG_LEVEL"] = "ERROR"

import src._thread_config  # noqa: F401 -- sets OMP/MKL/torch threads before any torch import (D-14)

"""Main entry point: MuJoCo bridge -> SLAM -> OctoMap -> Rerun visualization.

Wires all Phase 1 modules into a single run loop:
  1. MuJoCoBridge produces SensorFrames each step (Go2 in MuJoCo)
  2. SLAMPipeline estimates poses via ICP odometry
  3. OctoMapBuilder accumulates occupancy grid
  4. GroundTruthCollector records GT for drift comparison
  5. RerunVisualizer streams everything to the Rerun viewer
  6. At shutdown, compute_drift_metrics prints ATE/RPE

Control modes:
  --control teleop    : WASD keyboard control (default, requires pynput)
  --control waypoint  : Scripted waypoint following
  --control random    : Random exploration
  --control explore   : Autonomous frontier-based exploration
  --control multi     : Two-robot coordinated exploration with map merging
"""

import argparse
import logging
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np
try:
    import rerun as rr
except ImportError:  # pragma: no cover - optional visualization dependency
    rr = None
# Phase 6 DET-METRICS-03: uvicorn is imported lazily inside ``run_web_mode``
# so ``src.main`` can be imported (and ``--labeled-eval-set`` can raise its
# NotImplementedError) in environments that lack the web-server deps.

from src.bridge.cloud_config import CLOUD_CONFIGS, get_active_config, set_active_config
from src.bridge.env_config import MuJoCoEnvConfig
from src.bridge.multi_bridge import MultiRobotBridge
from src.bridge.multi_robot_config import MultiRobotConfig
from src.bridge.platforms import create_platform
from src.bridge.sensor_types import CameraIntrinsics, SensorFrame
from src.bridge.sim_bridge import MuJoCoBridge
from src.control.random_walk import RandomWalkController
from src.control.waypoint_runner import WaypointRunner
from src.bridge.scene_library import SCENES
from src.coordination.spawn import generate_robot_ids, generate_spawn_positions
from src.exploration.config import ExplorationConfig
from src.exploration.exploration_loop import ExplorationLoop
from src.slam.registry import SLAMRegistry

logger = logging.getLogger(__name__)


class _RobotInstanceProxy:
    """Lazy module-level seam for tests without importing heavy robot deps."""

    @staticmethod
    def create(*args, **kwargs):
        from src.coordination.robot_instance import RobotInstance as _RobotInstance

        return _RobotInstance.create(*args, **kwargs)


RobotInstance = _RobotInstanceProxy


def Coordinator(*args, **kwargs):
    """Lazy module-level seam for coordinator construction."""
    from src.coordination.coordinator import Coordinator as _Coordinator

    return _Coordinator(*args, **kwargs)


def create_app(*args, **kwargs):
    """Lazy module-level seam for FastAPI app creation."""
    from backend.web.server import create_app as _create_app

    return _create_app(*args, **kwargs)


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description="Single-robot SLAM in MuJoCo")
    subparsers = parser.add_subparsers(dest="command")
    eval_parser = subparsers.add_parser(
        "eval-locomotion",
        help="Run offline locomotion controller/scenario/seed evaluations",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    eval_parser.add_argument(
        "--controller",
        action="append",
        default=None,
        help="Controller id to evaluate; repeat for a matrix (default: analytical_trot)",
    )
    eval_parser.add_argument(
        "--scenario",
        action="append",
        default=None,
        help="Scenario id to evaluate; repeat for a matrix (default: flat_ground)",
    )
    eval_parser.add_argument(
        "--seed",
        action="append",
        type=int,
        default=None,
        help="Seed to evaluate; repeat for a matrix (default: 101, 202)",
    )
    eval_parser.add_argument(
        "--matrix-config",
        default=None,
        metavar="PATH",
        help="Optional JSON matrix config; repeated CLI flags override matrix dimensions",
    )
    eval_parser.add_argument(
        "--from-run-dir",
        default=None,
        metavar="PATH",
        help="Regenerate summary.json and comparison.md from a saved run directory",
    )
    eval_parser.add_argument(
        "--output-root",
        default="outputs/locomotion-evals",
        metavar="PATH",
        help="Directory for timestamped evaluation artifacts (default: outputs/locomotion-evals)",
    )
    eval_parser.add_argument("--max-episode-steps", type=int, default=None)
    eval_parser.add_argument("--sim-steps-per-frame", type=int, default=None)
    eval_parser.add_argument("--heightfield-size", type=int, default=None)
    eval_parser.add_argument(
        "--action-mode",
        default=None,
        help=(
            "Action mode for evaluation. velocity_command is the evaluator-runnable mode; "
            "joint_position and residual_baseline are env-supported seams that fail fast "
            "in eval-locomotion until explicit action sources exist."
        ),
    )
    eval_parser.add_argument("--max-matrix-runs", type=int, default=1000)
    eval_parser.add_argument(
        "--allow-locomotion-failures",
        action="store_true",
        help="Write artifacts but exit zero when evaluated locomotion failures occur",
    )
    eval_parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print per-run progress and metric snippets",
    )
    parser.add_argument(
        "--control",
        choices=["teleop", "waypoint", "random", "explore", "multi", "web"],
        default="web",
        help="Control mode (default: web)",
    )
    parser.add_argument(
        "--max-steps",
        type=int,
        default=1000,
        help="Maximum simulation steps (default: 1000)",
    )
    parser.add_argument(
        "--octomap-resolution",
        type=float,
        default=0.1,
        help="OctoMap voxel resolution in meters (default: 0.1)",
    )
    parser.add_argument(
        "--octomap-interval",
        type=int,
        default=5,
        help="Insert into OctoMap every N frames (default: 5)",
    )
    parser.add_argument(
        "--no-viz",
        action="store_true",
        help="Disable Rerun visualization",
    )
    parser.add_argument(
        "--explore-max-steps",
        type=int,
        default=10000,
        help="Max steps for explore mode (default: 10000)",
    )
    parser.add_argument(
        "--explore-rescan-distance",
        type=float,
        default=2.0,
        help="Frontier rescan distance in meters (default: 2.0)",
    )
    parser.add_argument(
        "--multi-max-steps",
        type=int,
        default=0,
        help="Max steps for multi-robot mode (0 = unlimited, stop with Ctrl+C)",
    )
    parser.add_argument(
        "--multi-boot-steps",
        type=int,
        default=200,
        help="Boot phase steps for multi-robot mode (default: 200)",
    )
    parser.add_argument(
        "--scene",
        choices=list(SCENES),
        default="flat",
        help="Scene type for multi-robot mode (default: flat)",
    )
    parser.add_argument(
        "--static",
        action="store_true",
        help="Keep robots stationary (SLAM still runs, robots don't walk)",
    )
    web_startup = parser.add_mutually_exclusive_group()
    web_startup.add_argument(
        "--pick-spawn", action="store_true",
        help="Choose a scene from the library and robot positions before starting web simulation",
    )
    web_startup.add_argument(
        "--auto-start", action="store_true",
        help="Start the web simulation immediately, bypassing pipeline setup",
    )
    parser.add_argument(
        "--detector",
        default=None,
        help="Detector backend for web mode (e.g. yolov11 or boxer)",
    )
    parser.add_argument(
        "--num-robots",
        type=int,
        default=2,
        help="Number of robots (default: 2)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Web server port (default: 8000)",
    )
    parser.add_argument(
        "--platform",
        choices=["go2", "agibot_x2"],
        default="go2",
        help="Robot platform (default: go2)",
    )
    parser.add_argument(
        "--x2-model-dir",
        default="models/agibot_x2",
        help="AGIBOT X2 model directory (default: models/agibot_x2)",
    )
    parser.add_argument(
        "--x2-controller",
        default=None,
        help="AGIBOT X2 controller path (default: None)",
    )
    parser.add_argument(
        "--labeled-eval-set",
        dest="labeled_eval_set",
        default=None,
        metavar="PATH",
        help="(RESERVED -- future milestone) Path to a committed labeled "
             "evaluation set. Passing this flag currently raises "
             "NotImplementedError per DET-METRICS-03 / CONTEXT D-10.",
    )
    return parser.parse_args()


def _defaulted_eval_sequence(value, default):
    """Return an explicitly repeated CLI sequence or the default tuple."""

    return tuple(default if value is None else value)


def _eval_artifact_paths(run_dir: Path) -> dict[str, Path]:
    return {
        "manifest": run_dir / "manifest.json",
        "steps": run_dir / "steps.jsonl",
        "episodes": run_dir / "episodes.csv",
        "summary": run_dir / "summary.json",
        "comparison": run_dir / "comparison.md",
    }


def run_eval_locomotion_mode(args: argparse.Namespace) -> int:
    """Run the dedicated locomotion evaluation CLI branch with lazy imports."""

    from src.locomotion.evaluation import (
        EvaluationMatrix,
        EvaluationRunConfig,
        load_matrix_config,
        regenerate_comparison,
        run_evaluation_matrix,
    )

    if getattr(args, "from_run_dir", None):
        run_dir = Path(args.from_run_dir)
        regenerate_comparison(run_dir)
        print(f"summary: {run_dir / 'summary.json'}")
        print(f"comparison: {run_dir / 'comparison.md'}")
        return 0

    if getattr(args, "matrix_config", None):
        matrix = load_matrix_config(Path(args.matrix_config))
    else:
        matrix = EvaluationMatrix()

    matrix = EvaluationMatrix(
        controllers=_defaulted_eval_sequence(args.controller, matrix.controllers),
        scenarios=_defaulted_eval_sequence(args.scenario, matrix.scenarios),
        seeds=_defaulted_eval_sequence(args.seed, matrix.seeds),
        action_mode=matrix.action_mode if args.action_mode is None else args.action_mode,
        max_episode_steps=matrix.max_episode_steps if args.max_episode_steps is None else args.max_episode_steps,
        sim_steps_per_frame=matrix.sim_steps_per_frame if args.sim_steps_per_frame is None else args.sim_steps_per_frame,
        heightfield_size=matrix.heightfield_size if args.heightfield_size is None else args.heightfield_size,
    )
    config = EvaluationRunConfig(
        output_root=Path(args.output_root),
        max_matrix_runs=args.max_matrix_runs,
        fail_on_locomotion_failure=not args.allow_locomotion_failures,
        verbose=args.verbose,
        invocation_args=tuple(sys.argv[1:]),
    )
    result = run_evaluation_matrix(matrix, config=config)
    paths = _eval_artifact_paths(result.run_dir)
    print(f"run_dir: {result.run_dir}")
    print(f"summary: {paths['summary']}")
    print(f"comparison: {paths['comparison']}")
    if args.verbose:
        for row in result.episode_rows:
            status = "ok" if row.get("success") else "failed"
            print(
                "run {run_id}: {controller_id}/{scenario_id}/seed={seed} {status}".format(
                    status=status,
                    **row,
                )
            )
    comparison_path = paths["comparison"]
    if comparison_path.exists():
        print(comparison_path.read_text(encoding="utf-8"))
    return result.exit_code


def _platform_config_from_args(args: argparse.Namespace) -> dict:
    """Build platform-specific configuration from parsed CLI args."""
    if getattr(args, "platform", "go2") != "agibot_x2":
        return {}

    config = {"model_dir": getattr(args, "x2_model_dir", "models/agibot_x2")}
    if getattr(args, "x2_controller", None):
        config["controller_path"] = args.x2_controller
    return config


def create_controller(mode: str) -> WaypointRunner | RandomWalkController:
    """Create the appropriate controller for the given mode.

    Args:
        mode: One of 'teleop', 'waypoint', 'random'.

    Returns:
        A controller instance with a ``get_velocity(...)`` method.
    """
    if mode == "teleop":
        from src.control.teleop import TeleopController

        return TeleopController()
    elif mode == "waypoint":
        return WaypointRunner(
            waypoints=[
                np.array([5.0, 0.0, 0.0]),
                np.array([5.0, 5.0, 0.0]),
                np.array([0.0, 5.0, 0.0]),
                np.array([0.0, 0.0, 0.0]),
            ]
        )
    elif mode == "random":
        return RandomWalkController(seed=42)
    else:
        raise ValueError(f"Unknown control mode: {mode}")


def run_explore_mode(args: argparse.Namespace) -> None:
    """Run autonomous frontier-based exploration."""
    from src.slam.octomap_builder import OctoMapBuilder

    config = MuJoCoEnvConfig()
    bridge = MuJoCoBridge(config)

    # Camera intrinsics (same as main())
    w, h = config.resolution
    intrinsics = CameraIntrinsics.from_fov(w, h)

    slam = SLAMRegistry.create("icp", intrinsics=intrinsics)
    octomap = OctoMapBuilder(resolution=args.octomap_resolution)

    explore_config = ExplorationConfig(
        max_steps=args.explore_max_steps,
        rescan_distance_m=args.explore_rescan_distance,
        voxel_resolution=args.octomap_resolution,
    )

    loop = ExplorationLoop(bridge=bridge, slam=slam, octomap=octomap, config=explore_config)

    print("Starting autonomous exploration...")
    logger.info("Max steps: %d", explore_config.max_steps)
    logger.info("Rescan distance: %.1fm", explore_config.rescan_distance_m)
    logger.info("Voxel resolution: %.2fm", explore_config.voxel_resolution)
    logger.info("Press Ctrl+C to stop")

    try:
        result = loop.run()
    except KeyboardInterrupt:
        logger.info("Exploration interrupted by user.")
        result = None

    # Log results
    if result is not None:
        logger.info("=== Exploration Complete ===")
        logger.info("Terminated: %s", result.terminated_reason)
        logger.info("Total steps: %d", result.total_steps)
        logger.info("Coverage (frontier exhaustion): %.1f%%", result.final_coverage_pct)
        logger.info("Coverage (bounding box): %.1f%%", result.final_bbox_coverage_pct)
        logger.info("Remaining frontiers: %d", result.final_frontier_count)

    explore_cloud, _ = slam.get_global_cloud()
    logger.info(
        "Final stats: %d frames, %d cloud points, %d occupied voxels",
        slam.num_frames_processed,
        len(explore_cloud),
        octomap.num_occupied,
    )

    bridge.stop()
    print("Done.")


def run_multi_mode(args: argparse.Namespace) -> None:
    """Run two-robot coordinated exploration with map merging."""
    from src.viz.multi_robot_viz import MultiRobotVisualizer

    scene = args.scene
    n_robots = args.num_robots
    robot_ids = generate_robot_ids(n_robots)
    platform_name = getattr(args, "platform", "go2")
    platform_config = _platform_config_from_args(args)
    platform_probe = create_platform(platform_name, **platform_config)
    spawn_positions = generate_spawn_positions(
        robot_ids,
        scene,
        spawn_height=platform_probe.metadata.spawn_height,
    )

    config = MultiRobotConfig(
        robot_ids=robot_ids,
        spawn_positions=spawn_positions,
        boot_phase_steps=args.multi_boot_steps,
        scene=scene,
        platform=platform_name,
        platform_config=platform_config,
    )
    bridge = MultiRobotBridge(config)

    # Camera intrinsics (same as single-robot mode)
    w, h = config.resolution
    intrinsics = CameraIntrinsics.from_fov(w, h)

    explore_config = ExplorationConfig(
        max_steps=args.multi_max_steps,
        rescan_distance_m=args.explore_rescan_distance,
        voxel_resolution=args.octomap_resolution,
    )

    robots = {}
    for rid in config.robot_ids:
        robots[rid] = RobotInstance.create(
            robot_id=rid,
            bridge=bridge,
            intrinsics=intrinsics,
            config=explore_config,
            spawn_position=config.spawn_positions[rid],
        )

    viz = MultiRobotVisualizer(app_name="multi_robot_viz")
    coordinator = Coordinator(bridge=bridge, robots=robots, config=config, viz=viz)
    if args.static:
        coordinator.set_freeze_motion(True)

    print("Starting multi-robot exploration...")
    logger.info("Robots: %s", config.robot_ids)
    logger.info("Spawn positions: %s", config.spawn_positions)
    logger.info("Boot phase: %d steps", config.boot_phase_steps)
    logger.info("Max steps: %d", args.multi_max_steps)
    logger.info("Press Ctrl+C to stop")

    try:
        result = coordinator.run(max_steps=args.multi_max_steps)
    except KeyboardInterrupt:
        logger.info("Multi-robot exploration interrupted.")
        result = None

    if result is not None:
        logger.info("=== Multi-Robot Exploration Complete ===")
        logger.info("Terminated: %s", result.terminated_reason)
        logger.info("Total steps: %d", result.total_steps)
        logger.info("Merge count: %d", result.merge_count)
        logger.info("Merged voxels: %d", result.merged_voxel_count)
        for rid, count in result.per_robot_voxels.items():
            logger.info("  %s: %d voxels", rid, count)

    # Keep MuJoCo viewer open until user closes it
    viewer_handle = getattr(bridge, '_viewer_handle', None)
    if viewer_handle is not None:
        logger.info("Exploration complete. Close the MuJoCo viewer window to exit.")
        try:
            while viewer_handle.is_running():
                viewer_handle.sync()
                time.sleep(0.03)  # ~30fps
        except Exception:
            pass  # viewer may already be closed

    bridge.stop()

    # Clean shutdown of Rerun to avoid gRPC segfault on exit
    if rr is not None:
        rr.disconnect()
    time.sleep(0.5)
    print("Done.")


def run_web_mode(args: argparse.Namespace) -> None:
    """Run the Argus web interface: FastAPI + MuJoCo simulation together.

    Starts the multi-robot simulation in a background thread and serves
    the React frontend via FastAPI.
    """
    from src.slam.backends import register_builtin_backends
    from src.coordination.merge_registry import MergeRegistry
    import src.coordination.merge_strategies  # noqa: F401

    register_builtin_backends()

    # Phase 6 DET-METRICS-03: lazy-imported so ``src.main`` stays importable
    # (and ``--labeled-eval-set`` can raise its NotImplementedError) in
    # environments that lack uvicorn.
    import uvicorn

    pick_spawn = getattr(args, "pick_spawn", False)
    configure_pipeline = not pick_spawn and not getattr(args, "auto_start", True)
    scene = args.scene
    n_robots = args.num_robots
    robot_ids = generate_robot_ids(n_robots)
    platform_name = getattr(args, "platform", "go2")
    platform_config = _platform_config_from_args(args)
    platform_probe = create_platform(platform_name, **platform_config)
    if configure_pipeline:
        from src.bridge.scene_library import default_positions
        spawn_positions = default_positions(scene, robot_ids, platform_probe.metadata.spawn_height,
                                            platform_probe.metadata.footprint_radius)
    else:
        spawn_positions = generate_spawn_positions(
            robot_ids, scene, spawn_height=platform_probe.metadata.spawn_height,
        )

    config_kwargs = {
        "robot_ids": robot_ids,
        "spawn_positions": spawn_positions,
        "boot_phase_steps": args.multi_boot_steps,
        "scene": scene,
        "platform": platform_name,
        "platform_config": platform_config,
    }
    config = MultiRobotConfig(**config_kwargs)
    bridge = None

    # Camera intrinsics
    w, h = config.resolution
    intrinsics = CameraIntrinsics.from_fov(w, h)

    explore_config = ExplorationConfig(
        max_steps=args.multi_max_steps,
        rescan_distance_m=args.explore_rescan_distance,
        voxel_resolution=args.octomap_resolution,
    )

    robots = {}
    coordinator = None
    new_simulation_requested = threading.Event()
    if not configure_pipeline:
        bridge = MultiRobotBridge(config)
        for rid in config.robot_ids:
            robots[rid] = RobotInstance.create(
                robot_id=rid, bridge=bridge, intrinsics=intrinsics,
                config=explore_config, spawn_position=config.spawn_positions[rid],
            )
        coordinator = Coordinator(bridge=bridge, robots=robots, config=config)

    def _handle_command(command):
        if coordinator is not None and not new_simulation_requested.is_set():
            coordinator.handle_command(command)

    def _reset_slam():
        """Reset SLAM and OctoMap for all robots when cloud config changes."""
        if coordinator is None or new_simulation_requested.is_set():
            return
        for rid, robot in robots.items():
            robot.slam.reset()
            robot.octomap.reset()
        coordinator.reset_merger()
        logger.info("[cloud config] SLAM and OctoMap reset for all robots")

    from src.mcp.server import configure as configure_mcp, mcp_endpoint

    configure_mcp(coordinator, list(config.robot_ids))

    platform_metadata = {
        rid: platform_probe.metadata.to_wire()
        for rid in config.robot_ids
    }

    app, streaming_viz = create_app(
        list(config.robot_ids),
        command_cb=_handle_command,
        platform_metadata=platform_metadata,
        slam_reset_cb=_reset_slam,
        mcp_endpoint=mcp_endpoint,
        cloud_config_fns={
            "get": get_active_config,
            "set": set_active_config,
            "configs": lambda: CLOUD_CONFIGS,
        },
    )
    if coordinator is not None:
        coordinator.set_viz(streaming_viz)
    from backend.web.spawn_routes import SimulationSetup, StartupSpawnSelection, set_simulation_status

    app.state.restart_spawn = StartupSpawnSelection(
        scene, dict(config.spawn_positions), platform_probe.metadata.footprint_radius,
    )
    startup_spawn = None
    startup_cancelled = threading.Event()

    def _request_new_simulation():
        new_simulation_requested.set()
        pool = getattr(app.state, 'detector_pool', None)
        if pool is not None:
            pool.set_app_state(None)
            pool.set_streaming_viz(None)
        if coordinator is not None:
            coordinator.request_stop()

    app.state.new_simulation_callback = _request_new_simulation
    app.state.active_scene = scene
    set_simulation_status(app, 'loading', 'Preparing simulation', dict(config.spawn_positions))
    def _simulation_ready():
        set_simulation_status(app, 'ready', 'Simulation ready')

    if coordinator is not None:
        coordinator.on_simulation_ready = _simulation_ready
    if pick_spawn or configure_pipeline:
        phase = 'configuring' if configure_pipeline else 'selecting'
        message = 'Configure your pipeline before starting MuJoCo' if configure_pipeline else 'Choose starting positions'
        set_simulation_status(app, phase, message)
        startup_spawn = StartupSpawnSelection(
            scene, dict(config.spawn_positions), platform_probe.metadata.footprint_radius,
            requires_pipeline=configure_pipeline, freeze_motion=args.static,
        )
        if configure_pipeline:
            startup_spawn.simulation = SimulationSetup(
                robot_count=n_robots, platform=platform_name,
                x2_model_dir=getattr(args, 'x2_model_dir', 'models/agibot_x2'),
                x2_controller=getattr(args, 'x2_controller', None),
                boot_phase_steps=args.multi_boot_steps, max_steps=args.multi_max_steps,
                voxel_resolution=args.octomap_resolution, rescan_distance=args.explore_rescan_distance,
            )
        app.state.startup_spawn = startup_spawn
    if getattr(args, "detector", None):
        app.state.active_detector_backend = args.detector
    if args.static and coordinator is not None:
        coordinator.set_freeze_motion(True)
    logger.info("MCP endpoint available at http://localhost:%d/mcp", args.port)

    # Build React frontend
    frontend_dir = Path(__file__).parent.parent / "frontend"
    if (frontend_dir / "package.json").exists():
        from src.bridge.scene_assets import ensure_colored_scene

        ensure_colored_scene(
            frontend_dir / "public" / "scene.glb",
            frontend_dir.parent / "data" / "scenes" / "scene_office1.xml",
            frontend_dir / "public" / "scene_colored.glb",
        )
        logger.info("Building React frontend...")
        try:
            subprocess.run(
                [shutil.which("npm") or "npm", "run", "build"],
                cwd=str(frontend_dir),
                check=True,
                capture_output=True,
                timeout=120,
            )
            logger.info("Frontend build complete.")
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            logger.warning("Frontend build failed (%s). Serving pre-built files if available.", e)

    def _initialize_detector_pool(
        pending_detector=None, pending_det_params=None,
        active_lifter_name=None, pending_lifter_params=None,
        tracker_name="none", tracker_params=None,
        required=False,
    ):
        pending_det_params = pending_det_params or {}
        pending_lifter_params = pending_lifter_params or {}
        detector_pool = None
        try:
            # Side-effect imports force registry population before create()
            from src.perception.registry import (  # noqa: F401
                Detection3DRegistry,
                DetectorRegistry,
            )
            import src.perception.backends  # noqa: F401  — register yolov11 + family
            import src.perception.lifters   # noqa: F401  — register median_depth
            from src.perception.worker_pool import DetectorWorkerPool

            backend_name = pending_detector or DetectorRegistry.get_default()
            # Phase 4 D-09: lifter is no longer restart-driven. Prefer
            # the currently active lifter (set by /lifter-hotswap or
            # initial boot default); fall back to the registry default
            # on first boot when app.state.active_lifter is still None.
            lifter_name = active_lifter_name or Detection3DRegistry.get_default()
            # One CameraIntrinsics instance per robot (all share the same config today;
            # Phase 8 stretch may diverge per-robot).
            intrinsics_per_robot = {rid: intrinsics for rid in robots}
            detector_pool = DetectorWorkerPool(
                robot_ids=list(robots.keys()),
                backend_name=backend_name,
                backend_params=pending_det_params,
                lifter_name=lifter_name,
                intrinsics_per_robot=intrinsics_per_robot,
                tracker_name=tracker_name,
                tracker_params=tracker_params,
                lifter_params=pending_lifter_params,
            )

            # Synchronous warmup BEFORE emitting detector_restart_complete (D-03).
            # Pitfall 6: warmup frame resolution must match real inference resolution.
            dummy_frames: dict[str, SensorFrame] = {}
            for rid in robots:
                cached = None
                if hasattr(bridge, "get_last_frame"):
                    try:
                        cached = bridge.get_last_frame(rid)
                    except Exception:
                        cached = None
                if cached is None:
                    cached = SensorFrame(
                        rgb=np.zeros((h, w, 3), dtype=np.uint8),
                        depth=np.zeros((h, w), dtype=np.float32),
                        ground_truth_pose=np.eye(4),
                        sim_time=0.0,
                    )
                dummy_frames[rid] = cached
            detector_pool.warmup_all(dummy_frames)
            detector_pool.start()
            # Phase 5 D-03 — wire streaming_viz so pool.on_backend_crash
            # can append crash_fallback messages to the WS queue.
            if streaming_viz is not None:
                detector_pool.set_streaming_viz(streaming_viz)
                # Phase 8 DET-STRETCH-02/03: reverse ref so
                # _update_stats can call pool.latest() for fusion.
                streaming_viz.set_detector_pool(detector_pool)
            # Phase 7 DET-PIPELINE-05 D-12 — wire app.state so
            # pool.on_backend_crash can update
            # last_applied_pipeline_config.detector_name after a
            # crash fallback (Pitfall 3 stale-baseline mitigation).
            detector_pool.set_app_state(app.state)
            coordinator._detector_pool = detector_pool
            # Plan 04-05 (Open Question #4): expose the pool via
            # app.state so POST /api/detectors/lifter-hotswap can
            # reach it via request.app.state.detector_pool.
            app.state.detector_pool = detector_pool
            app.state.active_detector_backend = backend_name
            app.state.pending_detector_backend = None
            # pending_detector_params intentionally retained — coordinator may
            # consume live-tunable values per-frame.
            # Phase 4 D-09: lifter selection is hot-swap driven
            # (POST /api/detectors/lifter-hotswap). The restart block
            # only refreshes active_lifter from the value the pool was
            # built with so /active-lifter stays consistent across
            # a spawn/detector restart. No pending_lifter consumption —
            # that field is removed.
            app.state.active_lifter = lifter_name
            # pending_lifter_params intentionally retained — same live-tunable
            # path as pending_detector_params (per-frame consumable).
        except Exception as exc:
            # T-02-24 mitigation: pool construction failure must not crash restart.
            logger.exception("Detector pool rebuild failed: %s", exc)
            coordinator._detector_pool = None
            # Plan 04-05 (T-04-23 mitigation): keep app.state in sync
            # with coordinator — /lifter-hotswap returns 503 while the
            # pool is absent.
            app.state.detector_pool = None
            if detector_pool is not None:
                detector_pool.shutdown()
            if required:
                raise RuntimeError(f"Could not initialize the selected perception pipeline: {exc}") from exc

    max_steps = args.multi_max_steps
    _restart_lock = threading.Lock()

    def _create_merger(name, params, instances):
        kwargs = dict(params)
        if name != "icp_union":
            kwargs["spawn_transforms"] = {rid: robot.spawn_transform for rid, robot in instances.items()}
        return MergeRegistry.create(name=name, **kwargs)

    # Start simulation in background thread with restart support
    def _run_simulation_loop():
        nonlocal bridge, robots, coordinator, streaming_viz, platform_probe, max_steps

        pipeline_config = None
        if startup_spawn is not None:
            logger.info("Waiting for spawn selection in the browser")
            while not startup_spawn.ready.wait(timeout=0.2):
                if startup_cancelled.is_set():
                    return
            if startup_cancelled.is_set():
                return
            config.scene = startup_spawn.scene
            config.spawn_positions = dict(startup_spawn.positions)
            app.state.restart_spawn = StartupSpawnSelection(
                startup_spawn.scene, dict(startup_spawn.positions), startup_spawn.footprint_radius,
                simulation=startup_spawn.simulation,
            )
            pipeline_config = startup_spawn.pipeline_config
            if pipeline_config is None:
                for rid, position in startup_spawn.positions.items():
                    robots[rid].spawn_transform[:3, 3] = position
                coordinator.reset_merger()
            else:
                # The startup editor owns fleet selection. Build only the confirmed fleet.
                simulation = startup_spawn.simulation
                if simulation is not None:
                    config.robot_ids = tuple(startup_spawn.positions)
                    config.platform = simulation.platform
                    config.platform_config = simulation.platform_config()
                    config.boot_phase_steps = simulation.boot_phase_steps
                    max_steps = simulation.max_steps
                    explore_config.max_steps = max_steps
                    explore_config.voxel_resolution = simulation.voxel_resolution
                    explore_config.rescan_distance_m = simulation.rescan_distance
                    platform_probe = create_platform(config.platform, **config.platform_config)
                if coordinator is not None:
                    coordinator.close()
                    coordinator = None
                bridge = MultiRobotBridge(config)
                robots = {}
                for rid in config.robot_ids:
                    robots[rid] = RobotInstance.create(
                        robot_id=rid, bridge=bridge, intrinsics=intrinsics,
                        config=explore_config, spawn_position=config.spawn_positions[rid],
                        backend_name=pipeline_config.backend_name,
                        backend_kwargs=pipeline_config.backend_params,
                    )
                merger = _create_merger(pipeline_config.merger_name, pipeline_config.merger_params, robots)
                coordinator = Coordinator(bridge=bridge, robots=robots, config=config, merger=merger)
                coordinator.set_viz(streaming_viz)
                coordinator.on_simulation_ready = _simulation_ready
                configure_mcp(coordinator, list(config.robot_ids))
                app.state.active_slam_backend = pipeline_config.backend_name
                app.state.active_merge_strategy = pipeline_config.merger_name
            coordinator.set_freeze_motion(startup_spawn.freeze_motion)
            logger.info("Selected spawn positions: %s", config.spawn_positions)

        set_simulation_status(app, 'loading', 'Loading perception models', dict(config.spawn_positions))
        if pipeline_config is None:
            _initialize_detector_pool(
                pending_detector=getattr(args, "detector", None),
                active_lifter_name=getattr(app.state, "active_lifter", None),
            )
        else:
            _initialize_detector_pool(
                pipeline_config.detector_name, pipeline_config.detector_params,
                pipeline_config.lifter_name, pipeline_config.lifter_params,
                pipeline_config.tracker_name, pipeline_config.tracker_params,
                required=startup_spawn.requires_perception,
            )
            app.state.last_applied_pipeline_config = pipeline_config
            app.state.last_applied_topology_digest = startup_spawn.pipeline_topology
        streaming_viz.start_run_clock()
        while True:
            try:
                set_simulation_status(app, 'loading', 'Starting MuJoCo and preparing cameras')
                result = coordinator.run(max_steps=max_steps)
                if not coordinator.restart_requested and not new_simulation_requested.is_set():
                    set_simulation_status(app, 'stopped', 'Simulation stopped')
                logger.info(
                    "Simulation complete: %s, %d steps, %d merges",
                    result.terminated_reason, result.total_steps, result.merge_count,
                )
            except Exception as e:
                if new_simulation_requested.is_set():
                    break
                if startup_spawn is not None and startup_spawn.requires_pipeline and app.state.simulation_status['phase'] == 'loading':
                    # The first bridge startup did not complete; allow correction in the editor.
                    raise
                set_simulation_status(app, 'error', f'Simulation failed: {e}')
                logger.warning("Simulation error: %s", e, exc_info=True)

            # Check if restart was requested
            if new_simulation_requested.is_set() or not coordinator.restart_requested:
                break

            logger.info("=== RESTARTING SIMULATION ===")

            with _restart_lock:
                coordinator._restarting = True
                new_positions = coordinator.restart_positions
                config.scene = getattr(app.state, 'pending_scene', None) or config.scene
                app.state.pending_scene = None

                # Stop old bridge
                try:
                    bridge.stop()
                except Exception:
                    pass  # best-effort cleanup during restart

                # Update config with new or random positions
                if new_positions:
                    config.spawn_positions = {
                        rid: (float(p[0]), float(p[1]), float(p[2]))
                        for rid, p in new_positions.items()
                        if rid in config.robot_ids
                    }
                elif config.scene != "flat":
                    config.spawn_positions = generate_spawn_positions(
                        config.robot_ids,
                        config.scene,
                        spawn_height=platform_probe.metadata.spawn_height,
                    )
                logger.info("Spawn positions: %s", config.spawn_positions)
                set_simulation_status(app, 'loading', 'Rebuilding simulation and perception models', dict(config.spawn_positions))

                # Read pending config: pipeline graph config takes priority over individual selections
                pipeline_config = getattr(app.state, "pending_pipeline_config", None)
                pending_backend = getattr(app.state, "pending_slam_backend", None)
                pending_merger = getattr(app.state, "pending_merge_strategy", None)

                # Pipeline config overrides individual backend/merger selections
                if pipeline_config is not None:
                    pending_backend = pipeline_config.backend_name
                    pending_merger = pipeline_config.merger_name

                # Recreate bridge + robots
                bridge = MultiRobotBridge(config)
                robots = {}
                for rid in config.robot_ids:
                    robots[rid] = RobotInstance.create(
                        robot_id=rid,
                        bridge=bridge,
                        intrinsics=intrinsics,
                        config=explore_config,
                        spawn_position=config.spawn_positions[rid],
                        backend_name=pending_backend,
                        backend_kwargs=pipeline_config.backend_params if pipeline_config is not None else None,
                    )

                # Create merge strategy from pending selection
                merger = None
                if pending_merger:
                    try:
                        merger = _create_merger(
                            pending_merger,
                            pipeline_config.merger_params if pipeline_config is not None else {},
                            robots,
                        )
                    except (ImportError, ValueError) as exc:
                        logger.warning("Failed to create merge strategy '%s': %s", pending_merger, exc)

                coordinator.reset_for_restart(bridge, robots)
                if merger is not None:
                    coordinator._merger = merger
                coordinator._restarting = False

                # Update active backend/merger and clear pending state
                app.state.active_slam_backend = pending_backend or "icp"
                app.state.active_merge_strategy = pending_merger or "icp_union"
                app.state.pending_slam_backend = None
                app.state.pending_merge_strategy = None
                app.state.pending_pipeline_config = None

                # ---- Detector pool rebuild (Phase 2 — DET-MODELS-05 / D-02) ----
                # Read pending detector selection from REST /select (Plan 02-08 surface).
                pending_detector = getattr(app.state, "pending_detector_backend", None)
                pending_det_params = getattr(app.state, "pending_detector_params", {}) or {}
                # Phase 4 D-09 (supersedes Phase 3 D-09): lifter no longer
                # participates in the restart flow — swapping is handled
                # atomically by POST /api/detectors/lifter-hotswap (see
                # backend/web/detector_routes.py). The pool is reconstructed
                # with the CURRENTLY active lifter so a restart (detector
                # swap, spawn change, etc.) preserves the user's lifter pick.
                # ``pending_lifter_params`` is retained for the initial-boot
                # path and for live-tunable param threading (PATCH /lifter-params).
                active_lifter_name = getattr(app.state, "active_lifter", None)
                pending_lifter_params = getattr(app.state, "pending_lifter_params", {}) or {}
                # Phase 7 DET-PIPELINE-05 D-12: pipeline_config takes priority
                # for detector AND lifter (name + params). Mirrors the SLAM /
                # merger pattern above. PipelineConfig fields use getattr for
                # forward-compat with pre-Phase-7 configs that may be in flight.
                if pipeline_config is not None:
                    if getattr(pipeline_config, "detector_name", None) is not None:
                        pending_detector = pipeline_config.detector_name
                    if getattr(pipeline_config, "detector_params", None):
                        pending_det_params = dict(pipeline_config.detector_params)
                    if getattr(pipeline_config, "lifter_name", None) is not None:
                        active_lifter_name = pipeline_config.lifter_name
                    if getattr(pipeline_config, "lifter_params", None):
                        pending_lifter_params = dict(pipeline_config.lifter_params)

                _initialize_detector_pool(
                    pending_detector, pending_det_params,
                    active_lifter_name, pending_lifter_params,
                    pipeline_config.tracker_name if pipeline_config is not None else "none",
                    pipeline_config.tracker_params if pipeline_config is not None else None,
                )

                # Reset streaming viz cloud tracking
                if streaming_viz is not None:
                    streaming_viz.reset_cloud_tracking()

                # Notify frontend that restart is complete
                if streaming_viz is not None:
                    streaming_viz._message_queue.append({
                        "type": "slam_restart_complete",
                        "payload": {},
                    })
                    # Emit detector_restart_complete AFTER warmup_all returns (D-03).
                    # Phase 3 — D-09: payload carries both backend AND lifter; no
                    # separate lifter_restart_complete event (Open Question #3 — single
                    # event reused for the conjoined detector+lifter restart).
                    streaming_viz._message_queue.append({
                        "type": "detector_restart_complete",
                        "payload": {
                            "backend": getattr(app.state, "active_detector_backend", "yolov11"),
                            "lifter": getattr(app.state, "active_lifter", "median_depth"),
                        },
                    })

                # Phase 7 DET-PIPELINE-05 D-12: record the fully-applied
                # config as the hot-apply diff baseline. If this restart was
                # pipeline-driven, capture pipeline_config verbatim; otherwise
                # (spawn-change restart, etc.) leave last_applied untouched so
                # any prior hot-apply state is preserved.
                if pipeline_config is not None:
                    try:
                        app.state.last_applied_pipeline_config = pipeline_config
                    except Exception:  # noqa: BLE001 — diff baseline is best-effort
                        logger.exception(
                            "Failed to update last_applied_pipeline_config"
                        )

            logger.info("Simulation restarted.")

    def _release_run():
        nonlocal coordinator, bridge, robots
        pool = getattr(app.state, 'detector_pool', None)
        if pool is not None:
            pool.set_app_state(None)
            pool.set_streaming_viz(None)
        if coordinator is not None:
            coordinator.close()
        else:
            # Dispose of instances created before a constructor failed.
            for robot in robots.values():
                try:
                    robot.publisher.stop()
                    close = getattr(robot.slam, 'close', None) or getattr(robot.slam, 'shutdown', None)
                    if callable(close):
                        close()
                except Exception:
                    logger.exception('Failed to release partial robot startup')
            if bridge is not None:
                bridge.stop()
        # An inference backend can outlive the coordinator's bounded join.
        # Do not create a new session until the old workers have actually stopped.
        if pool is not None:
            while not pool.shutdown():
                if startup_cancelled.wait(.2):
                    return False
                set_simulation_status(app, 'stopping', 'Waiting for perception workers to finish')
        coordinator, bridge, robots = None, None, {}
        app.state.detector_pool = None
        streaming_viz.set_detector_pool(None)
        configure_mcp(None, [])
        return True

    def _prepare_new_simulation():
        nonlocal startup_spawn, streaming_viz
        if not _release_run():
            return False
        previous = startup_spawn.simulation if startup_spawn is not None else None
        freeze_motion = startup_spawn.freeze_motion if startup_spawn is not None else args.static
        simulation = SimulationSetup(
            robot_count=len(config.robot_ids), platform=config.platform,
            x2_model_dir=config.platform_config.get('model_dir', previous.x2_model_dir if previous else getattr(args, 'x2_model_dir', 'models/agibot_x2')),
            x2_controller=config.platform_config.get('controller_path', previous.x2_controller if previous else getattr(args, 'x2_controller', None)),
            boot_phase_steps=config.boot_phase_steps, max_steps=max_steps,
            voxel_resolution=explore_config.voxel_resolution, rescan_distance=explore_config.rescan_distance_m,
        )
        startup_spawn = StartupSpawnSelection(
            config.scene, dict(config.spawn_positions), platform_probe.metadata.footprint_radius,
            requires_pipeline=True, freeze_motion=freeze_motion, simulation=simulation,
        )
        streaming_viz = streaming_viz.new_session()
        app.state.streaming_viz = streaming_viz
        app.state.robot_ids = []
        app.state.platform_metadata = {}
        app.state.active_scene = config.scene
        app.state.startup_spawn = startup_spawn
        app.state.restart_spawn = None
        app.state.pending_scene = None
        app.state.pending_pipeline_config = None
        app.state.pending_slam_backend = None
        app.state.pending_slam_params = {}
        app.state.pending_merge_strategy = None
        app.state.pending_merge_params = {}
        app.state.pending_detector_backend = None
        app.state.pending_detector_params = {}
        app.state.pending_lifter_params = {}
        app.state.last_applied_pipeline_config = None
        app.state.last_applied_topology_digest = None
        new_simulation_requested.clear()
        set_simulation_status(app, 'configuring', 'Configure your next simulation', {})
        return True

    def _run_simulation_safely():
        while not startup_cancelled.is_set():
            try:
                _run_simulation_loop()
            except Exception as exc:
                logger.exception('Simulation initialization failed')
                if not new_simulation_requested.is_set() and startup_spawn is not None and startup_spawn.requires_pipeline:
                    if not _release_run():
                        return
                    startup_spawn.ready.clear()
                    set_simulation_status(app, 'configuring', f'Configuration failed: {exc}. Edit the pipeline and try again.')
                    continue
                if not new_simulation_requested.is_set():
                    set_simulation_status(app, 'error', f'Simulation initialization failed: {exc}')

            # The HTTP/WebSocket server stays alive even after a run finishes naturally.
            while not startup_cancelled.is_set():
                if not new_simulation_requested.wait(.2):
                    continue
                try:
                    if not _prepare_new_simulation():
                        return
                    break
                except Exception as exc:
                    logger.exception('Could not prepare a new simulation')
                    new_simulation_requested.clear()
                    set_simulation_status(app, 'error', f'Could not prepare a new simulation: {exc}')

    sim_thread = threading.Thread(target=_run_simulation_safely, daemon=True)
    sim_thread.start()

    print(f"Starting Argus at http://localhost:{args.port}")
    logger.info("Robots: %s", config.robot_ids)
    logger.info("Scene: %s", scene)
    for rid, pos in config.spawn_positions.items():
        logger.info("  %s: (%.2f, %.2f, %.2f)", rid, pos[0], pos[1], pos[2])
    logger.info("Max steps: %d", max_steps)
    logger.info("Press Ctrl+C to stop")

    # Phase 7 DET-PIPELINE-05 D-12: seed hot-apply diff baseline with the
    # initial coordinator configuration so the first /api/pipeline/apply
    # can diff against a real PipelineConfig instead of None (otherwise
    # last_applied is None → always restart, and SC#4 hot-swap never
    # fires). last_applied_topology_digest is seeded None so the first
    # apply's topology write establishes the baseline for subsequent
    # diffs.
    try:
        from src.coordination.pipeline_builder import PipelineConfig as _InitialPipelineConfig
        app.state.last_applied_pipeline_config = _InitialPipelineConfig(
            backend_name=getattr(app.state, "active_slam_backend", "icp") or "icp",
            merger_name=getattr(app.state, "active_merge_strategy", "icp_union") or "icp_union",
            detector_name=getattr(app.state, "active_detector_backend", "yolov11") or "yolov11",
            lifter_name=getattr(app.state, "active_lifter", "point_cluster") or "point_cluster",
            tracker_name="none",
        )
        app.state.last_applied_topology_digest = None  # first apply sets it
    except Exception:  # noqa: BLE001 — best-effort seed; failure falls back to always-restart
        logger.exception("Failed to seed initial last_applied_pipeline_config")

    try:
        uvicorn.run(app, host="0.0.0.0", port=args.port, log_level="info")
    except (KeyboardInterrupt, SystemExit):
        logger.info("Shutting down Argus...")
    finally:
        startup_cancelled.set()
        if coordinator is not None:
            coordinator.request_stop()
        sim_thread.join(timeout=5.0)
        detector_pool = getattr(coordinator, "_detector_pool", None)
        if detector_pool is not None:
            detector_pool.shutdown()
        if bridge is not None:
            try:
                bridge.stop()
            except RuntimeError:
                pass  # ignore dict-changed-size during cleanup
        streaming_viz.detection_export.close()
        print("Done.")


def main() -> None:
    """Run the single-robot SLAM loop."""
    args = parse_args()

    if getattr(args, "command", None) == "eval-locomotion":
        sys.exit(run_eval_locomotion_mode(args))

    # DET-METRICS-03 / CONTEXT D-10: --labeled-eval-set is reserved for a
    # future milestone. Raising BEFORE any heavy init (coordinator / bridge /
    # scene loading) keeps the subprocess CLI test fast and deterministic.
    if getattr(args, "labeled_eval_set", None) is not None:
        raise NotImplementedError(
            "Labeled eval set ingestion arrives in a future milestone"
        )

    if args.control == "web":
        run_web_mode(args)
        return

    if args.control == "multi":
        run_multi_mode(args)
        return

    if args.control == "explore":
        run_explore_mode(args)
        return

    # ------------------------------------------------------------------
    # Initialize components
    # ------------------------------------------------------------------
    import src.slam.backends  # noqa: F401 -- triggers backend registration
    from src.metrics.drift_metrics import compute_drift_metrics
    from src.metrics.ground_truth import GroundTruthCollector
    from src.slam.octomap_builder import OctoMapBuilder
    from src.viz.rerun_viz import RerunVisualizer

    config = MuJoCoEnvConfig()
    bridge = MuJoCoBridge(config)

    # Camera intrinsics for MuJoCo renderer
    # MuJoCo fovy is VERTICAL FOV: f = height / (2 * tan(fovy/2))
    # f = 240 / (2 * tan(22.5°)) = 289.71
    w, h = config.resolution
    intrinsics = CameraIntrinsics.from_fov(w, h)

    slam = SLAMRegistry.create("icp", intrinsics=intrinsics)
    octomap = OctoMapBuilder(resolution=args.octomap_resolution)
    gt_collector = GroundTruthCollector()
    viz = RerunVisualizer() if not args.no_viz else None

    controller = create_controller(args.control)
    if hasattr(controller, "start"):
        controller.start()

    print(f"Starting SLAM with {args.control} control...")
    logger.info("Max steps: %d", args.max_steps)
    logger.info("Press Ctrl+C to stop")

    try:
        # ------------------------------------------------------------------
        # Start simulation -- first frame
        # ------------------------------------------------------------------
        frame = bridge.start()
        gt_collector.record(frame)

        for step_i in range(args.max_steps):
            # Get velocity from controller
            if args.control == "teleop":
                linear, angular = controller.get_velocity()
            elif args.control == "waypoint":
                poses = slam.get_poses()
                current_pose = poses[-1] if poses else np.eye(4)
                linear, angular = controller.get_velocity(current_pose)
                if controller.is_complete:
                    logger.info("All waypoints reached.")
                    break
            elif args.control == "random":
                linear, angular = controller.get_velocity(frame.sim_time)

            # Step simulation
            bridge.set_velocity(linear, angular)
            frame = bridge.step()
            gt_collector.record(frame)

            # Process through SLAM
            slam_result = slam.process_frame(frame)
            slam_pose = slam_result.pose

            # Update OctoMap periodically
            if (
                step_i % args.octomap_interval == 0
                and slam.num_frames_processed > 0
            ):
                cloud_points, _ = slam.get_global_cloud()
                if len(cloud_points) > 0:
                    sensor_origin = slam_pose[:3, 3]
                    octomap.insert_scan(cloud_points, sensor_origin)

            # Visualize (reduce frequency for performance)
            if viz is not None:
                viz.log_frame(frame)
                viz.log_robot_pose(slam_pose)
                if step_i % 10 == 0:
                    cloud_pts, cloud_colors = slam.get_global_cloud()
                    if len(cloud_pts) > 0:
                        viz.log_point_cloud(cloud_pts, cloud_colors)
                    viz.log_trajectory(slam.get_poses())
                    voxels = octomap.get_occupied_voxels()
                    if len(voxels) > 0:
                        viz.log_occupancy_grid(voxels, octomap.resolution)

            # Log progress
            if step_i % 50 == 0:
                cloud_pts_log, _ = slam.get_global_cloud()
                logger.info(
                    "Step %d: cloud=%d pts, voxels=%d, pose=[%.2f, %.2f, %.2f]",
                    step_i,
                    len(cloud_pts_log),
                    octomap.num_occupied,
                    slam_pose[0, 3],
                    slam_pose[1, 3],
                    slam_pose[2, 3],
                )

    except KeyboardInterrupt:
        logger.info("Stopping...")
    finally:
        # ------------------------------------------------------------------
        # Compute and log drift metrics
        # ------------------------------------------------------------------
        slam_poses = slam.get_poses()
        if len(gt_collector) >= 2 and len(slam_poses) >= 2:
            logger.info("=== Drift Metrics ===")
            try:
                metrics = compute_drift_metrics(
                    slam_poses=slam_poses,
                    gt_poses=gt_collector.poses,
                    timestamps=gt_collector.timestamps,
                )
                logger.info("ATE RMSE: %.4f m", metrics['ate_rmse'])
                logger.info("ATE Mean: %.4f m", metrics['ate_mean'])
                logger.info("RPE RMSE: %.4f m", metrics['rpe_rmse'])
                logger.info("RPE Mean: %.4f m", metrics['rpe_mean'])
            except Exception as e:
                logger.warning("Could not compute drift metrics: %s", e)

        final_cloud, _ = slam.get_global_cloud()
        logger.info(
            "Final stats: %d frames, %d cloud points, %d occupied voxels",
            slam.num_frames_processed,
            len(final_cloud),
            octomap.num_occupied,
        )

        # Cleanup
        if hasattr(controller, "stop"):
            controller.stop()
        bridge.stop()
        print("Done.")


if __name__ == "__main__":
    main()
