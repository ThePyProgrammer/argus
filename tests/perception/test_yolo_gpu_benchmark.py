import pytest

pytest.importorskip("torch")
pytest.importorskip("cv2")
pytest.importorskip("mujoco")
from scripts.benchmark_yolo_gpu import compare_rows, iou, label_score, match


def box(x, score=.3, cls=0):
    return {"class_id": cls, "box": [x, 0, x+100, 100], "score": score}


def test_matching_uses_cardinality_and_class_gate():
    left = [box(0), box(-2)]
    right = [box(0), box(2), box(0, cls=1)]
    pairs, missing_left, missing_right = match(left, right, .95)
    assert pairs == [(0, 1), (1, 0)]
    assert missing_left == []
    assert missing_right == [2]
    assert iou(left[0]["box"], right[0]["box"]) == 1


def test_empty_and_threshold_flip_denominator():
    empty = {"id": "empty", "boxes": []}
    a = {"id": "frame", "boxes": [box(0), box(200, .251)]}
    b = {"id": "frame", "boxes": [box(0)]}
    report = compare_rows([empty, a], [empty, b])
    assert report["agreement"] == .5
    assert report["empty_both"] == 1
    assert report["unmatched"][0]["cpu"][0]["score"] == .251
    assert compare_rows([empty], [empty])["agreement"] is None
    with pytest.raises(ValueError, match="identities"):
        compare_rows([a], [empty])


def test_label_score_ignores_unlabeled_images():
    rows = [{"boxes": [box(0), box(200)], "labels": [box(0), box(400)]},
            {"boxes": [box(0)], "labels": None}]
    score = label_score(rows)
    assert score == dict(tp=1, fp=1, fn=1, precision=.5, recall=.5)
