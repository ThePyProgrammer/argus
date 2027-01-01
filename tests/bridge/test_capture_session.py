"""D14-17 owned source transactions; isolated renders are unit tests only."""
from dataclasses import replace
import json
import os
from pathlib import Path
from threading import Event, Thread
import time

import mujoco
import numpy as np
import pytest

from src.bridge.capture_session import CaptureBindingError, OwnedCaptureSession


XML = '''<mujoco><statistic extent="1"/><visual><map znear=".01" zfar="10"/></visual>
  <worldbody><camera name="a" pos="0 0 0" fovy="70"/>
  <camera name="b" pos=".1 0 0" fovy="70"/>
  <geom type="plane" pos="0 0 -2" size="10 10 .1"/></worldbody></mujoco>'''
CAMERAS = {'A': ('robot-A', 'a'), 'B': ('robot-B', 'b')}


@pytest.fixture
def fake_renderer(monkeypatch):
    class Renderer:
        instances = []
        failure = None
        def __init__(self, model, *, width, height):
            self.width, self.height = width, height
            self.depth = self.closed = False
            self.camera = 0
            self.updates = self.reads = 0
            self.instances.append(self)
        def update_scene(self, data, *, camera):
            self.camera = camera
            self.updates += 1
            if self.failure == 'update':
                raise RuntimeError('update failed')
        def render(self):
            self.reads += 1
            if self.failure == 'rgb' and not self.depth or self.failure == 'depth' and self.depth:
                raise RuntimeError('readback failed')
            if self.depth:
                return np.full((self.height, self.width), 2., dtype=np.float32 if self.failure != 'depth-type' else np.float64)
            return np.full((self.height, self.width, 3), 0 if self.failure == 'cached' else self.camera,
                           dtype=np.uint8 if self.failure != 'rgb-type' else np.float32)
        def enable_depth_rendering(self):
            self.depth = True
        def disable_depth_rendering(self):
            self.depth = False
        def close(self):
            self.closed = True
            if self.failure == 'close':
                raise RuntimeError('close failed')
    monkeypatch.setattr(mujoco, 'Renderer', Renderer)
    return Renderer


def session():
    return OwnedCaptureSession(XML, CAMERAS, width=32, height=24)


def consume(source, frame, consumer=lambda frame: 'diagnostic-only'):
    return source.decide(frame, robot_id=frame.robot_id, camera_id=frame.camera_id, consumer=consumer)


def assert_binding_only(result):
    snapshot = result.binding.snapshot()
    assert snapshot['binding_status'] == 'verified_in_owned_session'
    assert snapshot['simulation_age_s'] == 0.
    assert snapshot['metric_status'] == 'unavailable'
    assert snapshot['translation_bound_m'] is snapshot['attitude_bound_rad'] is snapshot['point_measurement_bound_m'] is None
    assert not snapshot['gpu_pixel_freshness_verified']
    assert not snapshot['sensor_calibration_verified'] and not snapshot['production_writer_domain_integrated']
    json.dumps(snapshot, allow_nan=False)
    from src.exploration.pose_uncertainty import PoseMapUncertainty
    gate = PoseMapUncertainty()
    assert gate.check(snapshot, now=snapshot['decision_simulation_time_s'], max_age=.010,
        pose=np.eye(4), points=np.empty((0, 3)), camera_offset=.4, budget=.05,
        body_xy=np.zeros(2)) == 'pose_uncertainty_unavailable'
    assert gate.navigation is None


def test_source_calls_both_render_passes_and_freezes_bytes_and_headers(fake_renderer):
    with session() as source:
        frame = source.capture('A')
        renderer = fake_renderer.instances[0]
        assert renderer.updates == 1 and renderer.reads == 2 and not renderer.depth
        assert np.all(frame.depth == 2.) and frame.rgb.shape == (24, 32, 3)
        for array in (frame.rgb, frame.depth):
            with pytest.raises(ValueError):
                array.setflags(write=True)
        view = frame.rgb
        view.shape = (view.size,)
        assert frame.rgb.shape == (24, 32, 3)
        assert 'ground_truth_pose' not in frame.snapshot()
        assert not any(hasattr(source, name) for name in ('mj_model', 'mj_data', 'model', 'data', 'renderer'))
        assert_binding_only(consume(source, frame))
        with pytest.raises(CaptureBindingError, match='replay_mismatch'):
            consume(source, frame)


