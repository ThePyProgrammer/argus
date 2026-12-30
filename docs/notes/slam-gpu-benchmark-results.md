# RGB-D SLAM GPU benchmark results

This is the [#23](https://github.com/ThePyProgrammer/argus/issues/23) offline comparison. It uses [the frozen protocol](slam-gpu-benchmark-protocol.md) and the #22 dashboard integration states. The CUDA option changes nearest-neighbour lookup within the experiment. CPU point-cloud preparation, the conditioned pose solve, tracking thresholds and pose support use the existing path.

## Inputs and stage choice

The initial classic archive contains both dashboard cameras at 320 × 240 and camera A at 640 × 480. The same 120 states were captured again on verified discrete classic OpenGL for the comparison. Each archive stores RGB, cleaned axial depth in metres, nominal FOV and fixed mounts, simulation timestamps, capture latency and camera poses relative to the first exposure. MuJoCo references enter the scorer only. SHA-256 manifests bind the source model and state replay to each archived input.

In the initial integrated classic profiles, alignment accounted for 6.47 s of the 8.44 s profiled dashboard window and 6.34 s of the 9.08 s dense window. The NumPy least-squares solve accounted for roughly 0.26 s in each profile. The comparison therefore timed the nearest-neighbour lookup directly. The three paths were the current SciPy tree, the same tree with the caller's 0.09 m query bound, and a Warp 1.12.0 float64 CUDA hash grid. The GPU path includes host upload, index construction, index readback and host verification of distances. Near-cutoff cases and ties resolve via the same SciPy search. The [versioned Warp query API](https://nvidia.github.io/warp/v1.12/language_reference/builtins.html) is the source for candidate enumeration.

## Measured results

The table reports the median of three run medians and the median of three run p95s. Each fresh process used 20 warm-up timestamps and 100 timed timestamps. The dashboard timings cover both camera consumers per timestamp. The dense timings cover one. Capture-to-pose is the recorded classic capture time added to measured consumer time at the same timestamp. GPU transfer and synchronization are included in the consumer time.

| Workload | Query path | Consumer median / p95 (ms) | Capture-to-pose median / p95 (ms) | Index-build p95 (ms) | Lookup p95 (ms) | Startup to first pose (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Dashboard 320 × 240 | Existing CPU | 110.90 / 224.77 | 119.67 / 235.40 | 3.75 | 138.66 | 1.31 |
| Dashboard 320 × 240 | Bounded CPU | 106.73 / 216.65 | 115.83 / 224.97 | 3.75 | 123.55 | 1.35 |
| Dashboard 320 × 240 | CUDA | 88.88 / 156.41 | 97.13 / 164.15 | 1.12 | 66.30 | 1.63 |
| Dense 640 × 480 | Existing CPU | 128.38 / 353.82 | 139.03 / 365.69 | 4.72 | 229.23 | 1.64 |
| Dense 640 × 480 | Bounded CPU | 124.50 / 342.19 | 135.51 / 355.81 | 4.73 | 209.05 | 1.65 |
| Dense 640 × 480 | CUDA | 93.53 / 193.41 | 104.53 / 207.02 | 0.57 | 72.38 | 1.95 |

Against the existing CPU path, CUDA lowered capture-to-pose p95 by **30.3%** for the dashboard and **43.4%** for dense replay. Individual gains were 29.0–33.4% and 42.6–46.1% respectively. Against bounded CPU, the median-of-runs gains were 27.0% and 41.8%. All CUDA runs sampled at least 7,782 MiB free on the discrete device. The highest sampled device-wide use was 129 MiB. The 100 ms samples include other activity and can miss short peaks. The first independent CUDA smoke compiled its kernel in about 0.74 s. The comparison uses fresh processes with an already populated kernel cache.

The GPU delegated 18 out of 34,856,943 dashboard point queries and 3 out of 41,211,447 dense point queries to the CPU ambiguity handler, including the separate refusal fixtures. All six CPU/CUDA pairs passed the decision and pose gates, with no observed accepted-pose difference. All six bounded CPU pairs and the four CPU repeat comparisons passed the same gates. The five refusal fixtures matched, including the prepared rank-one case.

Both the original CPU and CUDA outputs had the same reference errors on these replays. At p95 the dashboard's estimated poses were 0.292 m and 20.82° from the relative simulator reference. The dense replay reported 0.081 m and 6.70°. The speed result preserves the behavior and existing errors of the reference SLAM pipeline. Independent localization evidence remains with [#14](https://github.com/ThePyProgrammer/argus/issues/14).

The measured workloads pass the gates for opt-in offline use. The capture-to-pose numbers model consecutive capture and processing using archived capture time. Runtime scheduling and contention between rendering and CUDA, arbitrary inputs, and source or map qualification are outside the tested cases.

The 18 paired timing processes took 284.36 s in total and the last ended at 7:10:54 p.m. ET on December 5, 2026. The timed revision is `663d99abfb93edd37fc1cc4ef4c4a2d1252ecf2d`. The provenance inventory check, 16 provenance unit tests, and 27 focused SLAM pytest tests passed. The latter included the actual CUDA nearest-neighbour cutoff and tie check.

## Reproduction

Use a Python 3.12 environment with MuJoCo 3.6.0, Open3D 0.19.0, NumPy 2.4.3 and SciPy 1.17.1. CUDA uses optional Warp 1.12.0 and an explicitly selected device. The measurements reused the isolated #22 environment and a short cache path. Every process wrote its actual package versions and device sampling results. Set `OMP_NUM_THREADS=4` and `OPENBLAS_NUM_THREADS=1`.

Create two sibling archives from the SHA-256 checked #22 `frozen-dashboard-02` directory with `scripts/benchmark_slam_gpu.py capture INPUT OUTPUT --clip dashboard --expect-gl NVIDIA` and `--clip dense`. Use a verified adapter substring appropriate for the comparison. For each archive, run `cpu`, `bounded-cpu` and `cuda` in place of `capture` with the archive directory as input, plus a fresh output directory. Alternate their order across three process sets. The CLI uses 20 warm-up frames and 100 timed frames. For each candidate, run `compare CANDIDATE_RUN SCORE_JSON --reference CPU_RUN`. The resulting score lists decision differences, observed reference error and paired pose errors.

The local evidence directory is `outputs/exploration-planning/slam-gpu-benchmark/`. It includes the source archives, integrated-adapter profiles, first CUDA compilation smoke log and the paired report and comparison directories. These were fixed offline replays. They contain no live exploration trial.
