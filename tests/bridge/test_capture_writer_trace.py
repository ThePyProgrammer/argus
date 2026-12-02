"""E28 cooperative writer transcript; fake pixels do not establish accuracy."""
import hashlib
import json

import mujoco
import numpy as np
import pytest

from src.bridge.capture_session import CaptureBindingError, OwnedCaptureSession
from tests.bridge.test_capture_session import fake_renderer


XML='''<mujoco><option gravity="0 0 0"/><worldbody>
<camera name="camera"/><body><joint name="slide" type="slide"/><geom type="sphere" size=".1"/></body>
</worldbody><actuator><motor joint="slide"/></actuator></mujoco>'''
CAMERAS={'A':('robot','camera')}


def source():return OwnedCaptureSession(XML,CAMERAS,width=32,height=24)


def root_digest(configuration):
    return hashlib.sha256(json.dumps({'version':'owned_writer_trace_v1',
        'configuration_sha256':configuration},sort_keys=True,separators=(',',':')).encode()).hexdigest()


def append(previous,event):
    canonical=json.dumps(event,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    return hashlib.sha256(b'owned_writer_event_v1\0'+previous.encode('ascii')+b'\0'+canonical).hexdigest()


def test_exact_independent_hash_chain_and_capture_binding(fake_renderer):
    with source() as owned:
        expected=root_digest(owned.configuration_sha256)
        assert owned.writer_trace_sha256==expected
        owned.set_controls(np.array([.25]));expected=append(expected,dict(operation='set_controls',values=[.25]))
        owned.step(3);expected=append(expected,dict(operation='step',count=3))
        frame=owned.capture('A')
        assert frame.writer_trace_sha256==owned.writer_trace_sha256==expected
        result=owned.decide(frame,robot_id='robot',camera_id='A',consumer=lambda f:f.writer_trace_sha256)
        assert result.value==result.binding.snapshot()['capture']['writer_trace_sha256']==expected
        owned.reset();expected=append(expected,dict(operation='reset'))
        assert owned.capture('A').writer_trace_sha256==expected
        assert expected!=root_digest(owned.configuration_sha256)


def test_equal_time_epoch_different_controls_cannot_alias_a_protocol(fake_renderer):
    with source() as first,source() as second:
        first.set_controls([0.]);second.set_controls([1.])
        first.step(4);second.step(4)
        a,b=first.capture('A'),second.capture('A')
        assert (a.simulation_time_s,a.epoch)==(b.simulation_time_s,b.epoch)
        assert a.configuration_sha256==b.configuration_sha256
        assert a.writer_trace_sha256!=b.writer_trace_sha256


def test_same_total_steps_with_different_grouping_retains_exact_transcript(fake_renderer):
    with source() as first,source() as second:
        first.step(4);second.step(1);second.step(3)
        a,b=first.capture('A'),second.capture('A')
        assert a.simulation_time_s==b.simulation_time_s
        assert a.writer_trace_sha256!=b.writer_trace_sha256


def test_refused_invalid_controls_and_writer_reentry_do_not_change_chain(fake_renderer):
    with source() as owned:
        frame=owned.capture('A');before=owned.writer_trace_sha256
        for controls in ([np.nan],[],[True]):
            with pytest.raises(ValueError):owned.set_controls(controls)
        assert owned.writer_trace_sha256==before
        def decide(_):
            with pytest.raises(CaptureBindingError,match='during_decision'):owned.step()
            with pytest.raises(CaptureBindingError,match='during_decision'):owned.set_controls([0.])
            assert owned.writer_trace_sha256==before
        owned.decide(frame,robot_id='robot',camera_id='A',consumer=decide)
        assert owned.writer_trace_sha256==before


def test_failed_step_cannot_mint_usable_completed_transcript(fake_renderer,monkeypatch):
    with source() as owned:
        previous=owned.capture('A')
        def failure(*args):raise RuntimeError('injected step failure')
        monkeypatch.setattr(mujoco,'mj_step',failure)
        with pytest.raises(CaptureBindingError,match='physics_step_failed'):owned.step(2)
        with pytest.raises(CaptureBindingError,match='faulted'):owned.capture('A')
        with pytest.raises(CaptureBindingError,match='faulted'):
            owned.decide(previous,robot_id='robot',camera_id='A',consumer=lambda _:None)
