"""Offline, opt-in MuJoCo 3.6.0 / Warp 3.6.0 comparison for issue #22."""

from __future__ import annotations

import argparse
from contextlib import ExitStack, contextmanager
from dataclasses import asdict
from datetime import datetime, timezone
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from time import perf_counter
import traceback
from types import SimpleNamespace
from unittest.mock import patch

PROCESS_START = perf_counter()
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mujoco
import numpy as np

from src.bridge.depth import clean_metric_depth
from src.bridge.gl_readback_audit import inspect_classic_gl
from src.bridge.multi_bridge import MultiRobotBridge
from src.bridge.multi_robot_config import MultiRobotConfig
from src.bridge.platforms import create_platform
from src.bridge.platforms.types import RobotCommand
from src.bridge.scene_builder import build_multi_robot_scene
from src.bridge.sensor_types import SensorFrame, fixed_camera_mount
from src.coordination.spawn import generate_robot_ids, generate_spawn_positions

STATE = mujoco.mjtState.mjSTATE_INTEGRATION
RENDER_FIELDS = ("geom_xpos", "geom_xmat", "cam_xpos", "cam_xmat", "light_xpos", "light_xdir")
GPU_FIELDS = "index,pci.bus_id,timestamp,name,driver_version,memory.total,memory.used,memory.free"
MIB = 1 << 20


def save_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def request(command):
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=10)
        return dict(exit_code=result.returncode, stdout=result.stdout.strip(), stderr=result.stderr.strip())
    except (OSError, subprocess.TimeoutExpired) as error:
        return dict(error=str(error))


@contextmanager
def record_vram(output, report):
    prefix = ["nvidia-smi", f"--query-gpu={GPU_FIELDS}", "--format=csv,noheader,nounits"]
    report["vram"] = dict(before=request(prefix), sample_interval_ms=100, scope="device-wide WDDM/NVML samples")
    sampler = None
    samples = output / "vram.csv"
    with samples.open("wb") as log:
        try:
            sampler = subprocess.Popen([*prefix, "--loop-ms=100"], stdout=log, stderr=subprocess.STDOUT)
        except OSError as error:
            report["vram"]["sampler_error"] = str(error)
        try:
            yield
        finally:
            if sampler is not None:
                sampler.terminate()
                sampler.wait(timeout=10)
    devices = {}
    for line in samples.read_text(encoding="utf-8", errors="replace").splitlines():
        fields = [value.strip() for value in line.split(",")]
        if len(fields) != 8:
            continue
        index, pci, _, _, _, _, used, free = fields
        if not (used.isdigit() and free.isdigit()):
            continue
        row = devices.setdefault(index, dict(pci_bus_id=pci, peak_used_mib=0, min_free_mib=int(free), samples=0))
        row["peak_used_mib"] = max(row["peak_used_mib"], int(used))
        row["min_free_mib"] = min(row["min_free_mib"], int(free))
        row["samples"] += 1
    report["vram"]["devices"] = devices


def dashboard(model_factory=None):
    platform = create_platform("go2")
    ids = generate_robot_ids(2)
    config = MultiRobotConfig(robot_ids=ids, spawn_positions=generate_spawn_positions(
        ids, "flat", spawn_height=platform.metadata.spawn_height), launch_viewer=False)
    return MultiRobotBridge(config, model_factory=model_factory), config, platform