def test_identical_stationary_images_are_new_captures_after_a_real_step(fake_renderer):
    with session() as source:
        first = source.capture('A')
        assert_binding_only(consume(source, first))
        source.step()
        second = source.capture('A')
        assert first.capture_id != second.capture_id and second.sequence > first.sequence
        assert first.rgb_digest == second.rgb_digest and first.depth_digest == second.depth_digest
        assert first.simulation_time_s < second.simulation_time_s and first.epoch < second.epoch
        assert_binding_only(consume(source, second))


def test_named_initial_keyframe_is_bound_and_restored(fake_renderer, monkeypatch):
    xml = '''<mujoco><option gravity="0 0 0"/><worldbody>
      <body><joint type="slide" axis="1 0 0"/><geom type="sphere" size=".1"/>
      <camera name="a"/><camera name="b"/></body></worldbody>
      <keyframe><key name="standing" qpos=".5" qvel=".25"/>
      <key name="other" qpos=".8"/><key name="late" time="1"/></keyframe></mujoco>'''
    seen = []
    original = fake_renderer.update_scene

    def update(renderer, data, *, camera):
        seen.append(float(data.qpos[0]))
        return original(renderer, data, camera=camera)

    monkeypatch.setattr(fake_renderer, 'update_scene', update)
    with OwnedCaptureSession(xml, CAMERAS, width=32, height=24) as default:
        default.capture('A')
        assert seen[-1] == 0.
        default_digest = default.configuration_sha256
    with OwnedCaptureSession(xml, CAMERAS, width=32, height=24, initial_keyframe='other') as other:
        other_digest = other.configuration_sha256
    with OwnedCaptureSession(xml, CAMERAS, width=32, height=24, initial_keyframe='standing') as source:
        first = source.capture('A')
        assert seen[-1] == .5 and first.simulation_time_s == 0.
        assert len({default_digest, other_digest, source.configuration_sha256}) == 3
        source.step(5)
        previous = source.capture('A')
        assert seen[-1] > .5
        source.reset()
        fresh = source.capture('A')
        assert seen[-1] == .5 and fresh.simulation_time_s == 0.
        assert first.configuration_sha256 == fresh.configuration_sha256
        with pytest.raises(CaptureBindingError, match='replay_mismatch'):
            consume(source, previous)
    for invalid in ('absent', 'late', '', 3):
        with pytest.raises(ValueError, match='Initial keyframe'):
            OwnedCaptureSession(xml, CAMERAS, width=32, height=24, initial_keyframe=invalid)


def test_stale_renderer_bytes_are_an_explicit_unverified_fault_not_a_hash_certificate(fake_renderer):
    with session() as source:
        first = source.capture('A')
        consume(source, first)
        fake_renderer.failure = 'cached'
        wrong_pixels = source.capture('B')
        assert wrong_pixels.rgb_digest == first.rgb_digest
        assert wrong_pixels.camera_id != first.camera_id
        # Actual calls for camera B still occurred, but their returned pixels
        # cannot be proven correct using counters/digests alone.
        assert fake_renderer.instances[-1].updates == 1 and fake_renderer.instances[-1].reads == 2
        bound = consume(source, wrong_pixels)
        assert_binding_only(bound)
        assert not bound.binding.snapshot()['gpu_pixel_freshness_verified']


def test_camera_supersession_and_two_camera_independence(fake_renderer):
    with session() as source:
        old = source.capture('A'); other = source.capture('B'); new = source.capture('A')
        with pytest.raises(CaptureBindingError):
            consume(source, old)
        assert_binding_only(consume(source, other))
        assert_binding_only(consume(source, new))


@pytest.mark.parametrize('mutation', [lambda s: s.step(), lambda s: s.set_controls(np.empty(0))])
def test_supported_writers_invalidate_every_camera_even_without_time_change(fake_renderer, mutation):
    with session() as source:
        frames = [source.capture(k) for k in CAMERAS]
        mutation(source)
        for frame in frames:
            with pytest.raises(CaptureBindingError):
                consume(source, frame)


def test_nonempty_model_control_vector_is_an_epoch_writer(fake_renderer):
    xml = XML.replace('</worldbody>', '<body><joint name="j" type="hinge"/><geom size=".1"/></body></worldbody>')
    xml = xml.replace('</mujoco>', '<actuator><motor joint="j"/></actuator></mujoco>')
    with OwnedCaptureSession(xml, CAMERAS, width=32, height=24) as source:
        first = source.capture('A')
        source.set_controls([.5])
        assert source.simulation_time() == 0.
        with pytest.raises(CaptureBindingError):
            consume(source, first)
        source.step()
        assert source.simulation_time() > 0.
        assert_binding_only(consume(source, source.capture('A')))


