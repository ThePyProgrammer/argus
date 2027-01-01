import pytest

pytest.importorskip("mujoco")
from scripts.benchmark_combined_gpu import overlap, summarize


def test_overlap_requires_actual_complete_cycle_and_window_coverage():
    rows=[dict(start_ns=0,end_ns=90),dict(start_ns=91,end_ns=180),dict(start_ns=181,end_ns=250)]
    r=overlap(rows,40,220)
    assert r["complete_cycles"]==1 and r["pass_gate"]
    assert not overlap(rows,91,95)["pass_gate"]
    assert not overlap(rows,181,1000)["pass_gate"]
    with pytest.raises(ValueError,match="overlap"):
        overlap([dict(start_ns=0,end_ns=100),dict(start_ns=50,end_ns=150)],0,150)


def test_summarize_preserves_median_and_p95():
    assert summarize([{"wall":1},{"wall":3},{"wall":5}],("wall",))["wall"] == {"median":3.,"p95":4.8}


def test_dashboard_recommendation_requires_all_frozen_gates():
    from scripts.compare_combined_gpu_campaign import admissible_dashboard

    boundary = dict(step_ms=-10, capture_to_pose_ms=5, frame_to_detection_ms=5)
    assert admissible_dashboard(boundary, True, True)
    assert not admissible_dashboard(boundary, False, True)
    assert not admissible_dashboard(boundary, True, False)
    for key in boundary:
        assert not admissible_dashboard(dict(boundary, **{key: boundary[key] + .01}), True, True)
