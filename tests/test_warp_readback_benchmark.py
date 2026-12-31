import numpy as np
import pytest

pytest.importorskip("mujoco")
wp = pytest.importorskip("warp")
from scripts.benchmark_warp_readback import DevicePrepare, encode, host_prepare, verify_arrays


def data(far):
    words = np.array([[0xFFA1B2C3, 0x00010203, 0x44FFEEDD, 0x33ABCDEF,
                       0xFF123456, 0x99112233, 0xFF000000, 0x12FEDCBA]], np.uint32)
    words = np.vstack([words, words[:, ::-1]])
    cutoff = np.float32(far*.99)
    samples = np.array([np.nan, np.inf, -np.inf, -1, -0., .004,
                        np.nextafter(cutoff, np.float32(-np.inf)), cutoff], np.float32)
    extra = np.array([np.nextafter(cutoff, np.float32(np.inf)), 20.,
                      np.nextafter(np.float32(20), np.float32(np.inf)), 0., .01, 1, 5, 15], np.float32)
    return words, np.vstack([samples, extra])


def test_host_layout_and_crop():
    packed, raw = data(10.)
    offsets = [(4, 0), (0, 4)]
    rgb, depth = host_prepare(packed, raw, offsets, 2, 2, (0, 0, 2, 2), 10.)
    assert rgb.shape == (2, 2, 2, 2, 3)
    assert rgb[0, 0, 0, 0].tolist() == [0x12, 0x34, 0x56]
    assert rgb[0, 1, 0, 0].tolist() == [0xA1, 0xB2, 0xC3]
    assert depth[0, 1, 0, 1] == np.float32(.004)
    assert depth[0, 1, 1, 0] > 0 and depth[0, 1, 1, 1] == 0
    crop = host_prepare(packed, raw, offsets, 2, 2, (1, 0, 1, 2), 10.)
    verify_arrays(crop, (rgb[:, :, :, 1:2], depth[:, :, :, 1:2]))
    with pytest.raises(ValueError, match="intervals"):
        host_prepare(packed, raw, [(0, 0), (0, 4)], 2, 2, (0, 0, 2, 2), 10.)


@pytest.mark.parametrize("far", [10., 2000.])
def test_gpu_exact_boundary_and_order(far):
    if not wp.is_cuda_available():
        pytest.skip("CUDA is an optional benchmark dependency")
    packed, raw = data(far)
    device = wp.get_device("cuda:0")
    d_rgb = wp.array(packed, dtype=wp.uint32, device=device)
    d_depth = wp.array(raw, dtype=wp.float32, device=device)
    offsets = [(4, 0), (0, 4)]
    for crop in [(0, 0, 2, 2), (1, 0, 1, 2)]:
        prep = DevicePrepare(d_rgb, d_depth, offsets, 2, 2, 2, crop, far, device)
        prep.run()
        actual = prep.read()
        expected = host_prepare(packed, raw, offsets, 2, 2, crop, far)
        verify_arrays(expected, actual)
        assert encode(expected, crop, [3, 1], .25) == encode(actual, crop, [3, 1], .25)