def test_input_registry_and_assets_are_copied_and_configuration_is_bound(fake_renderer):
    registry = {'A': ['robot-A', 'a']}
    assets = {'unused.txt': b'original'}
    with OwnedCaptureSession(XML, registry, assets=assets, width=32, height=24) as source:
        digest = source.configuration_sha256
        registry['A'][:] = ['robot-B', 'b']
        assets['unused.txt'] = b'changed'
        frame = source.capture('A')
        assert frame.robot_id == 'robot-A' and frame.camera_name == 'a'
        assert frame.configuration_sha256 == digest
        assert_binding_only(consume(source, frame))
        with OwnedCaptureSession(XML, {'A': ('robot-A', 'a')}, assets=assets, width=32, height=24) as other:
            assert other.configuration_sha256 != digest


@pytest.mark.parametrize('change', [dict(camera_id='B'), dict(robot_id='robot-B'), dict(lifecycle_id='new'),
    dict(configuration_sha256='0'*64), dict(epoch=999), dict(simulation_time_s=999.),
    dict(_rgb_bytes=bytes(24*32*3)), dict(_depth_bytes=bytes(24*32*4)), dict(capture_id='forged')])
def test_copied_relabelled_changed_or_forged_capabilities_are_not_redeemable(fake_renderer, change):
    with session() as source:
        frame = source.capture('A')
        with pytest.raises(CaptureBindingError):
            consume(source, replace(frame, **change))
        assert_binding_only(consume(source, frame))


def test_wrong_expected_robot_camera_and_foreign_session_are_rejected(fake_renderer):
    with session() as first, session() as second:
        frame = first.capture('A')
        for robot, camera in [('robot-B', 'A'), ('robot-A', 'B')]:
            with pytest.raises(CaptureBindingError):
                first.decide(frame, robot_id=robot, camera_id=camera, consumer=lambda f: None)
        with pytest.raises(CaptureBindingError):
            consume(second, frame)
        assert_binding_only(consume(first, frame))


def test_reset_lifecycle_prevents_revival_at_identical_simulation_time(fake_renderer):
    with session() as source:
        old = source.capture('A')
        source.reset()
        new = source.capture('A')
        assert old.simulation_time_s == new.simulation_time_s == 0.
        assert old.sequence == new.sequence == 1
        assert old.lifecycle_id != new.lifecycle_id and old.clock_id != new.clock_id
        assert fake_renderer.instances[0].closed
        with pytest.raises(CaptureBindingError):
            consume(source, old)
        assert_binding_only(consume(source, new))


def test_consumer_exception_consumes_once_without_minting_a_binding(fake_renderer):
    with session() as source:
        frame = source.capture('A')
        def fail(frame):
            raise RuntimeError('no decision')
        with pytest.raises(RuntimeError, match='no decision'):
            consume(source, frame, fail)
        with pytest.raises(CaptureBindingError):
            consume(source, frame)


@pytest.mark.parametrize('action', ['step', 'control', 'reset', 'close', 'capture', 'decide'])
def test_reentrant_writers_captures_and_consumers_cannot_advance_state(fake_renderer, action):
    with session() as source:
        frame = source.capture('A')
        def nested(frame):
            operations = {'step': source.step, 'control': lambda: source.set_controls(np.empty(0)),
                'reset': source.reset, 'close': source.close, 'capture': lambda: source.capture('A'),
                'decide': lambda: consume(source, frame)}
            operations[action]()
        with pytest.raises(CaptureBindingError):
            consume(source, frame, nested)
        assert source.simulation_time() == 0.
        with pytest.raises(CaptureBindingError):
            consume(source, frame)


def test_other_thread_physics_is_ordered_after_the_complete_consumer(fake_renderer):
    with session() as source:
        frame = source.capture('A')
        attempting, completed = Event(), Event()
        events, failures = [], []
        def writer():
            try:
                events.append('writer_attempt')
                attempting.set()
                source.step()
                events.append('writer_done')
            except Exception as error:
                failures.append(error)
            finally:
                completed.set()
        thread = Thread(target=writer, daemon=True)
        def consumer(frame):
            events.append('consumer_start')
            thread.start()
            assert attempting.wait(5.)
            assert not completed.is_set()
            assert source.simulation_time() == frame.simulation_time_s
            events.append('consumer_end')
            return 42
        result = consume(source, frame, consumer)
        thread.join(5.)
        assert completed.is_set() and not failures
        assert events == ['consumer_start', 'writer_attempt', 'consumer_end', 'writer_done']
        assert result.value == 42
        assert_binding_only(result)


