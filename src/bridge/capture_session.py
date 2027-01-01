"""Opt-in owned simulation acquisition and single-use decision transactions.

This is a cooperative in-process writer invariant, not a sensor-error or GPU
freshness certificate. No public simulator handles or pose/truth values leave
the session. Production bridges/providers are intentionally unaffected.
"""
from dataclasses import dataclass, field
import hashlib
import json
import math
from threading import RLock
from uuid import uuid4
import xml.etree.ElementTree as ET

import numpy as np

from src.bridge.depth import clean_metric_depth


class CaptureBindingError(RuntimeError):
    pass


def _text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Nonempty string identity required')
    return value


def _digest_bytes(payload):
    return hashlib.sha256(payload).hexdigest()


def _pixel_digest(payload, shape, dtype):
    header = json.dumps(dict(version='owned_capture_pixels_v1', shape=shape, dtype=dtype),
                        sort_keys=True, separators=(',', ':')).encode()
    return _digest_bytes(header + b'\0' + payload)


@dataclass(frozen=True, eq=False)
class OwnedCapture:
    """An in-memory capability; serialized metadata is deliberately not redeemable."""
    source_id: str
    lifecycle_id: str
    clock_id: str
    capture_id: str
    sequence: int
    epoch: int
    camera_id: str
    camera_name: str
    robot_id: str
    configuration_sha256: str
    simulation_time_s: float
    width: int
    height: int
    rgb_digest: str
    depth_digest: str
    _rgb_bytes: bytes = field(repr=False)
    _depth_bytes: bytes = field(repr=False)
    writer_trace_sha256: str | None = None

    @property
    def rgb(self):
        # New immutable-byte-backed view on every access: changing a caller's
        # array shape/header cannot mutate this source-owned pixel snapshot.
        return np.frombuffer(self._rgb_bytes, dtype=np.uint8).reshape(self.height, self.width, 3)

    @property
    def depth(self):
        return np.frombuffer(self._depth_bytes, dtype='<f4').reshape(self.height, self.width)

    def snapshot(self):
        return {name: getattr(self, name) for name in self.__dataclass_fields__ if not name.startswith('_')}


@dataclass(frozen=True)
class CaptureDecisionBinding:
    capture: OwnedCapture
    decision_simulation_time_s: float
    binding_status: str = 'verified_in_owned_session'
    scope: str = 'owned_synchronous_acquisition_and_cooperative_writer_domain_only'
    metric_status: str = 'unavailable'
    translation_bound_m: None = None
    attitude_bound_rad: None = None
    point_measurement_bound_m: None = None

    def __post_init__(self):
        if (not isinstance(self.capture, OwnedCapture)
                or self.binding_status != 'verified_in_owned_session' or self.metric_status != 'unavailable'
                or any(v is not None for v in (self.translation_bound_m, self.attitude_bound_rad,
                                               self.point_measurement_bound_m))):
            raise ValueError('Binding is not metric navigation permission')

    def snapshot(self):
        fields = {name: getattr(self, name) for name in self.__dataclass_fields__ if name != 'capture'}
        return dict(version='owned_capture_decision_binding_v1', **fields, capture=self.capture.snapshot(),
                    simulation_age_s=0., gpu_pixel_freshness_verified=False,
                    sensor_calibration_verified=False, production_writer_domain_integrated=False)


@dataclass(frozen=True)
class BoundDecision:
    value: object
    binding: CaptureDecisionBinding


