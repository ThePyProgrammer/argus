import numpy as np
import pytest

pytest.importorskip("mujoco")
wp = pytest.importorskip("warp")
pytest.importorskip("mujoco_warp")
from scripts.benchmark_warp_graph_rollout import (apply_control, capacity_exceedances, control_sweep,
                                                  contact_gate, motion_gate, pair_bits, repeat_gate)


def test_control_sweep_keeps_exact_world_zero_and_order():
    raw = np.array([[1., -1.], [2., 3.], [4., 7.]])
    sequence, scales = control_sweep(raw, 8)
    assert np.array_equal(sequence[:, 0],raw)
    assert len(set(scales)) == 8
    assert np.all(sequence[0] == raw[0])
    assert np.allclose(sequence[-1, :, 0],raw[0,0]+scales*(raw[-1,0]-raw[0,0]))


def test_exact_unordered_pair_bitset_and_capacity_refusal():
    assert np.array_equal(pair_bits(np.array([[0,3],[3,0],[1,2]]),4), pair_bits(np.array([[3,0],[2,1]]),4))
    assert not np.array_equal(pair_bits(np.array([[0,3]]),4),pair_bits(np.array([[1,2]]),4))
    capacity = dict(contacts=10,ccd_contacts=9,constraints=12)
    counts = np.array([[3,4,5,0],[10,4,5,0],[3,9,5,0],[3,4,12,0],[3,4,5,1]])
    assert capacity_exceedances(counts,capacity)==4


def test_contact_and_motion_gates_remain_separate():
    r=dict(max_root_m=.0001,max_root_deg=.01,max_final_root_m=.0001,max_qpos_abs=.0001,max_qvel_abs=.001,
           foot_duty_max_abs=.02,foot_transition_max_abs=2,hazard_any_equal=True,fall_any_equal=True)
    assert repeat_gate(r) and motion_gate(r) and contact_gate(r)
    r["foot_duty_max_abs"] = .2
    assert motion_gate(r) and not contact_gate(r) and not repeat_gate(r)
    r["hazard_any_equal"] = False
    assert not motion_gate(r) and not contact_gate(r)


def test_actual_gpu_control_index_and_reset():
    if not wp.is_cuda_available():
        pytest.skip("CUDA optional")
    device=wp.get_device("cuda:0")
    raw=np.arange(24,dtype=np.float32).reshape(3,2,4)
    controls=wp.array(raw,dtype=wp.float32,device=device)
    index=wp.zeros(1,dtype=wp.int32,device=device)
    ctrl=wp.zeros((2,4),dtype=wp.float32,device=device)
    echo=wp.zeros((3,2,2),dtype=wp.float32,device=device)
    for step in (0,2,1,0):
        wp.copy(index,wp.array([step],dtype=wp.int32,device=device))
        wp.launch(apply_control,dim=(2,4),inputs=[controls,index,ctrl,echo],device=device)
        wp.synchronize_device(device)
        np.testing.assert_array_equal(ctrl.numpy(),raw[step])
    np.testing.assert_array_equal(echo.numpy(),raw[:,:,[0,-1]])