def command_frame(bridge, index):
    phase = (index // 20) % 3
    for robot, sign in zip(bridge.robot_ids, (1, -1)):
        command = RobotCommand.stand() if phase == 0 else RobotCommand.velocity(
            (0.15, 0.0), sign * (0.2 if phase == 1 else -0.2))
        bridge.set_command(robot, command)


def freeze_dashboard(output, count):
    _, config, platform = dashboard()
    xml, assets = build_multi_robot_scene(platform, config.spawn_positions)
    model = mujoco.MjModel.from_xml_string(xml, assets)
    bridge, _, _ = dashboard(lambda: model)
    (output / "scene.xml").write_text(xml, encoding="utf-8")
    for name, raw in assets.items():
        target = output / "assets" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    mujoco.mj_saveModel(model, str(output / "scene.mjb"), None)
    states, controls, physics_times = [], [], []
    with patch.object(mujoco, "Renderer", lambda *args, **kwargs: SimpleNamespace(close=lambda: None)):
        with patch.object(bridge, "_capture_frame", lambda robot: None):
            try:
                bridge.start()
                data = bridge.mj_data
                state = np.empty(mujoco.mj_stateSize(model, STATE))
                mujoco.mj_getState(model, data, state, STATE)
                states.append(state.copy())
                bridge.add_physics_step_observer(
                    lambda m, d, start, end: (controls.append(d.ctrl.copy()), physics_times.append(end)))
                for index in range(count):
                    command_frame(bridge, index)
                    bridge.step()
                    mujoco.mj_getState(model, data, state, STATE)
                    states.append(state.copy())
                np.savez_compressed(output / "replay.npz", states=states, controls=controls, physics_times=physics_times)
                save_json(output / "input.json", dict(config=asdict(config), camera_ids=bridge._cam_ids,
                    boot_elapsed_s=bridge.settled_sim_time, frame_dt_s=bridge.frame_dt, frames=count,
                    qpos_starts={rid: int(start) for rid, start in bridge._qpos_starts.items()}, command="20-frame phases: stand, forward + turn, forward + reversed turn"))
            finally:
                bridge.stop()


def camera_settings(model, cameras, width, height):
    return dict(width=width, height=height, ids=cameras,
                names=[model.cam(i).name for i in cameras],
                fovy_deg=model.cam_fovy[cameras].tolist(),
                near_m=float(model.vis.map.znear * model.stat.extent),
                far_m=float(model.vis.map.zfar * model.stat.extent),
                classic_geom_groups=np.flatnonzero(mujoco.MjvOption().geomgroup).tolist(),
                classic_offscreen_samples=int(model.vis.quality.offsamples))


def verify_frame(rgb, depth, width, height, actual_s, expected_s):
    if rgb.shape != (height, width, 3) or rgb.dtype != np.uint8:
        raise ValueError("Unexpected RGB shape or dtype")
    if depth.shape != (height, width) or depth.dtype != np.float32:
        raise ValueError("Unexpected metric depth shape or dtype")
    if not np.isfinite([actual_s, expected_s]).all() or abs(actual_s - expected_s) > 1e-10:
        raise ValueError(f"Simulation timestamp {actual_s} differs from {expected_s}")


def read_gl_identity(renderer):
    """Verify the timing adapter even if the E33 compatibility audit refuses."""
    import ctypes

    import glfw
    from OpenGL import GL

    owner = renderer._gl_context
    previous = glfw.get_current_context()
    try:
        owner.make_current()
        identity = {}
        for name in ("vendor", "renderer", "version"):
            value = GL.glGetString(getattr(GL, "GL_" + name.upper()))
            if not value:
                raise RuntimeError(f"Missing OpenGL {name}")
            identity[name] = value.decode("utf-8", errors="replace")
    finally:
        glfw.make_context_current(previous)
        if ctypes.cast(glfw.get_current_context(), ctypes.c_void_p).value != ctypes.cast(previous, ctypes.c_void_p).value:
            raise RuntimeError("OpenGL context restoration failed")
    return identity


def verify_gl(renderer, expected, report):
    audit = inspect_classic_gl(renderer).snapshot()
    report.setdefault("opengl", []).append(audit)
    if not audit["context_restored"]:
        raise RuntimeError(f"OpenGL adapter unverified: {audit['reason']}")
    identity = audit["facts"] if audit["status"] == "observed" else read_gl_identity(renderer)
    actual = identity["vendor"] + " " + identity["renderer"]
    report.setdefault("opengl_identity", []).append(
        {key: identity[key] for key in ("vendor", "renderer", "version")})
    if expected.casefold() not in actual.casefold():
        raise RuntimeError(f"Requested OpenGL adapter {expected!r}; observed {actual!r}")


def unpack_rgb(packed):
    # The pinned renderer writes 0xAARRGGBB. Reorder its little-endian
    # bytes without building three full-size uint32 intermediate images.
    pixel_bytes = np.ascontiguousarray(packed, dtype="<u4").view(np.uint8)
    return pixel_bytes.reshape((*packed.shape, 4))[..., 2::-1].copy()


class ClassicCamera:
    def __init__(self, model, cameras, width, height, expected, report):
        self.settings = camera_settings(model, cameras, width, height)
        self.cameras = cameras
        self.stack = ExitStack()
        try:
            self.renderer = self.stack.enter_context(mujoco.Renderer(model, height=height, width=width))
            # The full audit needs a rendered frame to query the effective projection.
            initial = mujoco.MjData(model)
            mujoco.mj_forward(model, initial)
            self.renderer.update_scene(initial, camera=self.cameras[0])
            self.renderer.render()
            verify_gl(self.renderer, expected, report)
        except BaseException:
            self.stack.close()
            raise

    def capture(self, data, worlds):
        before = perf_counter()
        images = []
        for _ in range(worlds):
            row = []
            for camera in self.cameras:
                self.renderer.update_scene(data, camera=camera)
                rgb = self.renderer.render()
                self.renderer.enable_depth_rendering()
                try:
                    depth = self.renderer.render()
                finally:
                    self.renderer.disable_depth_rendering()
                row.append((rgb, depth))
            images.append(row)
        return images, dict(render_readback_conversion_ms=(perf_counter() - before) * 1e3)

    def close(self):
        self.stack.close()


class WarpCamera:
    def __init__(self, model, data, cameras, width, height, worlds, report):
        import mujoco_warp as mjw
        import warp as wp

        if model.nflex:
            raise ValueError("Frozen camera upload only supports rigid scenes")
        self.w = wp
        self.mjw = mjw
        self.device = wp.get_device("cuda:0")
        report["cuda"] = dict(device=str(self.device), name=self.device.name,
                              warp_lang=wp.__version__)
        self.model = mjw.put_model(model)
        self.data = mjw.put_data(model, data, nworld=worlds)
        settings = camera_settings(model, cameras, width, height)
        active = [camera in cameras for camera in range(model.ncam)]
        self.rc = mjw.create_render_context(model, nworld=worlds, cam_res=(width, height),
            render_rgb=True, render_depth=True, use_textures=True, use_shadows=False,
            enabled_geom_groups=settings["classic_geom_groups"], cam_active=active)
        self.targets = [(field, getattr(self.data, field)) for field in RENDER_FIELDS]
        self.width, self.height = width, height
        rgb_offsets, depth_offsets = self.rc.rgb_adr.numpy(), self.rc.depth_adr.numpy()
        self.offsets = list(zip(rgb_offsets, depth_offsets))
        if len(self.offsets) != len(cameras) or any(min(a, b) < 0 for a, b in self.offsets):
            raise ValueError("Unexpected active-camera buffer layout")
        report["warp_render"] = dict(enabled_geom_groups=settings["classic_geom_groups"],
                                     textures=True, shadows=False, buffer_offsets=self.offsets)
        report["warp_render"]["buffer_offsets"] = [[int(a), int(b)] for a, b in self.offsets]

    def render_only(self, data, worlds):
        before = perf_counter()
        for field, target in self.targets:
            values = np.repeat(getattr(data, field)[None, ...].astype(np.float32), worlds, axis=0)
            if field.endswith("_xmat"):
                values = values.reshape((*target.shape, 3, 3))
            source = self.w.array(values, dtype=target.dtype, device="cpu")
            self.w.copy(target, source)
        self.w.synchronize_device(self.device)
        uploaded = perf_counter()
        self.mjw.refit_bvh(self.model, self.data, self.rc)
        self.mjw.render(self.model, self.data, self.rc)
        self.w.synchronize_device(self.device)
        rendered = perf_counter()
        return dict(upload_ms=(uploaded - before) * 1e3, render_ms=(rendered - uploaded) * 1e3)

    def capture(self, data, worlds):
        stages = self.render_only(data, worlds)
        rendered = perf_counter()
        packed, depth = self.rc.rgb_data.numpy(), self.rc.depth_data.numpy()
        self.w.synchronize_device(self.device)
        read = perf_counter()
        size = self.width * self.height
        rgb = unpack_rgb(packed)
        shape = self.height, self.width
        images = [[(rgb[world, a:a + size].reshape((*shape, 3)),
                    depth[world, b:b + size].reshape(shape)) for a, b in self.offsets]
                  for world in range(worlds)]
        return images, dict(**stages, readback_ms=(read - rendered) * 1e3,
                           unpack_ms=(perf_counter() - read) * 1e3)

    def close(self):
        self.w.synchronize_device(self.device)


def make_consumers(model, cameras, width, height):
    from src.bridge.sensor_types import CameraIntrinsics
    from src.slam.slam_pipeline import SLAMPipeline
    from src.slam.uncertainty import AUTHORED_SEED

    return [SLAMPipeline(CameraIntrinsics.from_fov(width, height, float(model.cam_fovy[i])),
                         initial_pose=np.eye(4), initial_pose_provenance=AUTHORED_SEED) for i in cameras]


def summarize(rows):
    if not rows:
        return {}
    return {key: dict(median=float(np.median(values)), p95=float(np.percentile(values, 95)))
            for key in rows[0] if key.endswith("_ms")
            for values in [[row[key] for row in rows]]}


def timed_frames(args, report, output, model, data, cameras, width, height, advance, *, consume):
    settings = camera_settings(model, cameras, width, height)
    report["camera"] = settings
    if args.backend == "warp":
        import warp as wp
        scope = wp.ScopedDevice("cuda:0")
    else:
        scope = ExitStack()
    with scope, ExitStack() as stack:
        if args.backend == "warp":
            camera = WarpCamera(model, data, cameras, width, height, args.worlds, report)
        else:
            camera = ClassicCamera(model, cameras, width, height, args.expect_gl, report)
            report["classic_workers"] = 1
        stack.callback(camera.close)
        consumers = make_consumers(model, cameras, width, height) if consume else []
        for index in range(args.warmup + args.iterations):
            expected = advance(index)
            before = perf_counter()
            images, row = camera.capture(data, args.worlds)
            captured = perf_counter()
            cleaned = [[(rgb, clean_metric_depth(depth, settings["far_m"]))
                        for rgb, depth in world] for world in images]
            ready = perf_counter()
            for world in cleaned:
                for rgb, depth in world:
                    verify_frame(rgb, depth, width, height, float(data.time), expected)
            validation_done = perf_counter()
            for camera_id, consumer, (rgb, depth) in zip(cameras, consumers, cleaned[0]):
                consumer.process_frame(SensorFrame(rgb=rgb, depth=depth, ground_truth_pose=None,
                    sim_time=float(data.time), body_from_camera=fixed_camera_mount(
                        model, camera_id, int(model.cam_bodyid[camera_id]))))
            finished = perf_counter()
            if index == 0:
                report["startup_ms_through_first_frame"] = (finished - PROCESS_START) * 1e3
                np.savez_compressed(output / "first-frame.npz", rgb=[p[0] for p in images[0]],
                    raw_depth=[p[1] for p in images[0]], depth=[p[1] for p in cleaned[0]],
                    sim_time=data.time)
            if index >= args.warmup:
                row.update(iteration=index, sim_time_s=float(data.time), depth_clean_ms=(ready - captured) * 1e3,
                    capture_ms=(ready - before) * 1e3, frame_validation_ms=(validation_done - ready) * 1e3)
                if consume:
                    row.update(slam_ms=(finished - validation_done) * 1e3,
                               capture_to_consumer_ms=(ready - before + finished - validation_done) * 1e3)
                report["rows"].append(row)
    total_s = sum(row["capture_ms"] for row in report["rows"]) / 1e3
    report["camera_frames_per_s"] = args.worlds * len(cameras) * len(report["rows"]) / total_s


def frozen_render(args, report, output):
    meta = json.loads((args.inputs / "input.json").read_text(encoding="utf-8"))
    model = mujoco.MjModel.from_binary_path(str(args.inputs / "scene.mjb"))
    data = mujoco.MjData(model)
    with np.load(args.inputs / "replay.npz") as saved:
        states = saved["states"]
    mujoco.mj_setState(model, data, states[0], STATE)
    mujoco.mj_forward(model, data)

    def advance(index):
        mujoco.mj_setState(model, data, states[index + 1], STATE)
        mujoco.mj_forward(model, data)
        return meta["boot_elapsed_s"] + (index + 1) * meta["frame_dt_s"]

    timed_frames(args, report, output, model, data, list(meta["camera_ids"].values()),
                 *meta["config"]["resolution"], advance, consume=args.worlds == 1)


def bridge_run(args, report, output):
    import src.bridge.multi_bridge as bridge_module
    from src.slam.slam_pipeline import SLAMPipeline

    bridge, config, _ = dashboard()
    robot_ids = bridge.robot_ids
    width, height = config.resolution
    stages = {}

    def measure(key, function):
        def measured(*args, **kwargs):
            start = perf_counter()
            try:
                return function(*args, **kwargs)
            finally:
                stages[key] = stages.get(key, 0.0) + (perf_counter() - start) * 1e3
        return measured

    with ExitStack() as stack:
        stack.callback(bridge.stop)
        for obj, name, stage in (
            (mujoco, "mj_step", "physics_ms"),
            (mujoco, "mj_forward", "forward_ms"),
            (bridge, "_capture_frame", "capture_ms"),
            (bridge_module, "clean_metric_depth", "depth_clean_ms"),
        ):
            stack.enter_context(patch.object(obj, name, measure(stage, getattr(obj, name))))
        bridge.start()
        for renderer in bridge._renderers.values():
            verify_gl(renderer, args.expect_gl, report)
        report["camera"] = camera_settings(bridge.mj_model, list(bridge._cam_ids.values()), width, height)
        consumers = {rid: SLAMPipeline(bridge.camera_intrinsics(rid)) for rid in robot_ids}
        report["startup_ms_through_first_frame"] = (perf_counter() - PROCESS_START) * 1e3
        for index in range(args.warmup + args.iterations):
            command_frame(bridge, index)
            stages.clear()
            start = perf_counter()
            frames = bridge.step()
            captured = perf_counter()
            expected = (index + 1) * bridge.frame_dt
            for frame in frames.values():
                verify_frame(frame.rgb, frame.depth, width, height, frame.sim_time, expected)
            if abs(bridge.mj_data.time - bridge.settled_sim_time - expected) > 1e-10:
                raise ValueError("Bridge frame timestamp and MuJoCo clock diverged")
            validated = perf_counter()
            for rid, consumer in consumers.items():
                consumer.process_frame(frames[rid])
            finished = perf_counter()
            if index >= args.warmup:
                report["rows"].append(dict(stages, iteration=index, sim_time_s=expected,
                    capture_and_pack_without_clean_ms=stages["capture_ms"] - stages["depth_clean_ms"],
                    bridge_ms=(captured - start) * 1e3, slam_ms=(finished - validated) * 1e3,
                    capture_to_consumer_ms=stages["capture_ms"] + (finished - validated) * 1e3,
                    step_to_consumer_ms=(captured - start + finished - validated) * 1e3))


def contact_pairs(data):
    # MuJoCo 3.6 stores canonical IDs in geom. Warp get_data_into does not populate the deprecated geom1/geom2 fields.
    return sorted({tuple(sorted(map(int, pair))) for pair in data.contact.geom[:data.ncon]})


def step_replay(args, report):
    config = json.loads((args.inputs / "input.json").read_text(encoding="utf-8"))
    substeps = config["config"]["sim_steps_per_frame"]
    model = mujoco.MjModel.from_binary_path(str(args.inputs / "scene.mjb"))
    with np.load(args.inputs / "replay.npz") as saved:
        initial, controls = saved["states"][0], saved["controls"]
    data = mujoco.MjData(model)
    mujoco.mj_setState(model, data, initial, STATE)
    mujoco.mj_forward(model, data)
    steps = args.warmup + args.iterations
    if len(controls) < steps * substeps:
        raise ValueError("The frozen input does not contain enough actuator controls")
    starts = list(config["qpos_starts"].values())
    report["trajectory"] = []
    with ExitStack() as stack:
        if args.backend == "warp":
            import mujoco_warp as mjw
            import warp as wp

            device = wp.get_device("cuda:0")
            stack.enter_context(wp.ScopedDevice(device))
            report["cuda"] = dict(device=str(device), name=device.name)
            wm = mjw.put_model(model)
            wd = mjw.put_data(model, data, nworld=args.worlds)
            control_buffer = wp.empty(wd.ctrl.shape, dtype=wp.float32, device="cpu")
            report["capacity"] = dict(contacts=wd.naconmax, ccd_contacts=wd.naccdmax,
                                      constraints_per_world=wd.njmax)
            report["capacity_exceedances"] = 0

            def step(control):
                control_buffer.numpy()[:] = control
                wp.copy(wd.ctrl, control_buffer)
                mjw.step(wm, wd)
                wp.synchronize_device(device)

            def counters():
                ncon = int(wd.nacon.numpy()[0])
                nefc = int(np.max(wd.nefc.numpy()))
                candidates = int(wd.ncollision.numpy()[0])
                report["capacity_exceedances"] += int(ncon > wd.naconmax or nefc > wd.njmax or candidates > wd.naconmax)
                return dict(contacts=ncon, constraints=nefc, collision_candidates=candidates)

            def observe():
                if args.worlds == 1:
                    mjw.get_data_into(data, model, wd)

            # Outside stage timing. Read every substep so a transient overflow remains visible.
            report["overflow_sampling"] = "every physics substep; counters read outside physics timing"
        else:
            worlds = [data] + [mujoco.MjData(model) for _ in range(args.worlds - 1)]
            for world in worlds[1:]:
                mujoco.mj_setState(model, world, initial, STATE)
                mujoco.mj_forward(model, world)
            report["classic_workers"] = 1

            def step(control):
                for world in worlds:
                    world.ctrl[:] = control
                    mujoco.mj_step(model, world)

            def counters():
                return dict(contacts=max(world.ncon for world in worlds),
                            constraints=max(world.nefc for world in worlds))

            def observe():
                pass

        for index in range(steps):
            physics_ms = 0.0
            telemetry = []
            for control in controls[index * substeps:(index + 1) * substeps]:
                before = perf_counter()
                step(control)
                physics_ms += (perf_counter() - before) * 1e3
                counts = counters()
                if args.worlds == 1:
                    observe()
                    counts["contact_pairs"] = contact_pairs(data)
                telemetry.append(counts)
            if index == 0:
                report["startup_ms_through_first_physics_interval"] = (perf_counter() - PROCESS_START) * 1e3
            if args.worlds == 1:
                expected = config["boot_elapsed_s"] + (index + 1) * config["frame_dt_s"]
                tolerance_s = 5e-5 if args.backend == "warp" else 1e-10
                if abs(data.time - expected) > tolerance_s:
                    raise ValueError(f"Unexpected replay clock: {data.time} for {expected}, tolerance {tolerance_s}s")
                report["trajectory"].append(dict(iteration=index, sim_time_s=float(data.time),
                    qpos=data.qpos.tolist(), root_positions_m=[data.qpos[s:s + 3].tolist() for s in starts],
                    substeps=telemetry))
            if index >= args.warmup:
                report["rows"].append(dict(iteration=index, physics_control_upload_ms=physics_ms, substeps=telemetry))
    seconds = sum(row["physics_control_upload_ms"] for row in report["rows"]) / 1e3
    report["world_steps_per_s"] = args.worlds * len(report["rows"]) * substeps / seconds


def e33(args, report, output):
    from src.bridge.capture_session import OwnedCaptureSession
    from src.slam.empirical_map_contract import assess_empirical_map_request
    from src.slam.scene_rgbd_reference import CAMERAS, HEIGHT, WIDTH
    from tests.slam.test_free_space_camera_campaign import recipes

    cases, assets, _, _ = recipes()
    for name, raw in assets.items():
        target = output / "assets" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    for name, xml, _ in cases:
        (output / (name + ".xml")).write_text(xml, encoding="utf-8")
    if args.case == "e33-timed":
        name, xml, _ = cases[0]
        model = mujoco.MjModel.from_xml_string(xml, assets)
        data = mujoco.MjData(model)
        mujoco.mj_forward(model, data)
        cameras = [model.cam(name).id for _, name in CAMERAS.values()]
        timed_frames(args, report, output, model, data, cameras, WIDTH, HEIGHT, lambda index: 0.0, consume=False)
        if args.backend == "classic" and args.worlds == 1:
            rows = report["rows"]
            with OwnedCaptureSession(xml, CAMERAS, assets=assets, width=WIDTH, height=HEIGHT) as owner:
                for index in range(args.warmup + args.iterations):
                    before = perf_counter()
                    for camera in CAMERAS:
                        result = owner.capture(camera)
                        verify_frame(result.rgb, result.depth, WIDTH, HEIGHT, result.simulation_time_s, 0.0)
                    if index == 0:
                        for renderer in owner._renderers.values():
                            verify_gl(renderer, args.expect_gl, report)
                        report["owned_startup_ms"] = (perf_counter() - before) * 1e3
                    if index >= args.warmup:
                        rows[index - args.warmup]["owned_capture_pair_ms"] = (perf_counter() - before) * 1e3
        return

    report["cases"] = []
    report["cameras_per_world"] = 1
    baseline = None
    if args.backend == "warp":
        import warp as wp
        scope = wp.ScopedDevice("cuda:0")
    else:
        scope = ExitStack()
    with scope:
        for name, xml, probe in cases:
            model = mujoco.MjModel.from_xml_string(xml, assets)
            data = mujoco.MjData(model)
            mujoco.mj_forward(model, data)
            cameras = [model.cam("robot_a_cam").id]
            settings = camera_settings(model, cameras, WIDTH, HEIGHT)
            if args.backend == "warp":
                camera = WarpCamera(model, data, cameras, WIDTH, HEIGHT, 1, report)
            else:
                camera = ClassicCamera(model, cameras, WIDTH, HEIGHT, args.expect_gl, report)
            try:
                worlds, _ = camera.capture(data, 1)
            finally:
                camera.close()
            rgb, raw = worlds[0][0]
            depth = clean_metric_depth(raw, settings["far_m"])
            verify_frame(rgb, depth, WIDTH, HEIGHT, data.time, 0.0)
            np.savez_compressed(output / (name + ".npz"), rgb=rgb, raw_depth=raw, depth=depth)
            if baseline is None:
                baseline = depth.copy()
            samples = {}
            if probe is not None:
                fx = HEIGHT / (2 * np.tan(np.deg2rad(settings["fovy_deg"][0]) / 2))
                for dx, dy in ((0, 0), (11, 11)):
                    axial = probe["reference_front_axial_m"]
                    factor = np.sqrt(1 + ((dx + .5) / fx) ** 2 + ((dy + .5) / fx) ** 2)
                    samples[f"{dx},{dy}"] = dict(observed_m=float(depth[HEIGHT // 2 + dy, WIDTH // 2 + dx]),
                                                probe_axial_m=axial, probe_range_m=float(axial * factor))
            row = dict(case=name, settings=settings, sim_time_s=float(data.time),
                valid_pixels=int(np.count_nonzero(depth)), changed_depth_pixels=int(np.count_nonzero(depth != baseline)),
                center_depth_m=float(depth[HEIGHT // 2, WIDTH // 2]), probe_pixel_samples=samples)
            if args.reference is not None:
                with np.load(args.reference / (name + ".npz")) as reference:
                    classic = reference["depth"]
                    both = (classic > 0) & (depth > 0)
                    delta = np.abs(depth[both] - classic[both])
                    row.update(valid_mask_disagreements=int(np.count_nonzero((classic > 0) != (depth > 0))),
                        shared_valid_pixels=int(delta.size), shared_valid_delta_m_p95=float(np.percentile(delta, 95)) if delta.size else None,
                        shared_valid_delta_m_max=float(np.max(delta)) if delta.size else None,
                        rgb_pixel_difference=int(np.count_nonzero(np.any(reference["rgb"] != rgb, axis=-1))))
            # The actual evidence consumer explicitly rejects a raw RGB-D observation.
            refusal = assess_empirical_map_request(depth, expected_identity=None,
                now_s=float(data.time), operation="free_sensing_volume")
            row["free_space_preflight"] = refusal.snapshot()
            if refusal.status != "refused":
                raise RuntimeError("The empirical free-space consumer accepted a raw depth image")
            report["cases"].append(row)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("freeze", "bridge", "render", "step", "e33", "e33-timed"))
    parser.add_argument("output", type=Path)
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--backend", choices=("classic", "warp"), default="classic")
    parser.add_argument("--expect-gl", default="", help="Required case-insensitive substring of observed GL strings")
    parser.add_argument("--worlds", type=int, default=1)
    parser.add_argument("--iterations", type=int, default=100)
    parser.add_argument("--warmup", type=int, default=20)
    args = parser.parse_args()
    if args.worlds < 1 or args.iterations < 1 or args.warmup < 0:
        parser.error("requires positive world and timed iteration counts, and nonnegative warm-up")
    if args.case in ("render", "step") and args.inputs is None:
        parser.error("requires --inputs from the freeze case")
    if args.case in ("bridge", "freeze", "e33") and args.worlds != 1:
        parser.error("this case is single-world")
    if args.case in ("bridge", "freeze") and args.backend != "classic":
        parser.error("this case uses classic MuJoCo")

    output = args.output
    output.mkdir(parents=True, exist_ok=False)
    report = dict(case=args.case, backend=args.backend, worlds=args.worlds, warmup=args.warmup,
                  planned_iterations=args.iterations, rows=[], start=datetime.now(timezone.utc).isoformat(),
                  argv=sys.argv, python=sys.version, platform=platform.platform(),
                  revision=request(["git", "rev-parse", "HEAD"]),
                  installed={d.metadata["Name"]: d.version for d in importlib.metadata.distributions()},
                  thread_env={name: os.environ.get(name) for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MUJOCO_GL")})
    if shutil.which("powercfg"):
        report["power_scheme"] = request(["powercfg", "/getactivescheme"])
    with record_vram(output, report):
        try:
            if mujoco.__version__ != "3.6.0":
                raise RuntimeError("Protocol requires classic MuJoCo 3.6.0")
            if args.backend == "warp":
                for package, version in (("mujoco-warp", "3.6.0"), ("warp-lang", "1.12.0")):
                    if importlib.metadata.version(package) != version:
                        raise RuntimeError(f"Protocol requires {package} {version}")
                before = report["vram"]["before"].get("stdout", "").splitlines()
                if args.case == "e33-timed" and args.worlds > 1:
                    needed_mib = 8 * 1920 * 1440 * 2 * args.worlds / MIB + 1024
                    if len(before) != 1 or not before[0].split(",")[-1].strip().isdigit():
                        raise RuntimeError("Cannot verify VRAM headroom on the selected CUDA device")
                    if int(before[0].split(",")[-1]) < needed_mib:
                        raise RuntimeError(f"Insufficient VRAM headroom for output buffers: need at least {needed_mib:.1f} MiB free")
            if args.case == "freeze":
                freeze_dashboard(output, args.warmup + args.iterations)
            elif args.case == "bridge":
                bridge_run(args, report, output)
            elif args.case == "render":
                frozen_render(args, report, output)
            elif args.case == "step":
                step_replay(args, report)
            else:
                e33(args, report, output)
            report["status"] = "completed"
        except Exception:
            report["status"] = "failed"
            report["traceback"] = traceback.format_exc()
            print(report["traceback"], file=sys.stderr)
    report["stages"] = summarize(report["rows"])
    report["finish"] = datetime.now(timezone.utc).isoformat()
    report["elapsed_s"] = perf_counter() - PROCESS_START
    save_json(output / "report.json", report)
    return int(report["status"] != "completed")


if __name__ == "__main__":
    sys.exit(main())