@pytest.mark.parametrize('failure', ['update', 'rgb', 'depth', 'rgb-type', 'depth-type'])
def test_failed_render_faults_source_and_cannot_revive_pending_pixels(fake_renderer, failure):
    with session() as source:
        old = source.capture('A')
        fake_renderer.failure = failure
        with pytest.raises(CaptureBindingError, match='capture_failed'):
            source.capture('A')
        with pytest.raises(CaptureBindingError, match='session_faulted'):
            consume(source, old)
        fake_renderer.failure = None
        source.reset()
        with pytest.raises(CaptureBindingError):
            consume(source, old)
        assert_binding_only(consume(source, source.capture('A')))


def test_partial_physics_failure_invalidates_before_mutation_and_requires_reset(fake_renderer, monkeypatch):
    with session() as source:
        old = source.capture('A')
        def failed_step(model, data):
            data.time += .001
            raise RuntimeError('partially stepped')
        monkeypatch.setattr(mujoco, 'mj_step', failed_step)
        with pytest.raises(CaptureBindingError, match='physics_step_failed'):
            source.step()
        with pytest.raises(CaptureBindingError, match='session_faulted'):
            consume(source, old)
        source.reset()
        assert_binding_only(consume(source, source.capture('A')))


def test_preexisting_global_callback_prevents_source_construction(monkeypatch):
    monkeypatch.setattr(mujoco, 'get_mjcb_control', lambda: lambda *args: None)
    with pytest.raises(CaptureBindingError, match='external_callback_unsupported'):
        session()


def test_later_global_callback_invalidates_source_until_removed_and_reset(fake_renderer, monkeypatch):
    with session() as source:
        old = source.capture('A')
        getter = mujoco.get_mjcb_control
        monkeypatch.setattr(mujoco, 'get_mjcb_control', lambda: lambda *args: None)
        with pytest.raises(CaptureBindingError, match='external_callback_unsupported'):
            consume(source, old)
        monkeypatch.setattr(mujoco, 'get_mjcb_control', getter)
        with pytest.raises(CaptureBindingError, match='session_faulted'):
            source.capture('A')
        source.reset()
        with pytest.raises(CaptureBindingError):
            consume(source, old)
        assert_binding_only(consume(source, source.capture('A')))


def test_callback_registration_inside_consumer_cannot_mint_a_receipt(fake_renderer, monkeypatch):
    with session() as source:
        frame = source.capture('A')
        def register(frame):
            monkeypatch.setattr(mujoco, 'get_mjcb_control', lambda: lambda *args: None)
            return 'not-a-valid-binding'
        with pytest.raises(CaptureBindingError, match='external_callback_unsupported'):
            consume(source, frame, register)


def test_close_is_terminal_even_if_renderer_cleanup_fails(fake_renderer):
    source = session()
    frame = source.capture('A')
    fake_renderer.failure = 'close'
    with pytest.raises(CaptureBindingError, match='renderer_close_failed'):
        source.close()
    source.close()
    for operation in (source.simulation_time, source.reset, source.step, lambda: consume(source, frame)):
        with pytest.raises(CaptureBindingError, match='session_closed'):
            operation()


@pytest.mark.parametrize('bad', [0, -1, True, 1.5])
def test_invalid_step_inputs_do_not_mint_or_consume_captures(fake_renderer, bad):
    with session() as source:
        frame = source.capture('A')
        with pytest.raises(ValueError):
            source.step(bad)
        assert_binding_only(consume(source, frame))


@pytest.mark.parametrize('bad', [[True], [float('nan')], [1.], [[1.]], ['bad']])
def test_invalid_controls_leave_existing_capture_unconsumed(fake_renderer, bad):
    with session() as source:
        frame = source.capture('A')
        with pytest.raises(ValueError):
            source.set_controls(bad)
        assert_binding_only(consume(source, frame))


