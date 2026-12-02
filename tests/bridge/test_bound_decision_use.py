"""E30 genuine post-provider source context; fake pixels prove no accuracy."""
from dataclasses import replace
from threading import Event, Thread

import numpy as np
import pytest

from src.bridge.capture_session import CaptureBindingError
from tests.bridge.test_capture_session import fake_renderer, session


def bind(source,camera='A'):
    capture=source.capture(camera)
    return source.decide(capture,robot_id=capture.robot_id,camera_id=camera,consumer=lambda _:None).binding


def test_genuine_current_receipt_reuse_does_not_redeem_capture_again(fake_renderer):
    with session() as source:
        receipt=bind(source)
        assert source.use_bound_decision(receipt,consumer=lambda b:b) is receipt
        assert source.use_bound_decision(receipt,consumer=lambda b:b.capture.capture_id)==receipt.capture.capture_id
        with pytest.raises(CaptureBindingError):
            source.decide(receipt.capture,robot_id='robot-A',camera_id='A',consumer=lambda _:None)
        assert receipt.snapshot()['metric_status']=='unavailable'


@pytest.mark.parametrize('fault',('copy','snapshot','none','foreign','new_capture','new_decision','step','controls','reset','fault','closed'))
def test_only_current_source_minted_receipt_is_reusable(fake_renderer,fault):
    with session() as source,session() as other:
        receipt=bind(source)
        if fault=='copy':receipt=replace(receipt)
        elif fault=='snapshot':receipt=receipt.snapshot()
        elif fault=='none':receipt=None
        elif fault=='foreign':receipt=bind(other)
        elif fault=='new_capture':source.capture('A')
        elif fault=='new_decision':bind(source)
        elif fault=='step':source.step()
        elif fault=='controls':source.set_controls(np.empty(0))  # Epoch changes at the same simulation time.
        elif fault=='reset':source.reset()
        elif fault=='fault':source._fault='injected_test_fault'
        elif fault=='closed':source.close()
        with pytest.raises(CaptureBindingError):source.use_bound_decision(receipt,consumer=lambda _:None)


def test_other_camera_capture_does_not_change_frozen_geometry_or_a_receipt(fake_renderer):
    with session() as source:
        receipt=bind(source);bind(source,'B')
        assert source.use_bound_decision(receipt,consumer=lambda b:b.capture.camera_id)=='A'


def test_writers_capture_and_nested_decisions_are_denied_inside_bound_use(fake_renderer):
    with session() as source:
        receipt=bind(source);epoch=receipt.capture.epoch
        def consume(binding):
            for operation in (lambda:source.step(),lambda:source.set_controls(np.empty(0)),
                              lambda:source.capture('A'),lambda:source.reset(),lambda:source.close()):
                with pytest.raises(CaptureBindingError,match='during_decision'):operation()
            with pytest.raises(CaptureBindingError,match='nested_decision'):
                source.use_bound_decision(binding,consumer=lambda _:None)
        source.use_bound_decision(receipt,consumer=consume)
        assert source.use_bound_decision(receipt,consumer=lambda b:b.capture.epoch)==epoch


def test_consumer_exception_does_not_assert_map_rollback_or_revive_capture(fake_renderer):
    with session() as source:
        receipt=bind(source)
        def fail(_):raise RuntimeError('external map writer failed')
        with pytest.raises(RuntimeError):source.use_bound_decision(receipt,consumer=fail)
        assert source.use_bound_decision(receipt,consumer=lambda _:True)
        with pytest.raises(CaptureBindingError):
            source.decide(receipt.capture,robot_id='robot-A',camera_id='A',consumer=lambda _:None)


def test_postcheck_failure_invalidates_receipt_and_faults_source(fake_renderer):
    with session() as source:
        receipt=bind(source)
        def corrupt(_):source._data.time+=.001  # Explicit excluded-writer fault injection.
        with pytest.raises(CaptureBindingError,match='state_changed_during_bound_use'):
            source.use_bound_decision(receipt,consumer=corrupt)
        with pytest.raises(CaptureBindingError,match='faulted'):source.use_bound_decision(receipt,consumer=lambda _:None)


def test_source_writer_waits_for_bound_transaction(fake_renderer):
    with session() as source:
        receipt=bind(source);entered=Event();release=Event();writer_started=Event();writer_done=Event();errors=[]
        def consume(_):
            entered.set()
            if not release.wait(3):raise RuntimeError('test release timeout')
        def reader():
            try:source.use_bound_decision(receipt,consumer=consume)
            except BaseException as error:errors.append(error)
        def writer():
            writer_started.set()
            try:source.step();writer_done.set()
            except BaseException as error:errors.append(error)
        a=Thread(target=reader);b=Thread(target=writer)
        try:
            a.start();assert entered.wait(2);b.start();assert writer_started.wait(2)
            assert not writer_done.wait(.05)
        finally:
            release.set();a.join(3)
            if b.ident is not None:b.join(3)
        assert not errors and writer_done.is_set() and not a.is_alive() and not b.is_alive()
        with pytest.raises(CaptureBindingError):source.use_bound_decision(receipt,consumer=lambda _:None)
