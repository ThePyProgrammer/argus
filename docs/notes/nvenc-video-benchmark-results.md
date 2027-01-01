# NVENC validation video benchmark results

[Issue #26](https://github.com/ThePyProgrammer/argus/issues/26) · [Frozen protocol](nvenc-video-benchmark-protocol.md)

**Decision** — retain CPU `libx264` for the supported validation export. NVENC encoded valid, legible artifacts, but neither the completed trace nor the early failure met the frozen 20% end-to-end improvement criterion. The experimental benchmark retains explicit NVENC for reproducibility. The normal exporter still uses CPU and now preserves FFmpeg stderr, a failure report and any partial MP4. No live exploration was performed.

## Setup and actual evidence

The frozen implementation commit is `c7f76e56f626d20e0ff6da0bd927ce7ed783cf84`; all measured runs used reviewed revision `b625c202d498f130a416a64b9c622ce5676009ff`. Used Python 3.12.16, MuJoCo 3.6.0, NumPy 2.4.3, OpenCV 4.13.0.92, imageio-ffmpeg 0.6.0 and the pinned FFmpeg 7.1 essentials executable whose SHA-256 is in the protocol. Four OpenMP/MKL threads and one OpenBLAS thread were requested; encoder-specific FFmpeg defaults remained in use. Classic offscreen GL used the same verified integrated adapter identity throughout (identity retained locally). A real FFmpeg NVENC probe completed and decoded all five frames. The actual FFmpeg logs report `h264_nvenc` or `libx264` for the corresponding arm.

The two new untimed reference captures were produced 2026-12-31 18:39:19–18:40:17 UTC. Exact BGR stream hashes are listed below, including all required holds. All twelve end-to-end exports produced exactly the same recorded per-motion-frame digests and repeat counts as their respective archive, and the encoder-only pairs consumed the same frozen streams.

| Archived trace | Raw BGR stream bytes | SHA-256 | Expected frames / duration |
| --- | ---: | --- | --- |
| Completed withdrawal | 1,516,320,000 | `7b8614ca661c594be3fb6b26044758df8f04fb3066a32b0e34cbc83e5e481b33` | 351 / 14.04 s |
| Early navigation failure | 436,320,000 | `bdb99a9afc105419f0feaa466133e98bbac83a2693277f231d813566bcfc9b81` | 101 / 4.04 s |

All 24 timed fresh-process exports (three device pairs × two traces × encoder-only and end-to-end) completed. Matrix started 2026-12-31 18:41:14 UTC and ended 18:48:02 UTC (6m 48s actual), including process starts and input preflight outside timing windows. Separate decoded verification was performed after timing. The completed archived episode reached 5.00/5.00 s and 47.908496732% recorded coverage. The early failure reached 0.00/16.00 s, one recorded position and 14.656862745% coverage, with the entire video correctly held at terminal status `navigation_failed`. All 501 and 1 respective body states replayed exactly at 0 m maximum error in every end-to-end export. These are artifact results at the measured revision, not renewed evidence about exploration behavior.

## Timing and size

Medians of three fresh exports, in seconds. Reduction is relative to CPU; negative improvement indicates a slower candidate.

| Trace / timing scope | CPU | NVENC | Change |
| --- | ---: | ---: | ---: |
| Completed, encoder-only | 1.760 | 2.097 | 19.1% slower |
| Completed, end-to-end | 48.678 | 47.508 | 2.4% faster |
| Early failure, encoder-only | 0.707 | 1.049 | 48.4% slower |
| Early failure, end-to-end | 2.699 | 2.927 | 8.5% slower |

| Workload | Pair 1 CPU → NVENC | Pair 2 CPU → NVENC | Pair 3 CPU → NVENC |
| --- | ---: | ---: | ---: |
| Completed encoder-only | 1.957 → 2.097 | 1.760 → 2.073 | 1.648 → 2.380 |
| Completed end-to-end | 51.806 → 47.508 | 48.678 → 47.175 | 48.230 → 48.429 |
| Early-failure encoder-only | 0.707 → 1.049 | 0.659 → 1.108 | 0.821 → 1.025 |
| Early-failure end-to-end | 2.471 → 2.940 | 2.728 → 2.927 | 2.699 → 2.821 |

The main completed-trace cost was classic top-view rendering (approximately 40.64 s CPU arm, 38.90 s NVENC arm). The CPU arm's median rendering alone accounted for approximately 83.5% of total wall time. With the same view sequence, CPU pipe writes plus encoder wait were approximately 0.78 s, compared with approximately 1.15 s for NVENC. These host timers measure blocking, buffering and end-of-stream flush, and cannot isolate internal codec compute; rendering and encoding may overlap. The small overall NVENC improvement on the completed trace coincided with a shorter measured rendering interval, rather than a measured reduction in pipe time. The frozen encoder-only test also had slower NVENC wall time on each trace. Here the use of BGR host frames, largely static imagery, file reads and encoding startup/backpressure limits the measured value of switching hardware.

| End-to-end stage | Completed CPU / NVENC (ms) | Early failure CPU / NVENC (ms) |
| --- | ---: | ---: |
| Input parsing and validation | 277.78 / 261.62 | 32.46 / 34.45 |
| Bridge start | 1116.50 / 1144.71 | 996.00 / 1094.39 |
| Body reconstruction | 679.85 / 730.96 | 0.13 / 0.19 |
| Renderer setup | 377.14 / 353.69 | 321.57 / 324.93 |
| Physics forward per video frame (total) | 87.59 / 89.64 | 0.23 / 0.28 |
| Top-view drawing (total) | 40640.56 / 38899.96 | 319.88 / 311.92 |
| Coverage composition (total) | 3369.69 / 3312.78 | 11.34 / 11.71 |
| BGR frame-byte conversion | 570.09 / 551.48 | 1.30 / 2.19 |
| Frame digest (benchmark only) | 705.85 / 679.01 | 3.02 / 2.74 |
| Encoder subprocess startup | 13.17 / 14.09 | 14.49 / 13.16 |
| Time to first composed frame | 2977.75 / 2816.37 | 1706.46 / 1818.10 |
| Pipe writes | 614.72 / 990.32 | 428.31 / 679.00 |
| Encoder input close | 0.03 / 0.03 | 0.04 / 0.05 |
| Encoder process wait | 168.28 / 160.07 | 169.26 / 142.63 |
| Preview | 36.12 / 40.78 | 53.72 / 36.58 |
| Renderer/bridge cleanup | 216.86 / 222.24 | 219.36 / 222.34 |

Time to first composed frame is cumulative. Other stages are individual wall intervals, medians may not sum to the median wall total. Benchmark frame digests add a small overhead to each full export; the normal CPU exporter does not compute those per-frame digests.

| Encoder-only stage | Completed CPU / NVENC (ms) | Early failure CPU / NVENC (ms) |
| --- | ---: | ---: |
| Archive reads | 1208.81 / 1276.03 | 343.48 / 366.48 |
| Encoder subprocess startup | 13.92 / 13.83 | 14.10 / 16.29 |
| Startup to first available frame (cumulative) | 17.05 / 17.51 | 17.43 / 19.65 |
| Pipe writes | 356.86 / 730.45 | 135.41 / 526.92 |
| Input close | 0.024 / 0.022 | 0.023 / 0.023 |
| Encoder wait | 173.94 / 133.50 | 162.73 / 146.52 |

Each encoder produced the same MP4 bytes across its six timed exports per trace (three encoder-only and three end-to-end). Both outputs were valid lossy H.264 at 1600 × 900 and 25 fps. NVENC produced approximately double the file size, with slightly higher minimum measured luma PSNR on these inputs. CRF and CQ values are different mechanisms and the results are specific to the pinned configuration.

| Trace | CPU bytes | NVENC bytes | NVENC increase |
| --- | ---: | ---: | ---: |
| Completed | 378,387 | 774,022 | 104.6% |
| Early failure | 76,892 | 154,702 | 101.2% |

## Decoded artifact checks

All **26 successful videos** (24 timed plus two archives) decoded successfully with 5,876 total frames. The decoder verified exact frames, FPS, resolution, duration and source hold content. Luma PSNR was checked for 2,652 held/midpoint frame observations. The following are the minimum values across each group of six timed outputs (in dB).

| Trace / encoder | Frame count | FPS | Duration (s) | Full luma | Overlay luma | Coverage/time luma |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Completed CPU | 351 | 25 | 14.04 | 43.52 | 46.41 | 44.80 |
| Completed NVENC | 351 | 25 | 14.04 | 43.59 | 46.80 | 45.60 |
| Early failure CPU | 101 | 25 | 4.04 | 43.55 | 46.50 | 45.02 |
| Early failure NVENC | 101 | 25 | 4.04 | 43.58 | 46.77 | 45.60 |

All pass the frozen 28/30/30 dB minima. Visual inspection of both encoders' beginning, middle and final overlays at original size confirmed legible coverage, observed-cell count, elapsed/total simulation time, graph markers, legends and terminal status. The completed trace reads 14.7% (897 cells) at 0.00 s, 47.9% (2,931 cells) at 3.00 s, and 47.9% (2,932 cells) at 5.00 s with status Horizon. The early failure reads 14.7%, 897 cells, 0.00/0.00 s and Navigation failed at every inspected point. Full frame comparisons also showed the corresponding robots and room, without any change to the recorded body/coverage evidence. All a trace's outputs using one encoder were byte-identical, so the representative visual inspection applies to all of its six timed files. Verification does not establish general perceptual or codec equivalence beyond these videos.

| Trace / encoder | Timed MP4 SHA-256 |
| --- | --- |
| Completed CPU | `784fc203eaca4d00fa67c46e99e144887d2af7de195746e33ee8810010837567` |
| Completed NVENC | `514468998cd7e11fb21db50b878925a7dfebf6f4c8db117044b1cd27d5f281e5` |
| Early failure CPU | `f97f6368e1bf520b502202099bf3d3cab91dbf4bcc4097568e49228067e77b62` |
| Early failure NVENC | `917264d77ed809c897a97c8b81199c0bc7405b367e4650a0b2152030e73df4d4` |

## Failure handling, provenance and artifacts

- Mocked unavailable NVENC and broken pipe tests confirmed explicit encoder selection without fallback, wait/close handling, and preservation of error logs and partial files. A separate real fault injection replayed the already saved early-failure trace and requested deliberately unavailable NVENC device index 999. Actual FFmpeg stderr reported `No capable devices found`, no frames reached the output, and the exporter raised `BrokenPipeError`. Its failure JSON, FFmpeg log and `top-view.partial.mp4` were preserved in `failure-nvenc-invalid-device/`; no completed MP4 exists for that deliberate failure case. Explicit CPU operation remains verified by all regular CPU exports. There were no unexpected timed or decoded output failures.
- `python -m pytest -q tests/exploration/test_exploration_video.py tests/exploration/test_validation_video_workflow.py tests/exploration/test_nvenc_video_benchmark.py` → 25 passed in the existing project Python with the pinned optional imageio-ffmpeg package. An initial attempt with the older optional Warp virtual environment failed imports because that environment lacked `evo`; the project environment worked. `python scripts/check_provenance.py --check` → 90 components, 613 files, 67 primary sources. `python -m unittest tests.test_provenance -v` → 16 passed.
- Local-only artifacts under `outputs/exploration-planning/nvenc-video-benchmark/`: two exact BGR archives with manifests, each timed run's `top-view.mp4`, FFmpeg log, `top-view.json`, benchmark JSON, per-run `decoded/verification.json` and beginning/middle/final PNGs, `visual-inspection/` overlay comparisons, `aggregate.json`, `decoded-aggregate.json`, setup probe reports, and the deliberate failure log/partial. The original source trace artifacts remain in their previous fresh validation directories. No live attempt was conducted during this experiment.
- The 20% minimum end-to-end improvement fails on both traces. CPU remains the supported reference for this exporter, while shared pipe failure handling and profiling remain available. Different GPUs, discrete rendering, other presets or resolutions, and hardware-based encoding of different footage were not tested. Further GPU rollout experiments remain with #27. This benchmark does not reinterpret the original exploration outcomes.
