# YOLO CPU and CUDA benchmark results

[Issue #24](https://github.com/ThePyProgrammer/argus/issues/24) · [Frozen protocol](yolo-gpu-benchmark-protocol.md)

**Recommendation:** opt in to explicit `cuda:0` FP32 for YOLO11 inference when CUDA is available and the target workload resembles this replay. Keep explicit CPU as the supported reference. The configured acceptance gates passed on three-pair aggregate timing and the positive-content replay. Render latency rose and one original concurrent repetition had a SLAM regression, so target deployment should still evaluate the complete pipeline. This is an offline scheduling and inference experiment. The current backend already accepts a device and requires no production change.

## Setup and actual run record

- Original empty-dashboard workload: `2b5bc16f849b0e3b4a8b16df4c7c4a56b336ebb2`, 2026-12-30 15:26:30–15:33:34 UTC (7m 04s between first start and last end). Supplemental mixed workload: `f3aad4a61c34d8e2eb58ab0d0065c19faad7af18`, 15:34:41–15:39:51 UTC (5m 10s). These are elapsed benchmark windows including process starts, warm-up and diagnostics, with no live exploration or simulation progression. Each of 24 completed processes exercised 120 camera pairs, including 100 timed pairs; 4,800 individual timed detector submissions total and 2,880 replay steps including warm-up. The original first CPU attempt failed before any frame because Argus had already configured Torch interop threads; its report remains preserved. Corrected the redundant initialization without changing the frozen budget and reran in a new directory.
- Pinned Python 3.12.16, Ultralytics 8.4.24, PyTorch 2.10.0+cu128, TorchVision 0.25.0+cu128, MuJoCo 3.6.0, Open3D 0.19.0, NumPy 2.4.3, SciPy 1.17.1, OpenCV 4.13.0.92. All runs verified actual CPU or CUDA predictor placement, FP32 parameters and identical confidence/NMS/image settings. The CPU path uses the same CUDA-enabled wheel with explicit CPU device. Four Torch intraop and one interop thread; OpenMP/MKL four and OpenBLAS one. The weights, recorded archive and diagnostic image sources have the checksums in the frozen protocol.
- Separate temporary application-scoped graphics preference verified classic discrete OpenGL and was restored. The same two archived RGB-D frames drive each render/SLAM replay pair; RGB re-renders were byte-identical for 654/720 CPU and 646/720 CUDA views in the original concurrent workload, and 659/720 CPU and 652/720 CUDA in mixed. All 2,880 concurrent depth renders matched the corresponding archived values exactly. Because there were RGB differences, the detector and SLAM always consume the frozen archive (with the declared second detector input substitution in mixed). Raw per-frame comparisons are retained.
- Local-only artifacts under `outputs/exploration-planning/yolo-gpu-benchmark/`: each completed run's `report.json` contains all pair and per-camera timings, output boxes, diagnostics, device and memory records, plus `vram.csv` sampled at 100 ms. `aggregate.json` combines the paired comparisons. Failed `standalone-cpu-1/report.json` and native-runtime/installation diagnostics were retained. The two original CUDA processes `standalone-cuda-2` and `concurrent-cuda-2` emitted an upstream NMS time-limit warning; exact retained boxes and confidence threshold outcomes still matched across all scored outputs. No such warning was observed in the mixed processes.

## Measurements

Values are the medians of the three independently measured run medians and p95 values, in milliseconds. Reduction is relative to explicit CPU.

| Workload / stage | CPU median | CUDA median | CPU p95 | CUDA p95 | p95 change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Recorded dashboard, standalone detector | 82.37 | 17.10 | 91.87 | 23.02 | 74.9% lower |
| Recorded dashboard, concurrent detector | 147.64 | 46.85 | 242.87 | 72.64 | 70.1% lower |
| Recorded dashboard, concurrent capture | 13.42 | 16.01 | 17.08 | 24.82 | 45.4% higher |
| Recorded dashboard, concurrent capture-to-SLAM | 168.30 | 145.08 | 360.71 | 295.50 | 18.1% lower |
| Mixed content, standalone detector | 52.77 | 15.06 | 66.50 | 16.79 | 74.8% lower |
| Mixed content, concurrent detector | 145.35 | 42.03 | 209.75 | 68.64 | 67.3% lower |
| Mixed content, concurrent capture | 13.09 | 14.29 | 15.85 | 20.40 | 28.7% higher |
| Mixed content, concurrent capture-to-SLAM | 165.58 | 130.00 | 336.59 | 247.19 | 26.6% lower |

Detector time includes queue wait, Argus postprocessing and device synchronization. The GPU renderer competes with inference, but total capture-to-SLAM improves on the three-pair aggregate while CPU inference no longer competes for the same host computation. This is an interpretation of the measured contention, not a separately isolated causality test. The concurrent queue p95 dropped 152.38→38.09 ms on recorded inputs and 136.97→34.57 ms on mixed inputs. Full-step p95 improved 360.73→295.52 ms and 336.60→247.20 ms respectively. Actual throughput is the median of 100 timed pairs divided by accumulated step wall time. Every process returned all 240 submissions, with zero missing/duplicate identities and zero pending outputs at the next replay step. The FIFO barrier enforces these outcomes; production newest-wins behavior under overload is unmeasured.

| Workload | CPU / CUDA pairs per second | Startup to first pair, CPU / CUDA (s) | Model init, CPU / CUDA (s) | Peak sampled device usage, CPU / CUDA (MiB) |
| --- | ---: | ---: | ---: | ---: |
| Recorded standalone | 6.90 / 27.11 | 9.16 / 24.92 | 2.27 / 2.80 | 0 / 199 |
| Recorded concurrent | 4.42 / 6.10 | 8.57 / 17.34 | 1.12 / 2.01 | 130 / 326 |
| Mixed standalone | 9.63 / 33.17 | 6.58 / 7.25 | 1.80 / 2.07 | 0 / 197 |
| Mixed concurrent | 4.54 / 6.92 | 6.96 / 10.23 | 1.65 / 2.64 | 130 / 326 |

Sampled device usage is device-wide, maximum across runs and separate from the Torch peak allocator measurement of 66.1 MiB allocated and 88.0 MiB reserved. Startup includes Python/module loading, model construction and first pair. Repeated CUDA startup varied considerably; it is not included in steady-state p95. Local diagnostics retain full memory traces.

### Individual paired p95 observations

| Workload | Pair | Detector CPU → CUDA (ms) | Capture-to-SLAM CPU → CUDA (ms) |
| --- | ---: | ---: | ---: |
| Recorded standalone | 1 | 91.87 → 23.02 | — |
| | 2 | 108.21 → 24.95 | — |
| | 3 | 61.74 → 17.83 | — |
| Recorded concurrent | 1 | 286.15 → 72.64 | 470.91 → 295.50 |
| | 2 | 216.94 → 65.61 | 360.71 → 244.33 |
| | 3 | 242.87 → 94.22 | 343.03 → 455.31 |
| Mixed standalone | 1 | 63.09 → 16.79 | — |
| | 2 | 70.74 → 16.75 | — |
| | 3 | 66.50 → 18.51 | — |
| Mixed concurrent | 1 | 240.11 → 70.31 | 346.60 → 265.48 |
| | 2 | 158.63 → 68.64 | 236.93 → 236.52 |
| | 3 | 209.75 → 65.63 | 336.59 → 247.19 |

The third recorded concurrent pair regressed 32.7% in capture-to-SLAM p95 even though the aggregate passed. All three mixed concurrent pairs met the individual 5% limit. CPU-only and CUDA process timing varied; do not interpret the medians as worst-case latency bounds.

## Detection agreement and labeled smoke test

Original recorded inputs returned zero detections on each device in every timed pair. Empty/empty outcomes are reported with a zero matching denominator, so the original dataset alone cannot establish positive-output equivalence. The supplemental workload cycles frozen empty, crowded and contrast-perturbed photographs for the second detector while retaining actual archived inputs for both SLAM consumers.

| Evidence | Same-class pairs / denominator | Unmatched CPU / CUDA | Notes |
| --- | ---: | ---: | --- |
| Recorded timed output, 6 device pairs | 0 / 0 | 0 / 0 | 1,200 empty/empty individual frame pairs |
| Mixed timed output, 6 device pairs | 870 / 870 | 0 / 0 | 145 / 145 per pair; 100% at IoU threshold 0.95 |
| Separate 37-image diagnostics, all 12 device pairs | 612 / 612 | 0 / 0 | 51 / 51 per pair; up to 6 detections in a single image |
| Near-threshold scan at confidence 0.20, all 12 device pairs | 84 / 84 | 0 / 0 | 7 / 7 per pair near 0.25; zero confidence crossings |

All 1,482 matched normal gate boxes had identical integer coordinates (IoU 1.0), with maximum absolute matched confidence difference 2.75e-6. Both devices scored 8 true positives, 3 false positives, and 3 false negatives on the eligible COCO8 labels (precision and recall 72.7%, IoU 0.50), identical on every run. This small, partly training-split set measures label agreement on a smoke subset only. No real-simulation labels, tracker accuracy, mixed precision or model conversion were tested.

## Verification and limits

- Existing YOLO backend, matcher and registry: `python -m pytest -q tests/perception/test_yolo_gpu_benchmark.py tests/perception/test_registry.py` → 23 passed.
- `python scripts/check_provenance.py --check` → 88 components, 608 files, 64 primary sources. `python -m unittest tests.test_provenance -v` → 16 passed. Reviewed component `yolo-gpu-offline-benchmark` and actual implementation revision receipts are committed.
- The primary measured decision gates pass (at least 10% detector p95 improvement, maximum 5% aggregate capture-to-SLAM regression, at least 99% same-class IoU matching on positive content). Existing CPU device remains the reference. No claims about robot exploration performance, real-time guarantees or simultaneous use of the optional CUDA SLAM candidate from #23. Concurrency with production newest-wins perception and tracking remains untested. No live exploration attempt or video is required for the fixed offline replay.