class OwnedCaptureSession:
    """Own model/data/renderers; hold one lock from token check through decision.

    Supported writers are step(), set_controls(), reset(), close(). Mutating
    private attributes, foreign native/plugin writers, changing global MuJoCo
    callbacks, malicious renderer returns and driver faults are outside scope.
    Consumers receive pixels/metadata only and cannot reenter a session writer.
    """
    def __init__(self, xml, cameras, *, assets=None, width=320, height=240, initial_keyframe=None):
        import mujoco

        if (not isinstance(xml, str) or not xml.strip() or not isinstance(cameras, dict) or not cameras
                or any(type(v) is not int or v <= 0 for v in (width, height))):
            raise ValueError('Inline XML, camera registry and positive viewport required')
        assets = {} if assets is None else dict(assets)
        if any(not isinstance(k, str) or not isinstance(v, bytes) for k, v in assets.items()):
            raise ValueError('Immutable named asset bytes required')
        # No unrecorded includes, host files, plugins or directory lookup paths.
        for element in ET.fromstring(xml).iter():
            if (element.tag in ('include', 'plugin', 'extension')
                    or ('file' in element.attrib and element.get('file') not in assets)
                    or (element.tag == 'compiler' and any(element.get(k) for k in ('assetdir', 'meshdir', 'texturedir')))):
                raise ValueError('External includes/plugins/unbound file paths unsupported')
        registry = {}
        for key, entry in cameras.items():
            if not isinstance(entry, (tuple, list)) or len(entry) != 2:
                raise ValueError('Camera entry must name robot and model camera')
            registry[_text(key)] = (_text(entry[0]), _text(entry[1]))
        self._engine = mujoco
        self._lock = RLock()
        self._closed = self._deciding = False
        self._fault = None
        self._source_id, self._lifecycle_id = str(uuid4()), str(uuid4())
        self._epoch = self._sequence = 0
        self._pending, self._renderers = {}, {}
        self._bindings = {}
        self._width, self._height = width, height
        self._callbacks_clear()
        self._model = mujoco.MjModel.from_xml_string(xml, assets)
        if self._model.nplugin:
            raise ValueError('Model plugins outside the owned writer domain are unsupported')
        self._initial_keyframe_id = None
        if initial_keyframe is not None:
            if not isinstance(initial_keyframe, str) or not initial_keyframe.strip():
                raise ValueError('Initial keyframe must name an authored model keyframe')
            keyframe_id = mujoco.mj_name2id(self._model, mujoco.mjtObj.mjOBJ_KEY, initial_keyframe)
            if keyframe_id < 0 or self._model.key_time[keyframe_id] != 0.:
                raise ValueError('Initial keyframe must exist at simulation time zero')
            for field in ('key_qpos', 'key_qvel', 'key_act', 'key_mpos', 'key_mquat', 'key_ctrl'):
                if not np.isfinite(getattr(self._model, field)[keyframe_id]).all():
                    raise ValueError('Initial keyframe state must be finite')
            self._initial_keyframe_id = keyframe_id
        self._data = self._new_data()
        self._cameras = {}
        for key, (robot, name) in registry.items():
            camera = self._model.camera(name).id
            if int(self._model.cam_mode[camera]) != 0:
                raise ValueError('Only fixed-mode camera attachments supported')
            self._cameras[key] = (robot, name, camera)
        if len({v[2] for v in self._cameras.values()}) != len(self._cameras):
            raise ValueError('Camera aliases unsupported')
        config = dict(version='owned_capture_configuration_v1', xml_sha256=_digest_bytes(xml.encode()),
            assets={k: _digest_bytes(v) for k, v in sorted(assets.items())}, cameras=registry,
            width=width, height=height, mujoco=mujoco.__version__, numpy=np.__version__)
        if initial_keyframe is not None:
            config['initial_keyframe'] = initial_keyframe
        self._configuration_sha256 = _digest_bytes(json.dumps(config, sort_keys=True, separators=(',', ':')).encode())
        self._writer_trace_sha256 = _digest_bytes(json.dumps(dict(
            version='owned_writer_trace_v1', configuration_sha256=self._configuration_sha256),
            sort_keys=True, separators=(',', ':')).encode())

    def _new_data(self):
        data = self._engine.MjData(self._model)
        if self._initial_keyframe_id is not None:
            self._engine.mj_resetDataKeyframe(self._model, data, self._initial_keyframe_id)
        self._engine.mj_forward(self._model, data)
        return data

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    @property
    def configuration_sha256(self):
        return self._configuration_sha256

    @property
    def lifecycle_id(self):
        with self._lock:
            self._ready()
            return self._lifecycle_id

    @property
    def clock_id(self):
        return 'owned-simulation:' + self.lifecycle_id

    def simulation_time(self):
        with self._lock:
            self._ready()
            return self._time()

    @property
    def writer_trace_sha256(self):
        with self._lock:
            self._ready()
            return self._writer_trace_sha256

    def _record_writer(self, event):
        payload = json.dumps(event, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
        self._writer_trace_sha256 = _digest_bytes(
            b'owned_writer_event_v1\0' + self._writer_trace_sha256.encode('ascii') + b'\0' + payload)

    def _ready(self):
        if self._closed:
            raise CaptureBindingError('session_closed')
        if self._fault is not None:
            raise CaptureBindingError('session_faulted:' + self._fault)
        self._callbacks_clear()

    def _callbacks_clear(self):
        # Callback APIs hand mutable model/data to external code. Check at
        # boundaries; adversarial concurrent callback replacement is excluded.
        names = ('act_bias', 'act_dyn', 'act_gain', 'contactfilter', 'control', 'passive', 'sensor', 'time')
        for name in names:
            getter = getattr(self._engine, 'get_mjcb_' + name, None)
            if getter is None or getter() is not None:
                self._pending.clear()
                self._bindings.clear()
                self._epoch += 1
                self._fault = 'external_callback_unsupported'
                raise CaptureBindingError(self._fault)

    def _time(self):
        value = float(self._data.time)
        if not math.isfinite(value) or value < 0:
            raise CaptureBindingError('invalid_simulation_clock')
        return value

    def _writer(self):
        if self._deciding:
            raise CaptureBindingError('writer_or_capture_during_decision')
        self._epoch += 1
        self._pending.clear()
        self._bindings.clear()

    def step(self, count=1):
        if type(count) is not int or count <= 0:
            raise ValueError('Positive integer physics-step count required')
        with self._lock:
            self._ready()
            self._writer()
            self._record_writer(dict(operation='step', count=count))
            try:
                for _ in range(count):
                    self._engine.mj_step(self._model, self._data)
                self._engine.mj_forward(self._model, self._data)
                self._callbacks_clear()
                self._time()
            except Exception as error:
                self._fault = 'physics_step_failed'
                raise CaptureBindingError(self._fault) from error

    def set_controls(self, controls):
        with self._lock:
            self._ready()
            values = np.asarray(controls)
            if (values.dtype.kind not in 'fiu' or values.shape != (self._model.nu,)
                    or not np.isfinite(values).all()):
                raise ValueError('Finite control vector matching the owned model required')
            self._writer()
            self._record_writer(dict(operation='set_controls', values=[float(v) for v in values]))
            try:
                self._data.ctrl[:] = values
            except Exception as error:
                self._fault = 'control_update_failed'
                raise CaptureBindingError(self._fault) from error

    def reset(self):
        with self._lock:
            if self._closed:
                raise CaptureBindingError('session_closed')
            self._callbacks_clear()
            self._writer()
            self._record_writer(dict(operation='reset'))
            self._lifecycle_id = str(uuid4())
            self._sequence = 0
            try:
                renderers, self._renderers = self._renderers, {}
                errors = []
                for renderer in renderers.values():
                    try:
                        renderer.close()
                    except Exception as error:
                        errors.append(error)
                if errors:
                    raise CaptureBindingError('renderer_reset_close_failed') from errors[0]
                self._data = self._new_data()
                self._time()
            except Exception as error:
                self._fault = 'reset_failed'
                raise CaptureBindingError(self._fault) from error
            self._fault = None

    def capture(self, camera_id):
        with self._lock:
            self._ready()
            if self._deciding:
                raise CaptureBindingError('writer_or_capture_during_decision')
            if camera_id not in self._cameras:
                raise CaptureBindingError('unknown_camera')
            self._pending.pop(camera_id, None)  # Failure cannot revive a superseded exposure.
            self._bindings.pop(camera_id, None)
            robot, name, index = self._cameras[camera_id]
            try:
                renderer = self._renderers.get(camera_id)
                if renderer is None:
                    renderer = self._engine.Renderer(self._model, width=self._width, height=self._height)
                    self._renderers[camera_id] = renderer
                start = self._time()
                renderer.update_scene(self._data, camera=index)
                rgb = renderer.render().copy()
                renderer.enable_depth_rendering()
                try:
                    depth = renderer.render().copy()
                finally:
                    renderer.disable_depth_rendering()
                self._ready()
                if start != self._time():
                    raise CaptureBindingError('simulation_advanced_during_capture')
                if rgb.dtype != np.uint8 or rgb.shape != (self._height, self._width, 3):
                    raise CaptureBindingError('invalid_rgb_readback')
                if depth.shape != (self._height, self._width) or depth.dtype != np.float32:
                    raise CaptureBindingError('invalid_depth_readback')
                depth = clean_metric_depth(depth, float(self._model.vis.map.zfar * self._model.stat.extent))
                rgb_bytes, depth_bytes = rgb.tobytes(order='C'), np.asarray(depth, dtype='<f4').tobytes(order='C')
                self._sequence += 1
                exposure = OwnedCapture(self._source_id, self._lifecycle_id, self.clock_id, str(uuid4()),
                    self._sequence, self._epoch, camera_id, name, robot, self._configuration_sha256, start,
                    self._width, self._height,
                    _pixel_digest(rgb_bytes, [self._height, self._width, 3], '|u1'),
                    _pixel_digest(depth_bytes, [self._height, self._width], '<f4'), rgb_bytes, depth_bytes,
                    self._writer_trace_sha256)
                self._pending[camera_id] = exposure
                return exposure
            except Exception as error:
                # A renderer may remain in an unknown state; reset is required.
                self._pending.clear()
                self._bindings.clear()
                self._fault = 'capture_failed'
                raise CaptureBindingError(self._fault) from error

    def decide(self, exposure, *, robot_id, camera_id, consumer):
        if not callable(consumer):
            raise ValueError('Decision consumer required')
        with self._lock:
            self._ready()
            if self._deciding:
                raise CaptureBindingError('nested_decision')
            if (not isinstance(exposure, OwnedCapture) or exposure.camera_id != camera_id
                    or exposure.robot_id != robot_id or self._pending.get(camera_id) is not exposure
                    or exposure.source_id != self._source_id or exposure.lifecycle_id != self._lifecycle_id
                    or exposure.epoch != self._epoch or exposure.configuration_sha256 != self._configuration_sha256
                    or exposure.writer_trace_sha256 != self._writer_trace_sha256
                    or exposure.simulation_time_s != self._time()):
                raise CaptureBindingError('capture_identity_epoch_or_replay_mismatch')
            del self._pending[camera_id]  # A failing consumer still consumes once.
            self._deciding = True
            try:
                value = consumer(exposure)
                self._ready()
                if exposure.epoch != self._epoch or exposure.simulation_time_s != self._time():
                    self._fault = 'state_changed_during_decision'
                    self._pending.clear()
                    self._bindings.clear()
                    raise CaptureBindingError(self._fault)
                binding = CaptureDecisionBinding(exposure, self._time())
                self._bindings[camera_id] = binding
                return BoundDecision(value, binding)
            finally:
                self._deciding = False

    def use_bound_decision(self, binding, *, consumer):
        """Use the current genuine receipt under the frozen source epoch lock.

        Intended for map transactions after provider publication. This does not
        redeem a capture twice, create another image or certify metric accuracy.
        Accepted writers/new captures invalidate receipts. A store must prevent
        duplicate insertions and handle its own partial-mutation failures.
        """
        if not callable(consumer):
            raise ValueError('Bound-context consumer required')
        with self._lock:
            self._ready()
            if self._deciding:
                raise CaptureBindingError('nested_decision')
            if not isinstance(binding, CaptureDecisionBinding):
                raise CaptureBindingError('current_source_binding_required')
            capture = binding.capture
            if (self._bindings.get(capture.camera_id) is not binding
                    or capture.source_id != self._source_id or capture.lifecycle_id != self._lifecycle_id
                    or capture.epoch != self._epoch or capture.simulation_time_s != self._time()
                    or capture.writer_trace_sha256 != self._writer_trace_sha256):
                raise CaptureBindingError('binding_not_current_in_source')
            self._deciding = True
            try:
                value = consumer(binding)
                self._ready()
                if (capture.epoch != self._epoch or capture.simulation_time_s != self._time()
                        or capture.writer_trace_sha256 != self._writer_trace_sha256):
                    self._fault = 'state_changed_during_bound_use'
                    self._pending.clear()
                    self._bindings.clear()
                    raise CaptureBindingError(self._fault)
                return value
            finally:
                self._deciding = False

    def close(self):
        with self._lock:
            if self._closed:
                return
            self._writer()
            self._closed = True
            errors = []
            for renderer in self._renderers.values():
                try:
                    renderer.close()
                except Exception as error:
                    errors.append(error)
            self._renderers.clear()
            self._data = self._model = None
            if errors:
                raise CaptureBindingError('renderer_close_failed') from errors[0]