@pytest.mark.parametrize('xml,cameras,options', [
    ('<mujoco><include file="unbound.xml"/></mujoco>', CAMERAS, {}),
    (XML.replace('<mujoco>', '<mujoco><compiler meshdir="host"/>'), CAMERAS, {}),
    (XML, {'A': ('robot', 'missing')}, {}), (XML, {'A': ('robot', 'a'), 'B': ('robot', 'a')}, {}),
    (XML, {'A': 'not-a-pair'}, {}), (XML, {}, {}), (XML, CAMERAS, {'width': True}),
    (XML, CAMERAS, {'assets': {'file': bytearray(b'not-immutable')}}),
])
def test_unbound_configuration_is_rejected(xml, cameras, options):
    with pytest.raises((ValueError, KeyError)):
        OwnedCaptureSession(xml, cameras, **options)


def test_real_owned_acquisition_repeated_pixels_reset_and_diagnostic_consumer():
    folder = os.environ.get('ARGUS_CAPTURE_BINDING_ARTIFACTS')
    folder = None if folder is None else Path(folder)
    if folder:
        folder.mkdir(parents=True, exist_ok=False)
    report = dict(kind='D14-17_owned_capture_unit_integration', criteria_revision='19dff6e',
        artifact_complete=False, live_exploration_attempts=0, physical_trials=0,
        metric_bounds_available=False, bindings=[], refusals=[])
    def save_pixels(name, frame):
        if folder:
            np.savez_compressed(folder / (name + '.npz'), rgb=frame.rgb, depth=frame.depth)
    def save():
        if folder:
            (folder/'capture-binding-report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
    save()
    with session() as source:
        before = time.perf_counter()
        first = source.capture('A')
        report['first_capture_wall_s'] = time.perf_counter()-before
        first_decision = consume(source, first, lambda f: {'rgb_shape': list(f.rgb.shape), 'depth_shape': list(f.depth.shape)})
        report['bindings'].append(first_decision.binding.snapshot())
        save_pixels('initial', first)
        old = source.capture('B')
        source.step()
        try:
            consume(source, old)
            pytest.fail('Old physics epoch was accepted')
        except CaptureBindingError as error:
            report['refusals'].append(str(error))
        second = source.capture('A')
        assert np.array_equal(first.rgb, second.rgb) and np.array_equal(first.depth, second.depth)
        report['stationary_rgb_and_depth_identical'] = True
        report['bindings'].append(consume(source, second).binding.snapshot())
        save_pixels('after-step', second)
        source.reset()
        third = source.capture('A')
        save_pixels('after-reset', third)
        assert third.lifecycle_id != second.lifecycle_id
        try:
            consume(source, second)
            pytest.fail('Old lifecycle was accepted')
        except CaptureBindingError as error:
            report['refusals'].append(str(error))
        # A real unregistered RGB diagnostic can run under the owned lock;
        # absent calibration/reference metadata still prevents metric permission.
        from src.bridge.sensor_types import CameraIntrinsics
        from src.slam.enclosure_intervals import Interval
        from src.slam.radial_pose_refinement import FixedRadialWeights
        from src.slam.reference_evidence import ReferenceAuditContext, ReferenceEvidenceAuditor
        from src.slam.rgb_proof_diagnostic import DiagnosticCapture, SimulationClock, run_rgb_proof_diagnostic
        from tests.slam.test_rgb_proof_diagnostic import premises
        k = CameraIntrinsics.from_fov(32, 24)
        p = replace(premises(), nominal_intrinsics=k,
                    intrinsic_envelope=Interval.point([k.fx, k.fy, k.cx, k.cy]))
        context = ReferenceAuditContext('A', p.world_frame_id, source.lifecycle_id, 'unit-domain',
            source.clock_id, source.configuration_sha256, 32, 24)
        def diagnostic(frame):
            return run_rgb_proof_diagnostic(lambda: DiagnosticCapture(frame.rgb, None, {}, 'simulated'),
                p, FixedRadialWeights(Interval.point(np.zeros((866, 32)))), ReferenceEvidenceAuditor(context),
                simulation_clock=SimulationClock(source.clock_id, source.simulation_time))
        bound = consume(source, third, diagnostic)
        assert_binding_only(bound)
        assert bound.value.metric_status == 'unavailable'
        assert 'reference_bundle_missing' in bound.value.issues
        report['bindings'].append(bound.binding.snapshot())
        report['rgb_diagnostic'] = bound.value.snapshot()
        report['unbound_diagnostic_does_not_claim_epoch_verification'] = not report['rgb_diagnostic']['capture_epoch_verified']
        assert report['unbound_diagnostic_does_not_claim_epoch_verification']
    report['artifact_complete'] = True
    save()
    assert len(report['bindings']) == 3 and len(report['refusals']) == 2
