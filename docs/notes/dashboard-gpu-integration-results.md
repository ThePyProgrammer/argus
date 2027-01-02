# Opt-in dashboard GPU integration results (#37)

[Issue #37](https://github.com/ThePyProgrammer/argus/issues/37) exercised the frozen [protocol](dashboard-gpu-integration-protocol.md). The implementation and protocol were committed at `feb80a5fcdd424758d2c142a8ed4c2b3f9fb7633`. Fixed-input checks used `48bf8ac834375d0a8c6a6165470529b7b668798b`; the live attempts used the same runtime contents at `1d87cce0939ddb05df295bc37afd2cff97efd8f0`. All six live source manifests reported unchanged sources.

## Outcome

The optional startup configuration `python -m src.main --control web --dashboard-gpu` selects per-instance CUDA0 float64 Warp correspondences for ICP and CUDA0 FP32 YOLOv11, with CPU still the existing default. The candidate preserved the fixed-input acceptance, refusal, pose and box contracts. It passed startup and ordinary-restart wiring tests and explicit device verification. The live performance recommendation is **inconclusive** because every CPU and CUDA exploration run stopped at its first planning decision. Both robots reached the existing `pose_uncertainty_unavailable` condition (evidence reason `no_certified_sensor_calibration_or_accumulated_pose_error_model`). No physics step or detector submission occurred after that decision. No sustained live improvement was established.

## Fixed-input evidence

The CPU/CUDA reports consumed the prior 120 two-camera RGB-D pairs and frozen 37-photo detector diagnostic mix with unchanged archive/model hashes.

- 240 accepted SLAM camera decisions per backend matched, including accepted pose errors of 0 m and 0° under the score convention. All five refusal fixtures matched, including the prepared rank-one rejection case.
- YOLO matched 51/51 diagnostic boxes at same-class IoU ≥0.95 and 7/7 near-threshold boxes. Maximum matched confidence delta was 2.742e-6 and near-threshold delta 2.235e-6. Both label checks scored 8 TP, 3 FP, 3 FN (precision/recall 0.727). The CUDA diagnostic run logged an NMS time-limit warning; recorded boxes nevertheless passed all frozen matching checks.
- The per-instance CUDA factory compiled and used the same float64 Warp kernel from the earlier #23 candidate. The CPU path retains SciPy. Both models warmed and verified their explicit device and FP32 predictor settings. Test coverage includes missing/invalid candidate selection, strict cutoff and tie behavior, newest-wins telemetry, and startup/restart wiring.

## Live evidence

Two Go2 robots, branching corridor seed 101, requested horizon 2.00 s, scenario SHA-256 `9428d1820507c506841c814ff2f2852c8c73433a7682b68bda2803a89e556969`. All cases reached a valid algorithm termination at 0.00 s before the first physics command could advance the episode. Each had 52 observed reference cells (1.934523810% coverage), two accepted seed frames, zero falls, zero recorded robot/obstacle or robot/robot contact episodes, zero detector submissions and no worker inference errors. Both corresponding detectors successfully warmed on their requested device. No new CUDA-only failure was observed. All six top-view videos verified the one recorded body sample at 0 m maximum position error.

| Order | Backend | Actual end (sim s) | Coverage | Episode wall (s) | Terminal tick (ms) | Model/pool setup (ms) | Min sampled free (MiB) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | CPU 1 | 0.00 | 1.9345% | 5.50 | 335.0 | 10,877 | 7628 |
| 2 | CUDA 1 | 0.00 | 1.9345% | 4.70 | 189.4 | 12,149 | 7426 |
| 3 | CUDA 2 | 0.00 | 1.9345% | 5.67 | 165.1 | 19,851 | 7426 |
| 4 | CPU 2 | 0.00 | 1.9345% | 1.49 | 90.9 | 3,772 | 7632 |
| 5 | CPU 3 | 0.00 | 1.9345% | 1.92 | 121.2 | 3,995 | 7632 |
| 6 | CUDA 3 | 0.00 | 1.9345% | 1.91 | 113.0 | 5,229 | 7426 |

The terminal tick is a single initial decision per run and SLAM processed only the initial seed frame for each robot. The detector warmups occurred before episode startup. These values are retained as initialization/termination observations and cannot support a steady-state latency comparison. The minimum ≥1 s common active duration and ≥5 completed detector submissions per robot per run gates failed. The memory gate passed, and same-time paired coverage, duration, termination and contact/fall outcomes were identical. Detector latency/drop fraction are undefined for zero submissions. No recommended live speedup is reported.

The local validation status files were created between 2027-01-02 02:23:00 UTC and 02:25:09 UTC; the final verified video/status was written at 02:25:19 UTC. The six measured episode wall durations sum to 21.20 s. Status file start/end includes setup and export; process imports and inter-process gaps are outside those individual times. Actual simulated duration was 0 s in every case.

## Reproduction and local artifacts

The results are under the experiment worktree's ignored `outputs/exploration-planning/dashboard-gpu-integration/`. The completed offline reports are `replay-cpu-01/`, `replay-cuda0-01/`, `replay-comparison-01.json`. Live attempt directories are `live-cpu-01/`, `live-cuda-01/`, `live-cuda-02/`, `live-cpu-02/`, `live-cpu-03/` and `live-cuda-03/`. Each contains `run.json`, `diagnosis.json`, `floor.json`, global memory samples, `validation.json` and verified `top-view.mp4`, `top-view.png` and `top-view.json`. The summary is `live-comparison.json`, generated by `scripts/compare_dashboard_gpu_live.py OUTPUT_DIRECTORY`. Failed environment-import probes preceded measured work and were resolved by including the existing project environment's evaluation dependencies. The live campaign preserved the previous pinned optional Warp/Torch/YOLO versions and used the same disposable graphics-selected interpreter and prior checkpoint. ImageIO-FFmpeg 0.6.0 and Trimesh 4.11.5 were reused from existing benchmark environments. The temporary per-executable graphics selection was restored.

The default CPU configuration requires no additional GPU-specific dependency. To experiment on a CUDA-capable host, supply Warp 1.12.0 and a compatible CUDA-enabled Torch/TorchVision with Ultralytics in the optional perception environment. Measure the actual runtime before selecting a device policy. The headless sink exercises the coordinator and real dashboard workers, and excludes browser/WebSocket encoding. These results motivate repeating the live comparison after [#12](https://github.com/ThePyProgrammer/argus/issues/12) and [#14](https://github.com/ThePyProgrammer/argus/issues/14) establish the needed pose and calibration evidence. [#9](https://github.com/ThePyProgrammer/argus/issues/9) owns the clearance dependence on valid uncertainty evidence, and [#11](https://github.com/ThePyProgrammer/argus/issues/11) owns sustained exploration. The guarded navigation behavior was preserved.


Regression suites passed 30 focused CPU/queue/SLAM/video contract tests, 48 main/worker pool/SLAM/episode tests, both startup and restart device-wiring parameterizations, and 13 native optional GPU/benchmark contract tests plus five subtests. These groups overlap and are recorded separately.
The final five integration/analysis tests also passed, including the initial-stop inconclusive-result regression.
